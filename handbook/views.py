from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_safe

from .markdown import render_note
from .models import Category, HomePage, Note


def navigation():
    # Build the tree in two queries, regardless of depth.
    nodes = {c.pk: c for c in Category.objects.all()}
    roots = []
    for node in nodes.values():
        node.branches = []
        node.entries = []
    for node in nodes.values():
        siblings = nodes[node.parent_id].branches if node.parent_id else roots
        siblings.append(node)
    for note in Note.objects.filter(published=True).only("title", "category_id"):
        nodes[note.category_id].entries.append(note)

    ordered = []

    def collect(branches):
        visible = []
        for branch in branches:
            ordered.extend(branch.entries)
            branch.branches = collect(branch.branches)
            if branch.entries or branch.branches:
                visible.append(branch)
        return visible

    return collect(roots), nodes, ordered


@require_safe
def read(request, pk=None):
    roots, nodes, ordered = navigation()
    if pk is None:
        if not ordered:
            return render(request, "handbook/read.html")
        preferred = HomePage.objects.values_list("note_id", flat=True).first()
        pk = next((item.pk for item in ordered if item.pk == preferred), ordered[0].pk)
    note = get_object_or_404(Note, published=True, pk=pk)
    index = ordered.index(note)
    path = []
    category = nodes[note.category_id]
    while category:
        path.append(category)
        category = nodes.get(category.parent_id)
    return render(request, "handbook/read.html", {
        "roots": roots, "path": path[::-1], "note": note, "total": len(ordered),
        "previous": ordered[index - 1] if index else None,
        "following": ordered[index + 1] if index + 1 < len(ordered) else None,
        **render_note(note.body),
    })


@require_safe
def search(request):
    term = request.GET.get("q", "").strip()[:100]
    notes = Note.objects.filter(published=True)
    if term:
        notes = notes.filter(
            Q(title__icontains=term) | Q(body__icontains=term)
            | Q(tags__icontains=term) | Q(category__name__icontains=term)
        )
    return JsonResponse({"results": [
        {"title": n.title, "url": n.get_absolute_url(), "category": n.category.name}
        for n in notes.select_related("category").defer("body")[:50]
    ]})
