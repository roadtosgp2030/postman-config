from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST

from common.http import error, parse_json

from .models import Todo

BOOLEAN_FILTERS = {"true": True, "false": False}


@csrf_exempt
@require_http_methods(["GET", "POST"])
def todo_collection(request):
    """GET /api/todos/ (optional ?done=true|false) and POST /api/todos/."""
    if request.method == "GET":
        todos = Todo.objects.all()
        done = request.GET.get("done")
        if done is not None:
            if done not in BOOLEAN_FILTERS:
                return error("'done' must be 'true' or 'false'")
            todos = todos.filter(done=BOOLEAN_FILTERS[done])
        return JsonResponse({"count": todos.count(), "results": [t.to_dict() for t in todos]})

    data, err = parse_json(request)
    if err:
        return err
    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        return error("'title' is required")
    priority = data.get("priority", Todo.Priority.NORMAL)
    if priority not in Todo.Priority.values:
        return error(f"'priority' must be one of {Todo.Priority.values}")
    todo = Todo.objects.create(title=title.strip(), priority=priority)
    return JsonResponse(todo.to_dict(), status=201)


@csrf_exempt
@require_POST
def todo_toggle(request, pk):
    """POST /api/todos/<id>/toggle/ flips the done flag."""
    todo = Todo.objects.filter(pk=pk).first()
    if todo is None:
        return error("Todo not found", status=404)
    todo.done = not todo.done
    todo.save(update_fields=["done"])
    return JsonResponse(todo.to_dict())
