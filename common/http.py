"""Small helpers shared by the JSON API views."""

import json

from django.http import JsonResponse


def error(message, status=400):
    return JsonResponse({"error": message}, status=status)


def parse_json(request):
    """Return (data, None) for a JSON object body, or (None, error_response)."""
    try:
        data = json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return None, error("Invalid JSON body")
    if not isinstance(data, dict):
        return None, error("JSON body must be an object")
    return data, None


def is_int(value):
    """True for real integers (bool is an int subclass in Python, so exclude it)."""
    return isinstance(value, int) and not isinstance(value, bool)
