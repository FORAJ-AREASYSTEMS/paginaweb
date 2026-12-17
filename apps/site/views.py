from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_safe

from apps.content.models import (
    Event,
    FrequentlyAskedQuestion,
    InstitutionalContent,
    VolunteerOpportunity,
)


def _render_page(request, page, extra_context=None):
    context = {"active_page": page}
    if extra_context:
        context.update(extra_context)

    return render(
        request,
        f"site/{page}.html",
        context,
    )


@require_safe
def home(request):
    next_event = Event.objects.filter(
        is_published=True,
        status=Event.Status.UPCOMING,
        event_date__gte=timezone.now(),
    ).order_by("event_date").first()
    return _render_page(request, "home", {"next_event": next_event})


@require_safe
def about(request):
    content = InstitutionalContent.objects.filter(
        publication_status=InstitutionalContent.PublicationStatus.PUBLISHED,
    )
    return _render_page(request, "nosotros", {"institutional_content": content})


@require_safe
def events(request):
    events = Event.objects.filter(is_published=True)
    return _render_page(request, "eventos", {"events": events})


@require_safe
def volunteer(request):
    opportunities = VolunteerOpportunity.objects.filter(is_published=True)
    return _render_page(
        request,
        "voluntariado",
        {"opportunities": opportunities},
    )


@require_safe
def debate(request):
    return _render_page(request, "debate")


@require_safe
def questions(request):
    questions = FrequentlyAskedQuestion.objects.filter(is_published=True)
    return _render_page(request, "preguntas", {"questions": questions})


@require_safe
def search(request):
    return _render_page(
        request,
        "buscador",
        {"search_query": request.GET.get("q", "")[:120]},
    )
