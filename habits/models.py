from django.db import models


class Habit(models.Model):
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "created_at": self.created_at.isoformat()}


class CheckIn(models.Model):
    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name="checkins")
    day = models.DateField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["habit", "day"], name="one_checkin_per_habit_per_day")
        ]
