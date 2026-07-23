from django.conf import settings
from django.db import models
from listings.models import Property, Agent


class BuyerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="buyer_profile")
    phone = models.CharField(max_length=30, blank=True)
    notify_email = models.BooleanField(default=True, help_text="Receive notifications for saved search matches.")
    notify_price_changes = models.BooleanField(default=True, help_text="Receive notifications when a favourited property's price changes.")
    notify_appointment_updates = models.BooleanField(default=True, help_text="Receive notifications about appointment status changes.")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Profile: {self.user.get_full_name() or self.user.username}"


class FavoriteFolder(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="favorite_folders")
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        unique_together = ("user", "name")

    def __str__(self):
        return self.name


class Favorite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="favorites")
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name="favorited_by")
    folder = models.ForeignKey(FavoriteFolder, on_delete=models.SET_NULL, null=True, blank=True, related_name="favorites")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = ("user", "property")

    def __str__(self):
        return f"{self.user} ♥ {self.property}"


class SavedSearch(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="saved_searches")
    name = models.CharField(max_length=100, help_text="A label for this search, e.g. 'Kiambu farms under 5M'.")
    county = models.CharField(max_length=100, blank=True)
    location = models.CharField(max_length=200, blank=True)
    property_type = models.CharField(max_length=20, blank=True, choices=Property.PROPERTY_TYPE_CHOICES)
    price_min = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    price_max = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    acreage_min = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    acreage_max = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    is_active = models.BooleanField(default=True, help_text="Whether to keep checking this search for new matches.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def matches(self, property_obj):
        if self.county and property_obj.county.lower() != self.county.lower():
            return False
        if self.location and self.location.lower() not in property_obj.location.lower():
            return False
        if self.property_type and property_obj.property_type != self.property_type:
            return False
        if self.price_min is not None and property_obj.price < self.price_min:
            return False
        if self.price_max is not None and property_obj.price > self.price_max:
            return False
        if self.acreage_min is not None and property_obj.size_acres < self.acreage_min:
            return False
        if self.acreage_max is not None and property_obj.size_acres > self.acreage_max:
            return False
        return True

    def as_query_string(self):
        params = []
        if self.county:
            params.append(f"county={self.county}")
        if self.location:
            params.append(f"location={self.location}")
        if self.property_type:
            params.append(f"property_type={self.property_type}")
        if self.price_min is not None:
            params.append(f"price_min={self.price_min}")
        if self.price_max is not None:
            params.append(f"price_max={self.price_max}")
        if self.acreage_min is not None:
            params.append(f"acreage_min={self.acreage_min}")
        if self.acreage_max is not None:
            params.append(f"acreage_max={self.acreage_max}")
        return "&".join(params)


class ViewHistory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="view_history")
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name="view_events")
    viewed_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-viewed_at"]
        unique_together = ("user", "property")

    def __str__(self):
        return f"{self.user} viewed {self.property}"


class Appointment(models.Model):
    TYPE_CHOICES = [
        ("in_person", "In-Person Site Visit"),
        ("virtual", "Virtual Tour"),
    ]
    STATUS_CHOICES = [
        ("pending", "Pending Confirmation"),
        ("confirmed", "Confirmed"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="appointments")
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name="appointments")
    appointment_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="in_person")
    requested_datetime = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    notes = models.TextField(blank=True)
    agent = models.ForeignKey(Agent, on_delete=models.SET_NULL, null=True, blank=True, related_name="appointments")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-requested_datetime"]

    def __str__(self):
        return f"{self.get_appointment_type_display()} - {self.property} ({self.get_status_display()})"


class Notification(models.Model):
    TYPE_CHOICES = [
        ("new_match", "New Listing Match"),
        ("appointment", "Appointment Update"),
        ("inquiry", "Inquiry Update"),
        ("system", "System"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="system")
    message = models.CharField(max_length=255)
    property = models.ForeignKey(Property, on_delete=models.CASCADE, null=True, blank=True, related_name="notifications")
    saved_search = models.ForeignKey(SavedSearch, on_delete=models.CASCADE, null=True, blank=True, related_name="notifications")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.message

    def get_link(self):
        if self.property:
            return self.property.get_absolute_url()
        return "#"
