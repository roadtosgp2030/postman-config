from django.db import models
from django.utils import timezone


class Expense(models.Model):
    class Category(models.TextChoices):
        FOOD = "food", "Food"
        TRANSPORT = "transport", "Transport"
        BILLS = "bills", "Bills"
        FUN = "fun", "Fun"
        OTHER = "other", "Other"

    description = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(
        max_length=20, choices=Category.choices, default=Category.OTHER
    )
    spent_on = models.DateField(default=timezone.localdate)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-spent_on", "-id"]

    def to_dict(self):
        # Amounts are strings ("12.50") so clients never see float rounding.
        return {
            "id": self.id,
            "description": self.description,
            "amount": f"{self.amount:.2f}",
            "category": self.category,
            "spent_on": self.spent_on.isoformat(),
        }
