from django.contrib import messages
from django.db.models import Prefetch
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_safe

from .countries import (
    get_countries,
    get_country,
    get_country_by_alpha3,
    get_regions,
    flag_asset_path,
)
from .forms import CountryFilterForm, DebatePostForm, DebateReportForm, NewsFilterForm
from .models import DebatePost, DebateReport, DebateTopic
from .news import NEWS_TOPICS, NewsUnavailable, fetch_news


POST_INTERVAL_SECONDS = 30


def _render(request, template_name, context=None, status=200):
    page_context = {"active_page": "debate"}
    if context:
        page_context.update(context)
    return render(request, template_name, page_context, status=status)


def _news_data(topic="all", region="", country_code=""):
    try:
        news = fetch_news(topic)
    except NewsUnavailable:
        return [], None, True, False

    country = get_country(country_code) if country_code else None
    filtered = []
    for cached_article in news["articles"]:
        source_country = get_country(cached_article["source_country_code"])
        if country and cached_article["source_country_code"] != country["code"]:
            continue
        if region and (not source_country or source_country["region"] != region):
            continue
        filtered.append(
            {
                **cached_article,
                "source_country_name": (
                    source_country["name_es"]
                    if source_country
                    else cached_article["source_country"]
                ),
            }
        )
    return filtered, news["updated_at"], False, news.get("is_stale", False)


def _topic_news_context(topic="all", region="", country_code=""):
    articles, updated_at, news_error, news_stale = _news_data(
        topic,
        region,
        country_code,
    )
    return {
        "articles": articles,
        "news_updated_at": updated_at,
        "news_error": news_error,
        "news_stale": news_stale,
    }


def _rate_limited(request, session_key):
    last_submission = request.session.get(session_key)
    if not last_submission:
        return False
    elapsed = timezone.now().timestamp() - float(last_submission)
    return elapsed < POST_INTERVAL_SECONDS


@require_safe
def overview(request):
    context = {
        "topics": DebateTopic.objects.filter(
            status__in=(DebateTopic.Status.OPEN, DebateTopic.Status.CLOSED),
        )[:4],
        "news": _topic_news_context(),
    }
    return _render(request, "debate/home.html", context)


@require_safe
def news_page(request):
    countries = get_countries()
    regions = get_regions()
    form = NewsFilterForm(request.GET, countries=countries, regions=regions)
    if not form.is_valid():
        return _render(
            request,
            "debate/news.html",
            {
                "form": form,
                "articles": [],
                "news_error": False,
                "news_stale": False,
            },
            status=400,
        )

    topic = form.cleaned_data.get("topic") or "all"
    region = form.cleaned_data.get("region") or ""
    country = form.cleaned_data.get("country") or ""
    context = {
        "form": form,
        "topic_label": NEWS_TOPICS[topic]["label"],
        **_topic_news_context(topic, region, country),
    }
    return _render(request, "debate/news.html", context)


@require_safe
def country_list(request):
    countries = get_countries()
    regions = get_regions()
    form = CountryFilterForm(request.GET, regions=regions)
    if not form.is_valid():
        return _render(
            request,
            "debate/countries.html",
            {"form": form, "countries": []},
            status=400,
        )

    query = form.cleaned_data.get("q", "").casefold()
    region = form.cleaned_data.get("region", "")
    filtered_countries = [
        {
            **country,
            "flag_path": flag_asset_path(country["code"]),
        }
        for country in countries
        if (not region or country["region"] == region)
        and (
            not query
            or query in country["name_es"].casefold()
            or query in country["official_name_es"].casefold()
            or query in country["name"].casefold()
            or query in country["official_name"].casefold()
        )
    ]
    return _render(
        request,
        "debate/countries.html",
        {
            "form": form,
            "countries": filtered_countries,
            "total_countries": len(countries),
        },
    )


@require_safe
def country_detail(request, code):
    country = get_country(code)
    if country is None:
        return HttpResponse(status=404)
    country = dict(country)
    country["flag_path"] = flag_asset_path(country["code"])
    country["languages_text"] = ", ".join(country["languages"])
    country["currencies_text"] = ", ".join(
        currency["name"] for currency in country["currencies"] if currency.get("name")
    )
    country["borders_text"] = ", ".join(
        border["name_es"]
        for border_code in country["borders"]
        if (border := get_country_by_alpha3(border_code)) is not None
    )

    articles, updated_at, news_error, news_stale = _news_data(
        country_code=country["code"],
    )
    return _render(
        request,
        "debate/country_detail.html",
        {
            "country": country,
            "articles": articles[:5],
            "news_updated_at": updated_at,
            "news_error": news_error,
            "news_stale": news_stale,
        },
    )


