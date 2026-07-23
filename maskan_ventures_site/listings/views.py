from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.http import FileResponse, Http404
import json
from django.db.models import Avg, Count
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from .models import Property, Testimonial, PartnerLogo, Article
from .forms import LeadCaptureForm

KENYAN_COUNTIES = [
    "Kiambu", "Nakuru", "Machakos", "Kajiado", "Nairobi", "Kilifi",
    "Nyeri", "Laikipia", "Murang'a", "Uasin Gishu", "Meru", "Kwale",
]


def _user_favorite_ids(request):
    if request.user.is_authenticated:
        from accounts.models import Favorite
        return set(Favorite.objects.filter(user=request.user).values_list("property_id", flat=True))
    return set()


def home(request):
    featured = Property.objects.active().filter(is_featured=True).order_by("display_order")[:6]
    top_pick = Property.objects.active().filter(is_top_pick=True).first()
    testimonials = Testimonial.objects.all()[:6]
    partners = PartnerLogo.objects.all()

    context = {
        "featured_properties": featured,
        "top_pick": top_pick,
        "testimonials": testimonials,
        "partners": partners,
        "counties": KENYAN_COUNTIES,
        "total_listings": Property.objects.active().count(),
        "contact_form": LeadCaptureForm(),
        "user_favorite_ids": _user_favorite_ids(request),
    }
    return render(request, "listings/home.html", context)


def _parse_decimal(value):
    try:
        return Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        return None


def property_search(request):
    county = request.GET.get("county", "").strip()
    location = request.GET.get("location", "").strip()
    property_type = request.GET.get("property_type", "").strip()
    price_min = request.GET.get("price_min", "").strip()
    price_max = request.GET.get("price_max", "").strip()
    acreage_min = request.GET.get("acreage_min", "").strip()
    acreage_max = request.GET.get("acreage_max", "").strip()

    results = Property.objects.active()
    if county:
        results = results.filter(county__iexact=county)
    if location:
        results = results.filter(location__icontains=location)
    if property_type:
        results = results.filter(property_type=property_type)

    price_min_val = _parse_decimal(price_min)
    if price_min_val is not None:
        results = results.filter(price__gte=price_min_val)
    price_max_val = _parse_decimal(price_max)
    if price_max_val is not None:
        results = results.filter(price__lte=price_max_val)

    acreage_min_val = _parse_decimal(acreage_min)
    if acreage_min_val is not None:
        results = results.filter(size_acres__gte=acreage_min_val)
    acreage_max_val = _parse_decimal(acreage_max)
    if acreage_max_val is not None:
        results = results.filter(size_acres__lte=acreage_max_val)

    context = {
        "results": results,
        "county": county,
        "location": location,
        "property_type": property_type,
        "price_min": price_min,
        "price_max": price_max,
        "acreage_min": acreage_min,
        "acreage_max": acreage_max,
        "counties": KENYAN_COUNTIES,
        "property_types": Property.PROPERTY_TYPE_CHOICES,
        "user_favorite_ids": _user_favorite_ids(request),
    }
    return render(request, "listings/search_results.html", context)


def property_detail(request, slug):
    property_obj = get_object_or_404(Property.objects.active(), slug=slug)
    related = Property.objects.active().filter(county=property_obj.county).exclude(id=property_obj.id)[:3]

    if request.user.is_authenticated:
        from accounts.models import ViewHistory
        ViewHistory.objects.update_or_create(user=request.user, property=property_obj)

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect(f"{reverse('accounts:login')}?next={request.path}")
        form = LeadCaptureForm(request.POST)
        if form.is_valid():
            lead = form.save(commit=False)
            lead.property = property_obj
            lead.source = "property_detail"
            lead.user = request.user
            lead.save()
            messages.success(request, "Thanks! An expert will reach out to you shortly about this property.")
            return redirect("listings:property_detail", slug=slug)
    else:
        form = LeadCaptureForm()

    appointment_form = None
    if request.user.is_authenticated:
        from accounts.forms import AppointmentForm
        appointment_form = AppointmentForm()

    context = {
        "property": property_obj, "related": related, "contact_form": form,
        "user_favorite_ids": _user_favorite_ids(request),
        "appointment_form": appointment_form,
    }
    return render(request, "listings/property_detail.html", context)


