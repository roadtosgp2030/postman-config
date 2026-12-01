from datetime import date
from decimal import Decimal, InvalidOperation

from django.db.models import Sum
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods

from common.http import error, parse_json

from .models import Expense

MAX_AMOUNT = Decimal("99999999.99")


def _money(value):
    return f"{(value or Decimal('0')):.2f}"


def _parse_amount(value):
    """Return (Decimal, None) or (None, message). Accepts JSON numbers only."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None, "'amount' must be a number"
    try:
        amount = Decimal(str(value))
    except InvalidOperation:
        return None, "'amount' must be a number"
    if not amount.is_finite() or amount <= 0:
        return None, "'amount' must be greater than 0"
    if amount != amount.quantize(Decimal("0.01")):
        return None, "'amount' must have at most 2 decimal places"
    if amount > MAX_AMOUNT:
        return None, "'amount' is too large"
    return amount, None


@csrf_exempt
@require_http_methods(["GET", "POST"])
def expense_collection(request):
    """GET /api/expenses/ (optional ?category=) and POST /api/expenses/."""
    if request.method == "GET":
        expenses = Expense.objects.all()
        category = request.GET.get("category")
        if category:
            if category not in Expense.Category.values:
                return error(f"'category' must be one of {Expense.Category.values}")
            expenses = expenses.filter(category=category)
        total = expenses.aggregate(total=Sum("amount"))["total"]
        return JsonResponse(
            {
                "count": expenses.count(),
                "total": _money(total),
                "results": [e.to_dict() for e in expenses],
            }
        )

    data, err = parse_json(request)
    if err:
        return err
    description = data.get("description")
    if not isinstance(description, str) or not description.strip():
        return error("'description' is required")
    amount, message = _parse_amount(data.get("amount"))
    if message:
        return error(message)
    category = data.get("category", Expense.Category.OTHER)
    if category not in Expense.Category.values:
        return error(f"'category' must be one of {Expense.Category.values}")
    spent_on = timezone.localdate()
    if "spent_on" in data:
        try:
            spent_on = date.fromisoformat(data["spent_on"])
        except (TypeError, ValueError):
            return error("'spent_on' must be a date like 2026-12-31")
    expense = Expense.objects.create(
        description=description.strip(), amount=amount, category=category, spent_on=spent_on
    )
    return JsonResponse(expense.to_dict(), status=201)


@require_GET
def expense_summary(request):
    """GET /api/expenses/summary/ totals per category plus a grand total."""
    by_category = {c: Decimal("0") for c in Expense.Category.values}
    for row in Expense.objects.values("category").annotate(total=Sum("amount")):
        by_category[row["category"]] = row["total"]
    grand_total = sum(by_category.values(), Decimal("0"))
    return JsonResponse(
        {
            "count": Expense.objects.count(),
            "total": _money(grand_total),
            "by_category": {c: _money(v) for c, v in by_category.items()},
        }
    )
