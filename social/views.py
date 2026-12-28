import json
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from .forms import CommentForm, PostForm, ProfileEditForm, RegisterForm, StyledLoginForm
from .models import Comment, Follow, Like, Notification, Post, Profile


def _annotate_posts(qs, viewer):
    posts = list(
        qs.select_related("author", "author__profile")
        .prefetch_related("comments__author", "comments__author__profile", "likes")
        .annotate(num_likes=Count("likes", distinct=True), num_comments=Count("comments", distinct=True))
    )
    liked_ids = set()
    if viewer.is_authenticated:
        liked_ids = set(
            Like.objects.filter(user=viewer, post__in=posts).values_list("post_id", flat=True)
        )
    for p in posts:
        p.is_liked = p.id in liked_ids
    return posts


def feed_view(request):
    tab = request.GET.get("tab", "explore")
    if request.user.is_authenticated and "tab" not in request.GET:
        tab = "following"

    form = PostForm()
    base_qs = Post.objects.all()

    if tab == "following" and request.user.is_authenticated:
        following_ids = list(
            Follow.objects.filter(follower=request.user).values_list("following_id", flat=True)
        )
        qs = base_qs.filter(author_id__in=following_ids + [request.user.id])
        if not qs.exists() and not following_ids:
            tab = "explore"
            qs = base_qs
    else:
        tab = "explore"
        qs = base_qs

    posts = _annotate_posts(qs, request.user)
    return render(request, "social/feed.html", {
        "posts": posts,
        "form": form,
        "active_tab": tab,
    })


@login_required
@require_POST
def post_create_view(request):
    form = PostForm(request.POST, request.FILES)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        messages.success(request, "Your post is live!")
    else:
        messages.error(request, "Could not publish post. Please enter some content.")
    return redirect(request.POST.get("next") or "social:feed")


def post_detail_view(request, post_id):
    qs = Post.objects.filter(id=post_id)
    annotated = _annotate_posts(qs, request.user)
    if not annotated:
        return get_object_or_404(Post, id=post_id)
    post = annotated[0]
    is_following = False
    if request.user.is_authenticated and request.user != post.author:
        is_following = Follow.objects.filter(follower=request.user, following=post.author).exists()
    return render(request, "social/post_detail.html", {
        "post": post,
        "comment_form": CommentForm(),
        "is_following": is_following,
    })


@login_required
def post_edit_view(request, post_id):
    post = get_object_or_404(Post, id=post_id, author=request.user)
    form = PostForm(request.POST or None, request.FILES or None, instance=post)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Post updated.")
        return redirect("social:post_detail", post_id=post.id)
    return render(request, "social/post_edit.html", {"form": form, "post": post})


@login_required
@require_POST
def post_delete_view(request, post_id):
    post = get_object_or_404(Post, id=post_id, author=request.user)
    post.delete()
    messages.info(request, "Post deleted.")
    return redirect("social:feed")


@login_required
@require_POST
def toggle_like_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    like, created = Like.objects.get_or_create(post=post, user=request.user)
    if not created:
        like.delete()
        liked = False
    else:
        liked = True
        if post.author != request.user:
            Notification.objects.get_or_create(
                recipient=post.author, actor=request.user, kind=Notification.Kind.LIKE, post=post
            )
    count = post.likes.count()
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"ok": True, "liked": liked, "like_count": count})
    return redirect(request.META.get("HTTP_REFERER") or "social:feed")


@login_required
@require_POST
def comment_create_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    content = ""
    if request.content_type == "application/json":
        try:
            content = json.loads(request.body or "{}").get("content", "").strip()
        except json.JSONDecodeError:
            content = ""
    else:
        content = request.POST.get("content", "").strip()

    if not content:
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse({"ok": False, "error": "Comment cannot be empty."}, status=400)
        messages.error(request, "Comment cannot be empty.")
        return redirect("social:post_detail", post_id=post.id)

    comment = Comment.objects.create(post=post, author=request.user, content=content[:500])
    if post.author != request.user:
        Notification.objects.create(
            recipient=post.author, actor=request.user, kind=Notification.Kind.COMMENT, post=post
        )

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({
            "ok": True,
            "comment_count": post.comments.count(),
            "comment": {
                "id": comment.id,
                "author": request.user.username,
                "author_name": request.user.get_full_name() or request.user.username,
                "initials": request.user.profile.initials,
                "accent_color": request.user.profile.accent_color,
                "content": comment.content,
                "created_at": "Just now",
            },
        })
    return redirect(request.META.get("HTTP_REFERER") or "social:post_detail", post_id=post.id)


