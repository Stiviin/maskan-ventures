from django import forms
from django.contrib.auth.models import User
from accounts.models import Appointment
from listings.models import Property, Lead, Article, Agent


class LatLngMapWidget(forms.MultiWidget):
    """Renders a Leaflet click-to-place-pin map alongside lat/lng number inputs."""

    def __init__(self, attrs=None):
        widgets = [
            forms.NumberInput(attrs={"step": "any", "class": "map-lat-input", "placeholder": "Latitude"}),
            forms.NumberInput(attrs={"step": "any", "class": "map-lng-input", "placeholder": "Longitude"}),
        ]
        super().__init__(widgets, attrs)

    def decompress(self, value):
        if value:
            return [value.latitude, value.longitude]
        return [None, None]


class PropertyForm(forms.ModelForm):
    slug = forms.SlugField(
        required=False,
        help_text="Leave blank to auto-generate from the title.",
        widget=forms.TextInput(attrs={"id": "id_slug"}),
    )
    latitude = forms.DecimalField(
        required=False, max_digits=9, decimal_places=6,
        widget=forms.NumberInput(attrs={"step": "any", "id": "id_latitude", "placeholder": "Click map to set"}),
    )
    longitude = forms.DecimalField(
        required=False, max_digits=9, decimal_places=6,
        widget=forms.NumberInput(attrs={"step": "any", "id": "id_longitude", "placeholder": "Click map to set"}),
    )
    photo = forms.ImageField(required=False, help_text="Upload a JPG or PNG. Takes priority over the Image URL if both are set.")
    image_url = forms.URLField(required=False, help_text="Alternative: paste a link to an externally hosted image.")

    class Meta:
        model = Property
        fields = [
            "title", "slug", "property_type", "county", "location", "description",
            "price", "size_acres", "photo", "image_url", "latitude", "longitude",
            "is_verified", "is_featured", "is_top_pick", "listing_agent",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "title": forms.TextInput(attrs={"id": "id_title"}),
            "slug": forms.TextInput(attrs={"id": "id_slug"}),
        }

    def clean(self):
        cleaned_data = super().clean()
        photo = cleaned_data.get("photo")
        image_url = cleaned_data.get("image_url")
        existing_photo = self.instance.photo if self.instance and self.instance.pk else None
        if not photo and not image_url and not existing_photo:
            raise forms.ValidationError("Please either upload a photo or provide an image URL.")
        return cleaned_data


class LeadStatusForm(forms.ModelForm):
    class Meta:
        model = Lead
        fields = ["status", "assigned_agent"]


class LeadNoteForm(forms.Form):
    note = forms.CharField(widget=forms.Textarea(attrs={"rows": 3, "placeholder": "Add a note about this lead..."}))


class AppointmentUpdateForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ["status", "agent"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["agent"].queryset = Agent.objects.filter(is_active=True)


class ArticleForm(forms.ModelForm):
    slug = forms.SlugField(
        required=False,
        help_text="Leave blank to auto-generate from the title.",
    )

    class Meta:
        model = Article
        fields = [
            "title", "slug", "category", "excerpt", "content",
            "featured_image_url", "author", "meta_description", "is_published",
        ]
        widgets = {
            "excerpt": forms.Textarea(attrs={"rows": 2}),
            "content": forms.Textarea(attrs={"rows": 16}),
            "meta_description": forms.TextInput(),
        }


class AccountFormBase(forms.Form):
    """Shared User-account fields for the Buyers and Agents dashboard forms."""
    username = forms.CharField(max_length=150)
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150, required=False)
    email = forms.EmailField(required=False)
    phone = forms.CharField(max_length=30, required=False)
    is_active = forms.BooleanField(required=False, initial=True)

    def __init__(self, *args, instance_user=None, **kwargs):
        self.instance_user = instance_user
        super().__init__(*args, **kwargs)
        if instance_user is not None:
            self.fields["username"].initial = instance_user.username
            self.fields["first_name"].initial = instance_user.first_name
            self.fields["last_name"].initial = instance_user.last_name
            self.fields["email"].initial = instance_user.email
            self.fields["is_active"].initial = instance_user.is_active

    def clean_username(self):
        username = self.cleaned_data["username"]
        qs = User.objects.filter(username__iexact=username)
        if self.instance_user is not None:
            qs = qs.exclude(pk=self.instance_user.pk)
        if qs.exists():
            raise forms.ValidationError("That username is already taken.")
        return username

    def clean_email(self):
        email = self.cleaned_data.get("email", "")
        if email:
            qs = User.objects.filter(email__iexact=email)
            if self.instance_user is not None:
                qs = qs.exclude(pk=self.instance_user.pk)
            if qs.exists():
                raise forms.ValidationError("An account with this email already exists.")
        return email


class BuyerAccountForm(AccountFormBase):
    """Add/edit a buyer account (User + accounts.BuyerProfile) from the dashboard."""

    def __init__(self, *args, instance_user=None, **kwargs):
        super().__init__(*args, instance_user=instance_user, **kwargs)
        if instance_user is not None:
            profile = getattr(instance_user, "buyer_profile", None)
            if profile:
                self.fields["phone"].initial = profile.phone


class AgentAccountForm(AccountFormBase):
    """Add/edit an agent account (User + listings.Agent) from the dashboard."""
    bio = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), required=False)
    avatar_url = forms.URLField(required=False, help_text="Optional: link to a profile photo.")

    def __init__(self, *args, instance_user=None, agent_instance=None, **kwargs):
        super().__init__(*args, instance_user=instance_user, **kwargs)
        if agent_instance is not None:
            self.fields["phone"].initial = agent_instance.phone
            self.fields["bio"].initial = agent_instance.bio
            self.fields["avatar_url"].initial = agent_instance.avatar_url
            self.fields["is_active"].initial = agent_instance.is_active
