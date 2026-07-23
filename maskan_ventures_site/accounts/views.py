from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View

from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from listings.models import Property, Lead
from .emails import send_verification_email
from .forms import (
    SignupForm, ProfileInfoForm, BuyerProfileForm,
    FavoriteFolderForm, SavedSearchForm, AppointmentForm,
)
from .models import (
    BuyerProfile, Favorite, FavoriteFolder, SavedSearch,
    ViewHistory, Appointment, Notification,
)

LOGIN_URL = "accounts:login"


class BuyerLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        redirect_to = self.get_redirect_url()
        return redirect_to or reverse_lazy("accounts:dashboard")


class BuyerLogoutView(LogoutView):
    next_page = reverse_lazy("listings:home")


def signup(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard")

    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False
            user.save()
            from .models import BuyerProfile
            BuyerProfile.objects.get_or_create(user=user, defaults={"phone": form.cleaned_data.get("phone", "")})
            send_verification_email(request, user)
            return render(request, "accounts/check_email.html", {"email": user.email})
    else:
        form = SignupForm()
    return render(request, "accounts/signup.html", {"form": form})


def verify_email(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        auth_login(request, user)
        messages.success(request, f"Your email is verified! Welcome to Maskan Ventures, {user.first_name}.")
        return redirect("accounts:dashboard")

    return render(request, "accounts/verify_failed.html")


def resend_verification(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        user = User.objects.filter(email__iexact=email, is_active=False).first()
        if user:
            send_verification_email(request, user)
        messages.success(request, "If that email has a pending account, we've sent a new verification link.")
        return redirect("accounts:login")
    return render(request, "accounts/resend_verification.html")


@login_required(login_url=LOGIN_URL)
def account_dashboard(request):
    context = {
        "favorites_count": Favorite.objects.filter(user=request.user).count(),
        "saved_searches_count": SavedSearch.objects.filter(user=request.user).count(),
        "unread_notifications": Notification.objects.filter(user=request.user, is_read=False).count(),
        "upcoming_appointments": Appointment.objects.filter(
            user=request.user, status__in=["pending", "confirmed"]
        ).select_related("property")[:5],
        "recent_history": ViewHistory.objects.filter(user=request.user).select_related("property")[:5],
        "recent_notifications": Notification.objects.filter(user=request.user)[:5],
    }
    return render(request, "accounts/dashboard.html", context)


@login_required(login_url=LOGIN_URL)
def profile(request):
    buyer_profile, _ = BuyerProfile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        if "update_info" in request.POST:
            info_form = ProfileInfoForm(request.POST, instance=request.user)
            prefs_form = BuyerProfileForm(instance=buyer_profile)
            if info_form.is_valid():
                info_form.save()
                messages.success(request, "Your personal information was updated.")
                return redirect("accounts:profile")
        elif "update_prefs" in request.POST:
            info_form = ProfileInfoForm(instance=request.user)
            prefs_form = BuyerProfileForm(request.POST, instance=buyer_profile)
            if prefs_form.is_valid():
                prefs_form.save()
                messages.success(request, "Contact details and notification preferences updated.")
                return redirect("accounts:profile")
        else:
            info_form = ProfileInfoForm(instance=request.user)
            prefs_form = BuyerProfileForm(instance=buyer_profile)
    else:
        info_form = ProfileInfoForm(instance=request.user)
        prefs_form = BuyerProfileForm(instance=buyer_profile)

    password_form = PasswordChangeForm(user=request.user)

    context = {"info_form": info_form, "prefs_form": prefs_form, "password_form": password_form}
    return render(request, "accounts/profile.html", context)


@login_required(login_url=LOGIN_URL)
def change_password(request):
    if request.method == "POST":
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            from django.contrib.auth import update_session_auth_hash
            update_session_auth_hash(request, user)
            messages.success(request, "Your password was changed successfully.")
            return redirect("accounts:profile")
        else:
            messages.error(request, "Please correct the errors below.")
            info_form = ProfileInfoForm(instance=request.user)
            prefs_form = BuyerProfileForm(instance=BuyerProfile.objects.get(user=request.user))
            return render(request, "accounts/profile.html", {
                "info_form": info_form, "prefs_form": prefs_form, "password_form": form,
            })
    return redirect("accounts:profile")


# --- Favourites / Wishlist -------------------------------------------------

@login_required(login_url=LOGIN_URL)
def favorites(request):
    folder_id = request.GET.get("folder", "")
    favs = Favorite.objects.filter(user=request.user).select_related("property", "folder")
    if folder_id:
        favs = favs.filter(folder_id=folder_id)

    context = {
        "favorites": favs,
        "folders": FavoriteFolder.objects.filter(user=request.user),
        "folder_id": folder_id,
        "folder_form": FavoriteFolderForm(),
    }
    return render(request, "accounts/favorites.html", context)


@login_required(login_url=LOGIN_URL)
def toggle_favorite(request, property_id):
    property_obj = get_object_or_404(Property, pk=property_id)
    fav = Favorite.objects.filter(user=request.user, property=property_obj).first()
    if fav:
        fav.delete()
        messages.success(request, f'Removed "{property_obj.title}" from your favourites.')
    else:
        Favorite.objects.create(user=request.user, property=property_obj)
        messages.success(request, f'Added "{property_obj.title}" to your favourites.')
    return redirect(request.META.get("HTTP_REFERER", "accounts:favorites"))


@login_required(login_url=LOGIN_URL)
def create_folder(request):
    if request.method == "POST":
        form = FavoriteFolderForm(request.POST)
        if form.is_valid():
            folder = form.save(commit=False)
            folder.user = request.user
            folder.save()
            messages.success(request, f'Folder "{folder.name}" created.')
    return redirect("accounts:favorites")


@login_required(login_url=LOGIN_URL)
def assign_folder(request, favorite_id):
    fav = get_object_or_404(Favorite, pk=favorite_id, user=request.user)
    folder_id = request.POST.get("folder_id", "")
    fav.folder_id = folder_id or None
    fav.save()
    return redirect("accounts:favorites")


# --- Saved Searches ----------------------------------------------------

@login_required(login_url=LOGIN_URL)
def saved_searches(request):
    searches = SavedSearch.objects.filter(user=request.user)
    return render(request, "accounts/saved_searches.html", {"searches": searches})


@login_required(login_url=LOGIN_URL)
def save_search(request):
    if request.method == "POST":
        form = SavedSearchForm(request.POST)
        if form.is_valid():
            search = form.save(commit=False)
            search.user = request.user
            search.save()
            messages.success(request, f'Saved search "{search.name}" created. We\'ll notify you of new matches.')
            return redirect("accounts:saved_searches")
        else:
            messages.error(request, "Please give your search a name.")
    return redirect(request.META.get("HTTP_REFERER", "listings:search_results"))


@login_required(login_url=LOGIN_URL)
def delete_saved_search(request, pk):
    search = get_object_or_404(SavedSearch, pk=pk, user=request.user)
    search.delete()
    messages.success(request, "Saved search deleted.")
    return redirect("accounts:saved_searches")


@login_required(login_url=LOGIN_URL)
def toggle_saved_search(request, pk):
    search = get_object_or_404(SavedSearch, pk=pk, user=request.user)
    search.is_active = not search.is_active
    search.save()
    return redirect("accounts:saved_searches")


# --- Notifications -------------------------------------------------------

@login_required(login_url=LOGIN_URL)
def notifications(request):
    notes = Notification.objects.filter(user=request.user)
    notes.filter(is_read=False).update(is_read=True)
    return render(request, "accounts/notifications.html", {"notifications": notes})


# --- Viewing History -------------------------------------------------------

@login_required(login_url=LOGIN_URL)
def history(request):
    events = ViewHistory.objects.filter(user=request.user).select_related("property")
    return render(request, "accounts/history.html", {"events": events})


@login_required(login_url=LOGIN_URL)
def clear_history(request):
    ViewHistory.objects.filter(user=request.user).delete()
    messages.success(request, "Viewing history cleared.")
    return redirect("accounts:history")


# --- Inquiries -------------------------------------------------------------

@login_required(login_url=LOGIN_URL)
def inquiries(request):
    leads = Lead.objects.filter(user=request.user).select_related("property", "assigned_agent__user")
    return render(request, "accounts/inquiries.html", {"leads": leads})


# --- Appointments ------------------------------------------------------

@login_required(login_url=LOGIN_URL)
def appointments(request):
    appts = Appointment.objects.filter(user=request.user).select_related("property", "agent__user")
    return render(request, "accounts/appointments.html", {"appointments": appts})


@login_required(login_url=LOGIN_URL)
def book_appointment(request, slug):
    property_obj = get_object_or_404(Property, slug=slug)
    if request.method == "POST":
        form = AppointmentForm(request.POST)
        if form.is_valid():
            Appointment.objects.create(
                user=request.user,
                property=property_obj,
                appointment_type=form.cleaned_data["appointment_type"],
                requested_datetime=form.cleaned_data["requested_datetime"],
                notes=form.cleaned_data["notes"],
                agent=property_obj.listing_agent,
            )
            messages.success(request, "Your visit request was sent! We'll confirm shortly.")
            return redirect("listings:property_detail", slug=slug)
        else:
            messages.error(request, "Please pick a valid date and time for your visit.")
    return redirect("listings:property_detail", slug=slug)


@login_required(login_url=LOGIN_URL)
def cancel_appointment(request, pk):
    appt = get_object_or_404(Appointment, pk=pk, user=request.user)
    appt.status = "cancelled"
    appt.save()
    messages.success(request, "Appointment cancelled.")
    return redirect("accounts:appointments")
