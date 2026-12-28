import io
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw, ImageFont

from social.models import Comment, Follow, Like, Notification, Post, Profile


def _make_banner_image(label: str, subtitle: str, c1: tuple, c2: tuple) -> ContentFile:
    w, h = 900, 480
    img = Image.new("RGB", (w, h), c1)
    draw = ImageDraw.Draw(img)
    for y in range(h):
        r_ratio = y / h
        r = int(c1[0] * (1 - r_ratio) + c2[0] * r_ratio)
        g = int(c1[1] * (1 - r_ratio) + c2[1] * r_ratio)
        b = int(c1[2] * (1 - r_ratio) + c2[2] * r_ratio)
        draw.line([(0, y), (w, y)], fill=(r, g, b))

    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.ellipse((560, -100, 1020, 360), fill=(255, 255, 255, 34))
    od.ellipse((-120, 220, 320, 660), fill=(255, 255, 255, 24))
    od.rounded_rectangle((60, 60, 840, 420), radius=30, fill=(255, 255, 255, 26), outline=(255, 255, 255, 80), width=2)
    img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    draw = ImageDraw.Draw(img)

    try:
        f_big = ImageFont.truetype("arialbd.ttf", 44)
        f_sub = ImageFont.truetype("arial.ttf", 24)
    except Exception:
        f_big = ImageFont.load_default()
        f_sub = ImageFont.load_default()

    draw.text((450, 215), label, fill=(255, 255, 255), font=f_big, anchor="mm")
    draw.text((450, 275), subtitle, fill=(235, 240, 255), font=f_sub, anchor="mm")

    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return ContentFile(buf.getvalue())


class Command(BaseCommand):
    help = "Seed PulseNet with demo users, posts, images, likes, comments, and follows."

    def handle(self, *args, **options):
        admin, created = User.objects.get_or_create(
            username="admin",
            defaults={"email": "admin@pulsenet.dev", "first_name": "Pulse", "last_name": "Admin", "is_staff": True, "is_superuser": True},
        )
        if created:
            admin.set_password("admin123")
            admin.save()

        users_meta = [
            ("maya", "Maya", "Chen", "Full-stack dev building clean tools & coffee lovers club.", "Seattle, WA", "#6366f1", True),
            ("alex", "Alex", "Rivera", "UI/UX designer exploring micro-interactions & design systems.", "Austin, TX", "#0ea5e9", True),
            ("priya", "Priya", "Nair", "Python backend engineer • Open source contributor • Runner.", "Bengaluru, IN", "#10b981", False),
            ("liam", "Liam", "Brooks", "Tech photographer & indie hacker sharing weekly builds.", "Toronto, CA", "#f43f5e", False),
        ]
        users = {}
        for uname, fn, ln, bio, loc, color, verified in users_meta:
            u, created = User.objects.get_or_create(
                username=uname,
                defaults={"email": f"{uname}@pulsenet.dev", "first_name": fn, "last_name": ln},
            )
            if created:
                u.set_password("demo1234")
                u.save()
            profile, _ = Profile.objects.get_or_create(user=u)
            profile.bio = bio
            profile.location = loc
            profile.accent_color = color
            profile.is_verified = verified
            profile.save()
            users[uname] = u

        # Follows graph
        follow_pairs = [
            ("maya", "alex"), ("maya", "priya"), ("maya", "liam"),
            ("alex", "maya"), ("alex", "priya"),
            ("priya", "maya"), ("priya", "liam"),
            ("liam", "maya"), ("liam", "alex"),
        ]
        for f, t in follow_pairs:
            Follow.objects.get_or_create(follower=users[f], following=users[t])

        if Post.objects.count() == 0:
            p1 = Post.objects.create(
                author=users["maya"],
                content="Just shipped my CodeAlpha Task 2 social media platform using Django, SQLite, and vanilla JS! Features live likes, instant comments, user profiles, and a follow graph. #webdev #django #codealpha",
            )
            p1.image.save("launch-pulsenet.png", _make_banner_image("PulseNet v1.0", "Django • REST API • Live Social Feed", (79, 70, 229), (14, 165, 233)), save=True)

            p2 = Post.objects.create(
                author=users["alex"],
                content="Design tip of the day: consistent 8px spacing, crisp contrast ratios, and generous whitespace instantly make any dashboard feel 10× calmer and more trustworthy. What's your go-to CSS rule?",
            )

            p3 = Post.objects.create(
                author=users["priya"],
                content="Morning 5K done, now diving into database indexing benchmarks in SQLite vs PostgreSQL. Reminder: always inspect your query plans before blaming the ORM!",
            )
            p3.image.save("db-indexing.png", _make_banner_image("Query Tuning 101", "Indexes • Select Related • Zero N+1", (5, 150, 105), (15, 23, 42)), save=True)

            p4 = Post.objects.create(
                author=users["liam"],
                content="Golden hour shot from the desk setup while wrapping up side projects this weekend. Keep building small things consistently — momentum compounds faster than you think!",
            )
            p4.image.save("golden-desk.png", _make_banner_image("Build in Public", "Ship Daily • Learn Fast • Stay Curious", (190, 24, 93), (249, 115, 22)), save=True)

            # Likes & comments
            for post, likers in [(p1, ["alex", "priya", "liam"]), (p2, ["maya", "liam"]), (p3, ["maya", "alex"]), (p4, ["maya", "priya"])]:
                for lk in likers:
                    Like.objects.get_or_create(post=post, user=users[lk])

            Comment.objects.create(post=p1, author=users["alex"], content="Super clean UI! Love the instant like animations.")
            Comment.objects.create(post=p1, author=users["priya"], content="Congrats on the launch! Are you adding WebSockets next?")
            Comment.objects.create(post=p2, author=users["maya"], content="100% agree — limiting font sizes to a clear 4-step scale helps too.")
            Comment.objects.create(post=p3, author=users["liam"], content="`select_related` literally cut one of my endpoints from 40 queries to 2.")

            Notification.objects.create(recipient=users["maya"], actor=users["alex"], kind=Notification.Kind.COMMENT, post=p1)
            Notification.objects.create(recipient=users["maya"], actor=users["priya"], kind=Notification.Kind.LIKE, post=p1)
            Notification.objects.create(recipient=users["maya"], actor=users["liam"], kind=Notification.Kind.FOLLOW)

        self.stdout.write(self.style.SUCCESS(
            f"Seeded PulseNet: {User.objects.count()} users, {Post.objects.count()} posts, {Comment.objects.count()} comments. Demo login: maya / demo1234"
        ))
