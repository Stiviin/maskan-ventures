from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import BuyerProfile, FavoriteFolder, SavedSearch


class SignupForm(UserCreationForm):
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=30, required=True, help_text="e.g. +254 7XX XXX XXX")

    class Meta:
        model = User
        fields = ["first_name", "last_name", "username", "email", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        if commit:
            user.save()
            BuyerProfile.objects.create(user=user, phone=self.cleaned_data.get("phone", ""))
        return user


class ProfileInfoForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]


class BuyerProfileForm(forms.ModelForm):
    class Meta:
        model = BuyerProfile
        fields = ["phone", "notify_email", "notify_price_changes", "notify_appointment_updates"]


class FavoriteFolderForm(forms.ModelForm):
    class Meta:
        model = FavoriteFolder
        fields = ["name"]
        widgets = {"name": forms.TextInput(attrs={"placeholder": "e.g. Kiambu Shortlist"})}


class SavedSearchForm(forms.ModelForm):
    class Meta:
        model = SavedSearch
        fields = [
            "name", "county", "location", "property_type",
            "price_min", "price_max", "acreage_min", "acreage_max",
        ]
        widgets = {"name": forms.TextInput(attrs={"placeholder": "Name this search, e.g. 'Kiambu farms under 5M'"})}


class AppointmentForm(forms.Form):
    appointment_type = forms.ChoiceField(choices=[("in_person", "In-Person Site Visit"), ("virtual", "Virtual Tour")])
    requested_datetime = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}),
        input_formats=["%Y-%m-%dT%H:%M"],
    )
    notes = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), required=False)
