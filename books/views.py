import json

from django.db.models import Avg, Count
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods

from .models import Book

EDITABLE_FIELDS = ("title", "author", "status", "pages", "current_page", "rating")


def _error(message, status=400):
    return JsonResponse({"error": message}, status=status)


def _parse_body(request):
    try:
        data = json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return None, _error("Invalid JSON body")
    if not isinstance(data, dict):
        return None, _error("JSON body must be an object")
    return data, None


def _validate(data, partial):
    """Return (clean_data, error_message)."""
    clean = {k: v for k, v in data.items() if k in EDITABLE_FIELDS}

    if not partial:
        for field in ("title", "author"):
            if not str(clean.get(field, "")).strip():
                return None, f"'{field}' is required"

    for field in ("title", "author"):
        if field in clean and not str(clean[field]).strip():
            return None, f"'{field}' must not be empty"

    if "status" in clean and clean["status"] not in Book.Status.values:
        return None, f"'status' must be one of {Book.Status.values}"

    for field in ("pages", "current_page"):
        if field in clean and (
            not isinstance(clean[field], int)
            or isinstance(clean[field], bool)
            or clean[field] < 0
        ):
            return None, f"'{field}' must be a non-negative integer"

    if clean.get("rating") is not None:
        rating = clean["rating"]
        if not isinstance(rating, int) or isinstance(rating, bool) or not 1 <= rating <= 5:
            return None, "'rating' must be an integer from 1 to 5"

    return clean, None


def _check_progress(book):
    if book.pages and book.current_page > book.pages:
        return "'current_page' cannot exceed 'pages'"
    return None


@csrf_exempt
@require_http_methods(["GET", "POST"])
def book_collection(request):
    """GET /api/books/ -> list (optional ?status=), POST /api/books/ -> create."""
    if request.method == "GET":
        books = Book.objects.all()
        status = request.GET.get("status")
        if status:
            if status not in Book.Status.values:
                return _error(f"'status' must be one of {Book.Status.values}")
            books = books.filter(status=status)
        return JsonResponse({"count": books.count(), "results": [b.to_dict() for b in books]})

    data, err = _parse_body(request)
    if err:
        return err
    clean, message = _validate(data, partial=False)
    if message:
        return _error(message)
    book = Book(**clean)
    message = _check_progress(book)
    if message:
        return _error(message)
    book.save()
    return JsonResponse(book.to_dict(), status=201)


@csrf_exempt
@require_http_methods(["GET", "PATCH", "DELETE"])
def book_detail(request, pk):
    """GET / PATCH / DELETE /api/books/<id>/"""
    book = Book.objects.filter(pk=pk).first()
    if book is None:
        return _error("Book not found", status=404)

    if request.method == "GET":
        return JsonResponse(book.to_dict())

    if request.method == "DELETE":
        book.delete()
        return HttpResponse(status=204)

    data, err = _parse_body(request)
    if err:
        return err
    clean, message = _validate(data, partial=True)
    if message:
        return _error(message)
    for field, value in clean.items():
        setattr(book, field, value)
    message = _check_progress(book)
    if message:
        return _error(message)
    book.save()
    return JsonResponse(book.to_dict())


@require_GET
def book_stats(request):
    """GET /api/books/stats/ -> totals per status, average rating, pages read."""
    per_status = {s: 0 for s in Book.Status.values}
    for row in Book.objects.values("status").annotate(n=Count("id")):
        per_status[row["status"]] = row["n"]
    avg = Book.objects.exclude(rating=None).aggregate(avg=Avg("rating"))["avg"]
    pages_read = sum(
        b.pages if b.status == Book.Status.FINISHED else b.current_page
        for b in Book.objects.all()
    )
    return JsonResponse(
        {
            "total": sum(per_status.values()),
            "by_status": per_status,
            "average_rating": round(avg, 2) if avg is not None else None,
            "pages_read": pages_read,
        }
    )
