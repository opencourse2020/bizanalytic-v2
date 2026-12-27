from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from apps.analytics.views import private
from apps.reports.presentation import entity_label

from . import services, wizard
from .inputs import SOURCE_CHOICES, Invalid, limits
from .models import ScenarioDraft


@private
@require_http_methods(["GET", "HEAD", "POST"])
@transaction.atomic
def guided(request, workspace, pk):
    jobs = services.history(request.user, workspace.pk).defer(None).select_related("scenario")
    if request.method == "POST":
        jobs = jobs.select_for_update(of=("self",))
    job = get_object_or_404(jobs, pk=pk, state="complete", scenario__inputs={})
    run = services.check(job.scenario)
    if (
        job.evidence.get("input_reference") != job.scenario.signature
        or job.evidence.get("pins") != job.scenario.pins
    ):
        raise Http404
    all_groups = job.evidence["screening"]["groups"]
    currency = run.context["options"]["currency"]
    draft = ScenarioDraft.objects.filter(screening=job).first() or ScenarioDraft(screening=job)
    errors = []
    status = 200
    try:
        page, groups = wizard.group_page(all_groups, request.GET, currency)
    except Invalid as exc:
        return render(
            request, "p5c/guided.html", {"workspace": workspace, "error": str(exc)}, status=400
        )
    if request.method == "POST":
        try:
            if request.POST.get("version") != str(draft.revision):
                return render(
                    request,
                    "p5c/guided.html",
                    {"workspace": workspace, "error": "Draft changed. Reload before editing."},
                    status=409,
                )
            action = request.POST.get("action")
            if action in ("save_group", "remove_group"):
                key = request.POST.get("group_id")
                if key not in {row["group_id"] for row in groups}:
                    raise Invalid("Select a group from this page.")
                if action == "remove_group":
                    draft.cohorts = {k: v for k, v in draft.cohorts.items() if k != key}
                else:
                    draft.cohorts = wizard.update_cohort(request.POST, draft.cohorts, key)
                draft.reviewed = {}
            elif action == "review":
                if not draft.cohorts or not draft.cohorts.keys() <= all_groups.keys():
                    raise Invalid("Select groups from this screen.")
                draft.reviewed = wizard.payload(request.POST, draft.cohorts, currency)
            elif action == "submit":
                if (
                    not draft.reviewed
                    or request.POST.get("confirm") != "on"
                    or request.POST.get("revision") != wizard.review_token(job, draft)
                ):
                    raise Invalid("Review and confirm the current draft.")
                execution = services.submit(
                    request.user, workspace.pk, run.pk, draft.reviewed, confirmed=True
                )
                return redirect("optimization:detail", workspace.pk, execution.pk)
            else:
                raise Invalid("Unknown wizard action.")
            draft.revision += 1
            draft.save()
            return redirect(request.get_full_path())
        except (Invalid, ValidationError) as exc:
            errors.extend(exc.messages if isinstance(exc, wizard.FormErrors) else [str(exc)])
            status = 400
    selected_key = request.GET.get("group")
    if selected_key and selected_key not in {row["group_id"] for row in groups}:
        raise Http404
    group = draft.cohorts.get(selected_key, {})
    offers = list(group.get("offers", {}).items())
    try:
        offer_count = int(request.GET.get("offers", max(1, len(offers))))
        variation_count = int(
            request.GET.get("variations", len(draft.reviewed.get("variations", [])))
        )
        if (
            not 1 <= offer_count <= limits()["alternatives"]
            or not 0 <= variation_count <= limits()["variations"]
        ):
            raise ValueError
    except ValueError:
        return render(
            request,
            "p5c/guided.html",
            {"workspace": workspace, "error": "Unsupported number of input rows."},
            status=400,
        )

    group_data = request.POST if errors and action == "save_group" else None
    plan_data = request.POST if errors and action == "review" else None

    def posted_count(data, prefix, fallback, maximum):
        if data is None:
            return fallback
        try:
            return min(max(int(data.get(f"{prefix}-TOTAL_FORMS", fallback)), 0), maximum)
        except ValueError:
            return fallback

    offer_count = posted_count(group_data, "offers", offer_count, limits()["alternatives"])
    variation_count = posted_count(plan_data, "variations", variation_count, limits()["variations"])

    def initial(values):
        values = values.copy()
        for key in ("target", "qualification", "share", "quality"):
            if key in values and type(values[key]) is int:
                values[key] = f"{values[key] // 100}.{values[key] % 100:02d}"
        if "eligible" in values:
            values["eligible"] = "yes" if values["eligible"] else "no"
        return values

    def offer_row(i):
        carrier, values = offers[i] if i < len(offers) else ("", {})
        return wizard.OfferForm(
            group_data, initial=dict(initial(values), carrier=carrier), prefix=f"offers-{i}"
        )

    carriers = sorted(
        {carrier for cohort in draft.cohorts.values() for carrier in cohort["offers"]}
    )
    reviewed_base = draft.reviewed.get("base", {})
    saved_variations = draft.reviewed.get("variations", [])

    def variation_form(index):
        values = dict(saved_variations[index]) if index < len(saved_variations) else {}
        if values.get("field") in ("share", "target") and isinstance(values.get("value"), int):
            value = values["value"]
            values["value"] = f"{value // 100}.{value % 100:02d}"
        return wizard.VariationForm(plan_data, prefix=f"variations-{index}", initial=values)

    return render(
        request,
        "p5c/guided.html",
        dict(
            reviewed_groups=[
                {
                    "group_id": key,
                    "lane_label": entity_label(
                        {"dimension": "lane", "label": all_groups[key]["definition"]["lane"]}
                    ),
                }
                for key in draft.cohorts
            ],
            workspace=workspace,
            screening_id=pk,
            analysis=run,
            groups=groups,
            page=page,
            page_size=page.paginator.per_page,
            selected=draft.cohorts,
            version=draft.revision,
            revision=wizard.review_token(job, draft) if draft.reviewed else "",
            reviewed=draft.reviewed,
            errors=errors,
            source_choices=SOURCE_CHOICES,
            selected_key=selected_key,
            cohort_form=wizard.CohortForm(group_data, initial=initial(group)),
            offers=[offer_row(i) for i in range(offer_count)],
            totals=[
                wizard.TotalForm(
                    plan_data,
                    initial={"carrier": c, "capacity": reviewed_base.get("totals", {}).get(c)},
                    prefix=f"totals-{i}",
                )
                for i, c in enumerate(carriers)
            ],
            variations=[variation_form(i) for i in range(variation_count)],
            offer_form=wizard.OfferForm(prefix="offers-0"),
            plan_form=wizard.PlanForm(plan_data, initial=reviewed_base),
            total_form=wizard.TotalForm(prefix="totals-0"),
            variation_form=wizard.VariationForm(prefix="variations-0"),
            counts={
                k: v
                for k, v in job.evidence["screening"].items()
                if k not in ("groups", "historical_gross")
            },
            selected_rows=sum(all_groups[k]["rows"] for k in draft.cohorts),
        ),
        status=status,
    )
