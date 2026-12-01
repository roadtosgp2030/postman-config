from django.db import models


class Quote(models.Model):
    text = models.TextField()
    author = models.CharField(max_length=120)
    tag = models.CharField(max_length=50, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def to_dict(self):
        return {
            "id": self.id,
            "text": self.text,
            "author": self.author,
            "tag": self.tag,
            "created_at": self.created_at.isoformat(),
        }
