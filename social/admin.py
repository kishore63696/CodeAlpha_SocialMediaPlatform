from django.contrib import admin
from .models import Comment, Follow, Like, Notification, Post, Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "location", "is_verified", "updated_at")
    search_fields = ("user__username", "user__email", "bio")


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("id", "author", "short_content", "created_at")
    search_fields = ("content", "author__username")
    list_filter = ("created_at",)

    @admin.display(description="Content")
    def short_content(self, obj):
        return obj.content[:60]


admin.site.register(Comment)
admin.site.register(Like)
admin.site.register(Follow)
admin.site.register(Notification)