@require_http_methods(["GET", "HEAD", "POST"])
def topic_detail(request, slug):
    topic = get_object_or_404(
        DebateTopic.objects.filter(
            status__in=(DebateTopic.Status.OPEN, DebateTopic.Status.CLOSED),
        ),
        slug=slug,
    )
    if request.method == "POST":
        if topic.status != DebateTopic.Status.OPEN:
            return HttpResponse(status=403)
        parent_id = request.POST.get("parent", "").strip()
        parent = None
        if parent_id:
            try:
                parent_id = int(parent_id)
            except ValueError:
                return HttpResponse(status=404)
            parent = get_object_or_404(
                DebatePost.objects.filter(
                    topic=topic,
                    parent__isnull=True,
                    status=DebatePost.Status.PUBLISHED,
                ),
                pk=parent_id,
            )
        form = DebatePostForm(
            request.POST,
            prefix="reply" if parent else None,
        )
        if _rate_limited(request, "debate_last_post_at"):
            form.add_error(None, "Esperá unos segundos antes de enviar otro aporte.")
            return _topic_page(
                request,
                topic,
                DebatePostForm() if parent else form,
                status=429,
                reply_parent_id=parent.pk if parent else None,
                reply_form=form if parent else None,
            )
        if form.is_valid():
            post = form.save(commit=False)
            post.topic = topic
            post.parent = parent
            post.full_clean()
            post.save()
            request.session["debate_last_post_at"] = timezone.now().timestamp()
            messages.success(
                request,
                "Tu aporte quedó pendiente de moderación. No será visible hasta que lo revise el equipo.",
            )
            return redirect("site:debate_topic", slug=topic.slug)
        return _topic_page(
            request,
            topic,
            DebatePostForm() if parent else form,
            status=400,
            reply_parent_id=parent.pk if parent else None,
            reply_form=form if parent else None,
        )

    return _topic_page(request, topic, DebatePostForm())


def _topic_page(
    request,
    topic,
    form,
    status=200,
    report_form=None,
    reply_parent_id=None,
    reply_form=None,
    report_post_id=None,
):
    published_replies = DebatePost.objects.filter(
        status=DebatePost.Status.PUBLISHED,
    ).order_by("created_at")
    posts = (
        DebatePost.objects.filter(
            topic=topic,
            parent__isnull=True,
            status=DebatePost.Status.PUBLISHED,
        )
        .prefetch_related(
            Prefetch("replies", queryset=published_replies, to_attr="published_replies")
        )
        .order_by("created_at")
    )
    return _render(
        request,
        "debate/topic.html",
        {
            "topic": topic,
            "posts": posts,
            "form": form,
            "report_form": report_form or DebateReportForm(),
            "reply_parent_id": reply_parent_id,
            "reply_form": reply_form,
            "report_post_id": report_post_id,
            "report_url": reverse("site:debate_report", kwargs={"slug": topic.slug}),
        },
        status=status,
    )


@require_http_methods(["POST"])
def report_post(request, slug):
    topic = get_object_or_404(
        DebateTopic.objects.filter(
            status__in=(DebateTopic.Status.OPEN, DebateTopic.Status.CLOSED),
        ),
        slug=slug,
    )
    try:
        post_id = int(request.POST.get("post", "").strip())
    except ValueError:
        return HttpResponse(status=404)
    post = get_object_or_404(
        DebatePost.objects.filter(
            topic=topic,
            status=DebatePost.Status.PUBLISHED,
        ),
        pk=post_id,
    )
    form = DebateReportForm(request.POST)
    if _rate_limited(request, "debate_last_report_at"):
        form.add_error(None, "Esperá unos segundos antes de enviar otro reporte.")
        return _topic_page(
            request,
            topic,
            DebatePostForm(),
            status=429,
            report_form=form,
            report_post_id=post.pk,
        )
    if not form.is_valid():
        return _topic_page(
            request,
            topic,
            DebatePostForm(),
            status=400,
            report_form=form,
            report_post_id=post.pk,
        )

    report = form.save(commit=False)
    report.post = post
    report.full_clean()
    report.save()
    request.session["debate_last_report_at"] = timezone.now().timestamp()
    messages.success(request, "Gracias. El equipo de moderación revisará el reporte.")
    return redirect("site:debate_topic", slug=topic.slug)
