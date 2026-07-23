from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import get_random_string
from django.utils.text import slugify
from django.db.models import Count, Q

from accounts.models import BuyerProfile, Appointment, Notification
from listings.models import Property, Lead, Agent, LeadNote, Article
from .forms import (
    PropertyForm, LeadStatusForm, LeadNoteForm, ArticleForm,
    BuyerAccountForm, AgentAccountForm, AppointmentUpdateForm,
)
from .roles import is_admin_user, is_agent_user

staff_required = user_passes_test(lambda u: u.is_active and u.is_staff, login_url="dashboard:login")
admin_required = user_passes_test(is_admin_user, login_url="dashboard:login")


@login_required
@staff_required
def overview(request):
    if is_agent_user(request.user):
        agent = request.user.agent_profile
        listings_qs = Property.objects.filter(listing_agent=agent)
        leads_qs = Lead.objects.filter(assigned_agent=agent)
        context = {
            "total_active": listings_qs.filter(is_archived=False).count(),
            "total_archived": listings_qs.filter(is_archived=True).count(),
            "featured_count": listings_qs.filter(is_featured=True, is_archived=False).count(),
            "new_leads": leads_qs.filter(status="new").count(),
            "total_leads": leads_qs.count(),
            "pending_appointments": Appointment.objects.filter(agent=agent, status="pending").count(),
            "recent_leads": leads_qs.select_related("property", "assigned_agent__user")[:5],
            "recent_listings": listings_qs.filter(is_archived=False).order_by("-created_at")[:5],
        }
    else:
        context = {
            "total_active": Property.objects.active().count(),
            "total_archived": Property.objects.archived().count(),
            "featured_count": Property.objects.filter(is_featured=True, is_archived=False).count(),
            "new_leads": Lead.objects.filter(status="new").count(),
            "total_leads": Lead.objects.count(),
            "pending_appointments": Appointment.objects.filter(status="pending").count(),
            "recent_leads": Lead.objects.select_related("property", "assigned_agent__user")[:5],
            "recent_listings": Property.objects.active().order_by("-created_at")[:5],
            "total_buyers": User.objects.filter(is_staff=False).count(),
            "total_agents": Agent.objects.filter(is_active=True).count(),
        }
    return render(request, "dashboard/overview.html", context)


@login_required
@admin_required
def listing_list(request):
    status = request.GET.get("status", "active")
    q = request.GET.get("q", "").strip()

    qs = Property.objects.archived() if status == "archived" else Property.objects.active()
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(county__icontains=q) | Q(location__icontains=q))

    context = {"listings": qs, "status": status, "q": q}
    return render(request, "dashboard/listing_list.html", context)


