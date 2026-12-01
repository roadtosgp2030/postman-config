from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Book(models.Model):
    class Status(models.TextChoices):
        WANT_TO_READ = "want_to_read", "Want to read"
        READING = "reading", "Reading"
        FINISHED = "finished", "Finished"

    title = models.CharField(max_length=200)
    author = models.CharField(max_length=120)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.WANT_TO_READ
    )
    pages = models.PositiveIntegerField(default=0)
    current_page = models.PositiveIntegerField(default=0)
    rating = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.title} - {self.author}"

    def to_dict(self):
        progress = round(self.current_page / self.pages * 100) if self.pages else 0
        return {
            "id": self.id,
            "title": self.title,
            "author": self.author,
            "status": self.status,
            "pages": self.pages,
            "current_page": self.current_page,
            "progress_percent": progress,
            "rating": self.rating,
            "created_at": self.created_at.isoformat(),
        }
