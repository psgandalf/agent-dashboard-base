from django.db import models


class Todo(models.Model):
    title = models.CharField(max_length=255)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Active items first, newest first within each group.
        ordering = ["completed", "-created_at"]

    def __str__(self):
        return self.title
