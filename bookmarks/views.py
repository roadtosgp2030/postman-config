from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from common.http import error, parse_json

from .models import Bookmark

validate_url = URLValidator(schemes=["http", "https"])


def _optional_text(data, field, max_length):
    value = data.get(field, "")
    if not isinstance(value, str) or len(value.strip()) > max_length:
        return None, f"'{field}' must be a string of at most {max_length} characters"
    return value.strip(), None


@csrf_exempt
@require_http_methods(["GET", "POST"])
def bookmark_collection(request):
    """GET /api/bookmarks/ (optional ?tag=) and POST /api/bookmarks/."""
    if request.method == "GET":
        bookmarks = Bookmark.objects.all()
        tag = request.GET.get("tag")
        if tag:
            bookmarks = bookmarks.filter(tag=tag)
        return JsonResponse(
            {"count": bookmarks.count(), "results": [b.to_dict() for b in bookmarks]}
        )

    data, err = parse_json(request)
    if err:
        return err
    url = data.get("url")
    if not isinstance(url, str) or not url.strip():
        return error("'url' is required")
    url = url.strip()
    try:
        validate_url(url)
    except ValidationError:
        return error("'url' must be a valid http or https URL")
    if len(url) > 500:
        return error("'url' must be at most 500 characters")
    title, message = _optional_text(data, "title", 200)
    if message:
        return error(message)
    tag, message = _optional_text(data, "tag", 50)
    if message:
        return error(message)
    if Bookmark.objects.filter(url=url).exists():
        return error("This URL is already bookmarked", status=409)
    bookmark = Bookmark.objects.create(url=url, title=title, tag=tag)
    return JsonResponse(bookmark.to_dict(), status=201)


@csrf_exempt
@require_http_methods(["DELETE"])
def bookmark_detail(request, pk):
    """DELETE /api/bookmarks/<id>/"""
    bookmark = Bookmark.objects.filter(pk=pk).first()
    if bookmark is None:
        return error("Bookmark not found", status=404)
    bookmark.delete()
    return HttpResponse(status=204)
