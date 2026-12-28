from django.contrib.auth.models import User
from django.db.models import Count
from .models import Follow, Notification


def social_globals(request):
    if request.user.is_authenticated:
        unread_count = Notification.objects.filter(recipient=request.user, is_read=False).count()
        following_ids = list(Follow.objects.filter(follower=request.user).values_list("following_id", flat=True))
        suggested = (
            User.objects.exclude(id__in=following_ids + [request.user.id])
            .select_related("profile")
            .annotate(followers_count=Count("followers_rel"))
            .order_by("-followers_count")[:4]
        )
    else:
        unread_count = 0
        suggested = (
            User.objects.select_related("profile")
            .annotate(followers_count=Count("followers_rel"))
            .order_by("-followers_count")[:4]
        )
    return {
        "unread_notifications": unread_count,
        "suggested_users": suggested,
    }
