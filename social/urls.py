from django.urls import path
from . import views

app_name = "social"

urlpatterns = [
    path("", views.feed_view, name="feed"),
    path("posts/create/", views.post_create_view, name="post_create"),
    path("posts/<int:post_id>/", views.post_detail_view, name="post_detail"),
    path("posts/<int:post_id>/edit/", views.post_edit_view, name="post_edit"),
    path("posts/<int:post_id>/delete/", views.post_delete_view, name="post_delete"),
    path("posts/<int:post_id>/like/", views.toggle_like_view, name="toggle_like"),
    path("posts/<int:post_id>/comments/", views.comment_create_view, name="comment_create"),
    path("comments/<int:comment_id>/delete/", views.comment_delete_view, name="comment_delete"),
    path("u/<str:username>/", views.profile_view, name="profile"),
    path("u/<str:username>/follow/", views.toggle_follow_view, name="toggle_follow"),
    path("settings/profile/", views.profile_edit_view, name="profile_edit"),
    path("search/", views.search_view, name="search"),
    path("notifications/", views.notifications_view, name="notifications"),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("api/posts/", views.api_posts, name="api_posts"),
]
