from django.conf import settings
from django.db import models

from apps.blog.services.post_image_path import post_image_file_path
from apps.destinations.services.generate_slug import generate_unique_slug


class Post(models.Model):
    title = models.CharField(max_length=100)
    slug = models.SlugField(max_length=150, unique=True)
    content = models.TextField()
    excerpt = models.TextField(blank=True)
    image = models.ImageField(
        upload_to=post_image_file_path,
        blank=True,
        null=True
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="posts"
    )
    published_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ("-published_at",)
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["published_at"]),
            models.Index(fields=["is_published"]),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(
                model=Post, value=self.title
            )

        super().save(*args, **kwargs)


class Comment(models.Model):
    post = models.ForeignKey(
        Post, on_delete=models.CASCADE, related_name="post_comments"
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="author_comments"
    )
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_approved = models.BooleanField(default=False)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return f"{self.post.title} - {self.author} {self.created_at}"


class PostLike(models.Model):
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="likes"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="liked_posts"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "Post Like"
        verbose_name_plural = "Post Likes"
        constraints = [
            models.UniqueConstraint(
                fields=["post", "user"],
                name="unique_user_like_per_post"
            )
        ]

    def __str__(self):
        return f"{self.user} -> {self.post}"