@login_required
@admin_required
def listing_form(request, pk=None):
    instance = get_object_or_404(Property, pk=pk) if pk else None

    if request.method == "POST":
        form = PropertyForm(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            obj = form.save(commit=False)
            if not obj.slug:
                obj.slug = slugify(obj.title)
            obj.save()
            messages.success(request, f'"{obj.title}" was saved successfully.')
            return redirect("dashboard:listing_list")
    else:
        form = PropertyForm(instance=instance)

    context = {"form": form, "instance": instance}
    return render(request, "dashboard/listing_form.html", context)


@login_required
@admin_required
def listing_archive(request, pk):
    prop = get_object_or_404(Property, pk=pk)
    prop.is_archived = True
    prop.is_featured = False
    prop.is_top_pick = False
    prop.save()
    messages.success(request, f'"{prop.title}" was archived and hidden from the public site.')
    return redirect("dashboard:listing_list")


@login_required
@admin_required
def listing_restore(request, pk):
    prop = get_object_or_404(Property, pk=pk)
    prop.is_archived = False
    prop.save()
    messages.success(request, f'"{prop.title}" was restored.')
    return redirect("dashboard:listing_list")


@login_required
@admin_required
def listing_delete(request, pk):
    prop = get_object_or_404(Property, pk=pk)
    if request.method == "POST":
        title = prop.title
        prop.delete()
        messages.success(request, f'"{title}" was permanently deleted.')
        return redirect("dashboard:listing_list")
    return render(request, "dashboard/listing_confirm_delete.html", {"instance": prop})


@login_required
@admin_required
def top_picks(request):
    listings = Property.objects.active().order_by("display_order", "-created_at")
    context = {"listings": listings}
    return render(request, "dashboard/top_picks.html", context)


@login_required
@admin_required
def toggle_featured(request, pk):
    prop = get_object_or_404(Property, pk=pk)
    prop.is_featured = not prop.is_featured
    prop.save()
    return redirect("dashboard:top_picks")


@login_required
@admin_required
def set_top_pick(request, pk):
    prop = get_object_or_404(Property, pk=pk)
    # Only one top pick at a time on the homepage
    Property.objects.filter(is_top_pick=True).update(is_top_pick=False)
    prop.is_top_pick = True
    prop.save()
    messages.success(request, f'"{prop.title}" is now the homepage Top Pick.')
    return redirect("dashboard:top_picks")


@login_required
@staff_required
def lead_list(request):
    status = request.GET.get("status", "")
    agent_id = request.GET.get("agent", "")

    qs = Lead.objects.select_related("property", "assigned_agent__user")
    if is_agent_user(request.user):
        qs = qs.filter(assigned_agent=request.user.agent_profile)
    elif agent_id:
        qs = qs.filter(assigned_agent_id=agent_id)
    if status:
        qs = qs.filter(status=status)

    context = {
        "leads": qs,
        "status": status,
        "agent_id": agent_id,
        "status_choices": Lead.STATUS_CHOICES,
        "agents": Agent.objects.filter(is_active=True),
    }
    return render(request, "dashboard/lead_list.html", context)


@login_required
@staff_required
def lead_detail(request, pk):
    qs = Lead.objects.select_related("property", "assigned_agent__user")
    if is_agent_user(request.user):
        qs = qs.filter(assigned_agent=request.user.agent_profile)
    lead = get_object_or_404(qs, pk=pk)

    if request.method == "POST":
        if "update_status" in request.POST:
            status_form = LeadStatusForm(request.POST, instance=lead)
            if is_agent_user(request.user):
                status_form.fields.pop("assigned_agent")
            if status_form.is_valid():
                status_form.save()
                messages.success(request, "Lead updated.")
                return redirect("dashboard:lead_detail", pk=lead.pk)
        elif "add_note" in request.POST:
            note_form = LeadNoteForm(request.POST)
            if note_form.is_valid():
                LeadNote.objects.create(lead=lead, author=request.user, note=note_form.cleaned_data["note"])
                messages.success(request, "Note added.")
                return redirect("dashboard:lead_detail", pk=lead.pk)

    status_form = LeadStatusForm(instance=lead)
    if is_agent_user(request.user):
        status_form.fields.pop("assigned_agent")
    note_form = LeadNoteForm()
    context = {
        "lead": lead,
        "status_form": status_form,
        "note_form": note_form,
        "notes": lead.notes.select_related("author"),
    }
    return render(request, "dashboard/lead_detail.html", context)


@login_required
@staff_required
def appointment_list(request):
    status = request.GET.get("status", "")
    agent_id = request.GET.get("agent", "")

    qs = Appointment.objects.select_related("property", "agent__user", "user")
    if is_agent_user(request.user):
        qs = qs.filter(agent=request.user.agent_profile)
    elif agent_id:
        qs = qs.filter(agent_id=agent_id)
    if status:
        qs = qs.filter(status=status)

    context = {
        "appointments": qs,
        "status": status,
        "agent_id": agent_id,
        "status_choices": Appointment.STATUS_CHOICES,
        "agents": Agent.objects.filter(is_active=True),
    }
    return render(request, "dashboard/appointment_list.html", context)


@login_required
@staff_required
def appointment_detail(request, pk):
    qs = Appointment.objects.select_related("property", "agent__user", "user")
    if is_agent_user(request.user):
        qs = qs.filter(agent=request.user.agent_profile)
    appt = get_object_or_404(qs, pk=pk)

    if request.method == "POST":
        form = AppointmentUpdateForm(request.POST, instance=appt)
        if is_agent_user(request.user):
            form.fields.pop("agent")
        old_status = appt.status
        old_agent_id = appt.agent_id
        if form.is_valid():
            form.save()
            buyer_profile = getattr(appt.user, "buyer_profile", None)
            notify_buyer = buyer_profile is None or buyer_profile.notify_appointment_updates
            if notify_buyer and appt.status != old_status:
                Notification.objects.create(
                    user=appt.user,
                    notification_type="appointment",
                    message=f"Your {appt.get_appointment_type_display()} for {appt.property.title} "
                            f"is now {appt.get_status_display()}.",
                    property=appt.property,
                )
            if notify_buyer and appt.agent_id != old_agent_id and appt.agent_id:
                Notification.objects.create(
                    user=appt.user,
                    notification_type="appointment",
                    message=f"{appt.agent} has been assigned to your {appt.get_appointment_type_display()} "
                            f"for {appt.property.title}.",
                    property=appt.property,
                )
            messages.success(request, "Appointment updated.")
            return redirect("dashboard:appointment_detail", pk=appt.pk)

    status_form = AppointmentUpdateForm(instance=appt)
    if is_agent_user(request.user):
        status_form.fields.pop("agent")
    context = {"appointment": appt, "status_form": status_form}
    return render(request, "dashboard/appointment_detail.html", context)


@login_required
@admin_required
def agent_list(request):
    q = request.GET.get("q", "").strip()
    agents = Agent.objects.select_related("user").annotate(
        lead_count=Count("leads", distinct=True),
        listing_count=Count("listings", distinct=True),
    )
    if q:
        agents = agents.filter(
            Q(user__first_name__icontains=q) | Q(user__last_name__icontains=q)
            | Q(user__username__icontains=q) | Q(user__email__icontains=q)
        )
    context = {"agents": agents, "q": q}
    return render(request, "dashboard/agent_list.html", context)


@login_required
@admin_required
def agent_form(request, pk=None):
    instance = get_object_or_404(Agent.objects.select_related("user"), pk=pk) if pk else None
    instance_user = instance.user if instance else None

    if request.method == "POST":
        form = AgentAccountForm(request.POST, instance_user=instance_user, agent_instance=instance)
        if form.is_valid():
            data = form.cleaned_data
            temp_password = None
            if instance_user is not None:
                user = instance_user
            else:
                user = User(username=data["username"])
                temp_password = get_random_string(10)
                user.set_password(temp_password)
            user.username = data["username"]
            user.first_name = data["first_name"]
            user.last_name = data["last_name"]
            user.email = data["email"]
            user.is_staff = True
            user.is_active = data["is_active"]
            user.save()

            Agent.objects.update_or_create(
                user=user,
                defaults={
                    "phone": data["phone"],
                    "bio": data["bio"],
                    "avatar_url": data["avatar_url"],
                    "is_active": data["is_active"],
                },
            )

            if temp_password:
                messages.success(
                    request,
                    f'Agent account created for "{user.username}". Temporary password: {temp_password} '
                    "— share this with them securely; they should change it after logging in.",
                )
            else:
                messages.success(request, f'"{user.get_full_name() or user.username}" was updated.')
            return redirect("dashboard:agent_list")
    else:
        form = AgentAccountForm(instance_user=instance_user, agent_instance=instance)

    context = {"form": form, "instance": instance}
    return render(request, "dashboard/agent_form.html", context)


@login_required
@admin_required
def agent_toggle_active(request, pk):
    agent = get_object_or_404(Agent.objects.select_related("user"), pk=pk)
    agent.is_active = not agent.is_active
    agent.save()
    agent.user.is_active = agent.is_active
    agent.user.save()
    messages.success(
        request,
        f'"{agent}" is now {"active" if agent.is_active else "inactive"} '
        f'{"and can" if agent.is_active else "and can no longer"} log into the dashboard.',
    )
    return redirect("dashboard:agent_list")


@login_required
@admin_required
def agent_delete(request, pk):
    agent = get_object_or_404(Agent.objects.select_related("user"), pk=pk)
    if request.method == "POST":
        name = str(agent)
        agent.user.delete()
        messages.success(request, f'"{name}" was permanently deleted.')
        return redirect("dashboard:agent_list")
    context = {
        "instance": agent,
        "listing_count": agent.listings.count(),
        "lead_count": agent.leads.count(),
    }
    return render(request, "dashboard/agent_confirm_delete.html", context)


@login_required
@admin_required
def user_list(request):
    status = request.GET.get("status", "")
    q = request.GET.get("q", "").strip()

    qs = User.objects.filter(is_staff=False).select_related("buyer_profile").annotate(
        favorite_count=Count("favorites", distinct=True),
        inquiry_count=Count("inquiries", distinct=True),
    ).order_by("-date_joined")
    if status == "active":
        qs = qs.filter(is_active=True)
    elif status == "inactive":
        qs = qs.filter(is_active=False)
    if q:
        qs = qs.filter(
            Q(username__icontains=q) | Q(first_name__icontains=q)
            | Q(last_name__icontains=q) | Q(email__icontains=q)
        )

    context = {"users": qs, "status": status, "q": q}
    return render(request, "dashboard/user_list.html", context)


@login_required
@admin_required
def user_form(request, pk=None):
    instance_user = get_object_or_404(User, pk=pk, is_staff=False) if pk else None

    if request.method == "POST":
        form = BuyerAccountForm(request.POST, instance_user=instance_user)
        if form.is_valid():
            data = form.cleaned_data
            temp_password = None
            if instance_user is not None:
                user = instance_user
            else:
                user = User(username=data["username"])
                temp_password = get_random_string(10)
                user.set_password(temp_password)
            user.username = data["username"]
            user.first_name = data["first_name"]
            user.last_name = data["last_name"]
            user.email = data["email"]
            user.is_staff = False
            user.is_active = data["is_active"]
            user.save()

            BuyerProfile.objects.update_or_create(user=user, defaults={"phone": data["phone"]})

            if temp_password:
                messages.success(
                    request,
                    f'Buyer account created for "{user.username}". Temporary password: {temp_password} '
                    "— share this with them securely; they should change it after logging in.",
                )
            else:
                messages.success(request, f'"{user.get_full_name() or user.username}" was updated.')
            return redirect("dashboard:user_list")
    else:
        form = BuyerAccountForm(instance_user=instance_user)

    context = {"form": form, "instance": instance_user}
    return render(request, "dashboard/user_form.html", context)


@login_required
@admin_required
def user_toggle_active(request, pk):
    user = get_object_or_404(User, pk=pk, is_staff=False)
    user.is_active = not user.is_active
    user.save()
    messages.success(request, f'"{user.username}" is now {"active" if user.is_active else "inactive"}.')
    return redirect("dashboard:user_list")


@login_required
@admin_required
def user_delete(request, pk):
    buyer = get_object_or_404(User, pk=pk, is_staff=False)
    if request.method == "POST":
        name = buyer.get_full_name() or buyer.username
        buyer.delete()
        messages.success(request, f'"{name}" was permanently deleted.')
        return redirect("dashboard:user_list")
    context = {
        "instance": buyer,
        "favorite_count": buyer.favorites.count(),
        "appointment_count": buyer.appointments.count(),
    }
    return render(request, "dashboard/user_confirm_delete.html", context)


@login_required
@admin_required
def article_list(request):
    status = request.GET.get("status", "")
    qs = Article.objects.select_related("author__user")
    if status == "published":
        qs = qs.filter(is_published=True)
    elif status == "draft":
        qs = qs.filter(is_published=False)
    context = {"articles": qs, "status": status}
    return render(request, "dashboard/article_list.html", context)


@login_required
@admin_required
def article_form(request, pk=None):
    instance = get_object_or_404(Article, pk=pk) if pk else None

    if request.method == "POST":
        form = ArticleForm(request.POST, instance=instance)
        if form.is_valid():
            obj = form.save(commit=False)
            if not obj.slug:
                obj.slug = slugify(obj.title)
            if obj.is_published and not obj.published_at:
                obj.published_at = timezone.now()
            obj.save()
            messages.success(request, f'"{obj.title}" was saved successfully.')
            return redirect("dashboard:article_list")
    else:
        form = ArticleForm(instance=instance)

    context = {"form": form, "instance": instance}
    return render(request, "dashboard/article_form.html", context)


@login_required
@admin_required
def article_delete(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if request.method == "POST":
        title = article.title
        article.delete()
        messages.success(request, f'"{title}" was permanently deleted.')
        return redirect("dashboard:article_list")
    return render(request, "dashboard/article_confirm_delete.html", {"instance": article})


@login_required
@admin_required
def article_toggle_publish(request, pk):
    article = get_object_or_404(Article, pk=pk)
    article.is_published = not article.is_published
    if article.is_published and not article.published_at:
        article.published_at = timezone.now()
    article.save()
    return redirect("dashboard:article_list")


@login_required
@admin_required
def listing_toggle_sold(request, pk):
    prop = get_object_or_404(Property, pk=pk)
    prop.is_sold = not prop.is_sold
    prop.sold_at = timezone.now() if prop.is_sold else None
    if prop.is_sold:
        prop.is_featured = False
        prop.is_top_pick = False
    prop.save()
    messages.success(request, f'"{prop.title}" marked as {"sold" if prop.is_sold else "available"}.')
    return redirect("dashboard:listing_list")
