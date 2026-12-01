from django.db import models


class Bookmark(models.Model):
    url = models.URLField(max_length=500, unique=True)
    title = models.CharField(max_length=200, blank=True, default="")
    tag = models.CharField(max_length=50, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def to_dict(self):
        return {
            "id": self.id,
            "url": self.url,
            "title": self.title,
            "tag": self.tag,
            "created_at": self.created_at.isoformat(),
        }
