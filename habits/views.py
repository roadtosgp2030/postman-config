from datetime import date

from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from common.http import error, parse_json

from .models import CheckIn, Habit
from .streaks import compute_streaks


def _streak_payload(habit):
    days = list(habit.checkins.values_list("day", flat=True))
    current, longest = compute_streaks(days, timezone.localdate())
    return {
        "habit_id": habit.id,
        "current_streak": current,
        "longest_streak": longest,
        "total_checkins": len(days),
    }


@csrf_exempt
@require_POST
def habit_create(request):
    """POST /api/habits/ creates a habit."""
    data, err = parse_json(request)
    if err:
        return err
    name = data.get("name")
    if not isinstance(name, str) or not name.strip():
        return error("'name' is required")
    if len(name.strip()) > 100:
        return error("'name' must be at most 100 characters")
    habit = Habit.objects.create(name=name.strip())
    return JsonResponse(habit.to_dict(), status=201)


@csrf_exempt
@require_POST
def habit_checkin(request, pk):
    """POST /api/habits/<id>/checkin/ records a day (default today; optional "date")."""
    habit = Habit.objects.filter(pk=pk).first()
    if habit is None:
        return error("Habit not found", status=404)
    data, err = parse_json(request)
    if err:
        return err
    today = timezone.localdate()
    day = today
    if "date" in data:
        try:
            day = date.fromisoformat(data["date"])
        except (TypeError, ValueError):
            return error("'date' must be a date like 2026-12-31")
        if day > today:
            return error("'date' cannot be in the future")
    if CheckIn.objects.filter(habit=habit, day=day).exists():
        return error(f"Already checked in on {day.isoformat()}", status=409)
    CheckIn.objects.create(habit=habit, day=day)
    payload = _streak_payload(habit)
    payload["date"] = day.isoformat()
    return JsonResponse(payload, status=201)


@require_GET
def habit_streak(request, pk):
    """GET /api/habits/<id>/streak/ current and longest streak."""
    habit = Habit.objects.filter(pk=pk).first()
    if habit is None:
        return error("Habit not found", status=404)
    return JsonResponse(_streak_payload(habit))
