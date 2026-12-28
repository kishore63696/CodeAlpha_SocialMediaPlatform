from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from social.models import Comment, Follow, Like, Notification, Post


class PulseNetTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="password123", first_name="Alice")
        self.bob = User.objects.create_user(username="bob", password="password123", first_name="Bob")
        self.post = Post.objects.create(author=self.alice, content="Hello PulseNet!")

    def test_feed_and_profile_render(self):
        res = self.client.get(reverse("social:feed"))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "Hello PulseNet!")

        res = self.client.get(reverse("social:profile", kwargs={"username": "alice"}))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "@alice")

    def test_like_comment_follow_create_notifications(self):
        self.client.login(username="bob", password="password123")

        res = self.client.post(
            reverse("social:toggle_like", kwargs={"post_id": self.post.id}),
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertTrue(res.json()["liked"])
        self.assertEqual(Like.objects.count(), 1)

        res = self.client.post(
            reverse("social:comment_create", kwargs={"post_id": self.post.id}),
            {"content": "Nice post!"},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertTrue(res.json()["ok"])
        self.assertEqual(Comment.objects.count(), 1)

        res = self.client.post(
            reverse("social:toggle_follow", kwargs={"username": "alice"}),
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertTrue(res.json()["following"])
        self.assertEqual(Follow.objects.count(), 1)

        self.assertEqual(Notification.objects.filter(recipient=self.alice).count(), 3)

    def test_api_posts(self):
        res = self.client.get(reverse("social:api_posts"))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["count"], 1)