@login_required(login_url="accounts:login")
def submit_lead(request):
    """Handles the general homepage contact / sell-your-land / talk-to-an-expert form."""
    if request.method == "POST":
        form = LeadCaptureForm(request.POST)
        if form.is_valid():
            lead = form.save(commit=False)
            lead.source = request.POST.get("source", "other")
            lead.user = request.user
            lead.save()
            messages.success(request, "Thanks for reaching out! Our team will contact you within 24 hours.")
        else:
            messages.error(request, "Please fill in your name so we can get back to you.")
    return redirect(request.META.get("HTTP_REFERER", reverse("listings:home")) + "#contact")


def resource_list(request):
    category = request.GET.get("category", "").strip()
    qs = Article.objects.filter(is_published=True).select_related("author__user")
    if category:
        qs = qs.filter(category=category)

    context = {
        "articles": qs,
        "category": category,
        "categories": Article.CATEGORY_CHOICES,
    }
    return render(request, "listings/resource_list.html", context)


def resource_detail(request, slug):
    article = get_object_or_404(Article, slug=slug, is_published=True)
    related = Article.objects.filter(is_published=True, category=article.category).exclude(id=article.id)[:3]
    context = {"article": article, "related": related}
    return render(request, "listings/resource_detail.html", context)


def due_diligence_pdf(request):
    """Serves the free downloadable Due Diligence Checklist PDF."""
    pdf_path = settings.BASE_DIR / "static" / "downloads" / "maskan-ventures-due-diligence-checklist.pdf"
    if not pdf_path.exists():
        raise Http404("Checklist not found.")
    return FileResponse(
        open(pdf_path, "rb"),
        as_attachment=True,
        filename="Maskan-Ventures-Due-Diligence-Checklist.pdf",
    )


def map_view(request):
    county = request.GET.get("county", "").strip()
    qs = Property.objects.active().filter(latitude__isnull=False, longitude__isnull=False)
    if county:
        qs = qs.filter(county__iexact=county)

    markers = [
        {
            "id": p.id,
            "title": p.title,
            "lat": float(p.latitude),
            "lng": float(p.longitude),
            "price": p.price_formatted,
            "size": str(p.size_acres),
            "type": p.get_property_type_display(),
            "url": p.get_absolute_url(),
            "image": p.display_image_url,
            "is_sold": p.is_sold,
            "county": p.county,
        }
        for p in qs
    ]

    insights = qs.aggregate(
        avg_price=Avg("price"),
        avg_size=Avg("size_acres"),
        count=Count("id"),
    )
    avg_price_per_acre = None
    if insights["avg_price"] and insights["avg_size"]:
        avg_price_per_acre = insights["avg_price"] / insights["avg_size"]

    context = {
        "markers_json": json.dumps(markers),
        "county": county,
        "counties": KENYAN_COUNTIES,
        "insights": insights,
        "avg_price_per_acre": avg_price_per_acre,
    }
    return render(request, "listings/map_view.html", context)


def compare_properties(request):
    ids_param = request.GET.get("ids", "")
    ids = [i for i in ids_param.split(",") if i.strip().isdigit()][:4]
    properties = list(Property.objects.filter(id__in=ids))
    # preserve the order the user selected them in
    properties.sort(key=lambda p: ids.index(str(p.id)))

    context = {"properties": properties}
    return render(request, "listings/compare.html", context)


def finance_tool(request):
    """Standalone Finance & Investment Tool: loan/mortgage calculator plus a land
    appreciation / ROI estimator. Optionally pre-filled from ?property=<slug>."""
    properties = Property.objects.active().order_by("title")

    selected = None
    slug = request.GET.get("property", "").strip()
    if slug:
        selected = Property.objects.active().filter(slug=slug).first()

    context = {
        "properties": properties,
        "selected_property": selected,
    }
    return render(request, "listings/finance_tool.html", context)