@login_required
@require_POST
def comment_delete_view(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    if comment.author != request.user and comment.post.author != request.user:
        messages.error(request, "You cannot delete this comment.")
        return redirect("social:post_detail", post_id=comment.post_id)
    post_id = comment.post_id
    comment.delete()
    messages.info(request, "Comment removed.")
    return redirect("social:post_detail", post_id=post_id)


def profile_view(request, username):
    profile_user = get_object_or_404(User.objects.select_related("profile"), username=username)
    profile, _ = Profile.objects.get_or_create(user=profile_user)
    tab = request.GET.get("tab", "posts")

    if tab == "likes":
        qs = Post.objects.filter(likes__user=profile_user)
    else:
        tab = "posts"
        qs = Post.objects.filter(author=profile_user)

    posts = _annotate_posts(qs, request.user)
    followers_count = Follow.objects.filter(following=profile_user).count()
    following_count = Follow.objects.filter(follower=profile_user).count()
    posts_count = Post.objects.filter(author=profile_user).count()
    is_following = False
    if request.user.is_authenticated and request.user != profile_user:
        is_following = Follow.objects.filter(follower=request.user, following=profile_user).exists()

    return render(request, "social/profile.html", {
        "profile_user": profile_user,
        "profile": profile,
        "posts": posts,
        "active_tab": tab,
        "followers_count": followers_count,
        "following_count": following_count,
        "posts_count": posts_count,
        "is_following": is_following,
    })


@login_required
def profile_edit_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileEditForm(request.POST or None, request.FILES or None, instance=profile, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        request.user.first_name = form.cleaned_data.get("first_name", "")
        request.user.last_name = form.cleaned_data.get("last_name", "")
        request.user.save(update_fields=["first_name", "last_name"])
        messages.success(request, "Profile updated!")
        return redirect("social:profile", username=request.user.username)
    return render(request, "social/profile_edit.html", {"form": form})


@login_required
@require_POST
def toggle_follow_view(request, username):
    target = get_object_or_404(User, username=username)
    if target == request.user:
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse({"ok": False, "error": "You cannot follow yourself."}, status=400)
        return redirect("social:profile", username=username)

    rel, created = Follow.objects.get_or_create(follower=request.user, following=target)
    if not created:
        rel.delete()
        following = False
    else:
        following = True
        Notification.objects.get_or_create(
            recipient=target, actor=request.user, kind=Notification.Kind.FOLLOW
        )
    followers_count = Follow.objects.filter(following=target).count()
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"ok": True, "following": following, "followers_count": followers_count})
    return redirect(request.META.get("HTTP_REFERER") or "social:profile", username=username)


def search_view(request):
    query = request.GET.get("q", "").strip()
    users = []
    posts = []
    if query:
        users = (
            User.objects.filter(
                Q(username__icontains=query) | Q(first_name__icontains=query) | Q(last_name__icontains=query) | Q(profile__bio__icontains=query)
            )
            .select_related("profile")
            .annotate(followers_count=Count("followers_rel"))[:12]
        )
        posts = _annotate_posts(
            Post.objects.filter(Q(content__icontains=query) | Q(author__username__icontains=query)),
            request.user,
        )
    return render(request, "social/search.html", {"query": query, "users": users, "posts": posts})


@login_required
def notifications_view(request):
    items = Notification.objects.filter(recipient=request.user).select_related("actor", "actor__profile", "post")[:40]
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    return render(request, "social/notifications.html", {"notifications": items})


def register_view(request):
    if request.user.is_authenticated:
        return redirect("social:feed")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome to PulseNet, @{user.username}!")
        return redirect("social:feed")
    return render(request, "social/auth_register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("social:feed")
    form = StyledLoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        return redirect(request.POST.get("next") or request.GET.get("next") or "social:feed")
    return render(request, "social/auth_login.html", {"form": form, "next": request.GET.get("next", "")})


@require_POST
def logout_view(request):
    logout(request)
    return redirect("social:login")


# ---------------- REST API ----------------

@require_GET
def api_posts(request):
    qs = Post.objects.select_related("author", "author__profile").annotate(
        num_likes=Count("likes", distinct=True), num_comments=Count("comments", distinct=True)
    )[:30]
    return JsonResponse({
        "count": len(qs),
        "results": [
            {
                "id": p.id,
                "author": p.author.username,
                "content": p.content,
                "image_url": p.image.url if p.image else "",
                "likes": p.num_likes,
                "comments": p.num_comments,
                "created_at": p.created_at.isoformat(),
            }
            for p in qs
        ],
    })
