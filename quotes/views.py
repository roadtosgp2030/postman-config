from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods

from common.http import error, parse_json

from .models import Quote


@csrf_exempt
@require_http_methods(["GET", "POST"])
def quote_collection(request):
    """GET /api/quotes/ (optional ?tag=) and POST /api/quotes/."""
    if request.method == "GET":
        quotes = Quote.objects.all()
        tag = request.GET.get("tag")
        if tag:
            quotes = quotes.filter(tag=tag)
        return JsonResponse({"count": quotes.count(), "results": [q.to_dict() for q in quotes]})

    data, err = parse_json(request)
    if err:
        return err
    for field in ("text", "author"):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            return error(f"'{field}' is required")
    tag = data.get("tag", "")
    if not isinstance(tag, str) or len(tag) > 50:
        return error("'tag' must be a string of at most 50 characters")
    quote = Quote.objects.create(
        text=data["text"].strip(), author=data["author"].strip(), tag=tag.strip()
    )
    return JsonResponse(quote.to_dict(), status=201)


@require_GET
def quote_random(request):
    """GET /api/quotes/random/ (optional ?tag=) returns one random quote."""
    quotes = Quote.objects.all()
    tag = request.GET.get("tag")
    if tag:
        quotes = quotes.filter(tag=tag)
    quote = quotes.order_by("?").first()
    if quote is None:
        return error("No quotes found", status=404)
    return JsonResponse(quote.to_dict())
