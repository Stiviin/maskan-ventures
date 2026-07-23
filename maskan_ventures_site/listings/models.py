from django.conf import settings
from django.db import models
from django.urls import reverse


class Agent(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="agent_profile")
    phone = models.CharField(max_length=30, blank=True)
    bio = models.TextField(blank=True)
    avatar_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["user__first_name", "user__last_name"]

    def __str__(self):
        full_name = self.user.get_full_name()
        return full_name or self.user.username


class PropertyQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_archived=False)

    def archived(self):
        return self.filter(is_archived=True)


class Property(models.Model):
    PROPERTY_TYPE_CHOICES = [
        ("residential", "Residential"),
        ("ranch", "Ranch"),
        ("farm", "Farm"),
        ("commercial", "Commercial"),
        ("recreational", "Recreational"),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    property_type = models.CharField(max_length=20, choices=PROPERTY_TYPE_CHOICES, default="residential")
    county = models.CharField(max_length=100)
    location = models.CharField(max_length=200, help_text="Town / area, e.g. 'Kiambu Road, near Ruiru'")
    description = models.TextField()
    price = models.DecimalField(max_digits=12, decimal_places=2)
    size_acres = models.DecimalField(max_digits=8, decimal_places=2, help_text="Size in acres")
    photo = models.ImageField(
        upload_to="listings/", blank=True, null=True,
        help_text="Upload a photo directly. Takes priority over the Image URL below if both are set.",
    )
    image_url = models.URLField(
        blank=True,
        help_text="Alternative: link to an externally hosted image, used if no photo is uploaded above.",
    )
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    is_verified = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False, help_text="Shown in the homepage Featured Listings carousel")
    is_top_pick = models.BooleanField(default=False, help_text="Shown as the homepage Editor's Top Pick (only one should be active at a time)")
    is_archived = models.BooleanField(default=False, help_text="Archived listings are hidden from the public site but kept for records")
    is_sold = models.BooleanField(default=False, help_text="Marks the property as sold. It stays visible on the public site with a SOLD badge.")
    sold_at = models.DateTimeField(null=True, blank=True)
    display_order = models.PositiveIntegerField(default=0, help_text="Lower numbers appear first in Featured Listings")
    listing_agent = models.ForeignKey(Agent, on_delete=models.SET_NULL, null=True, blank=True, related_name="listings")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = PropertyQuerySet.as_manager()

    class Meta:
        verbose_name_plural = "Properties"
        ordering = ["display_order", "-created_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("listings:property_detail", kwargs={"slug": self.slug})

    @property
    def price_formatted(self):
        return f"KES {self.price:,.0f}"

    @property
    def map_embed_url(self):
        if self.latitude and self.longitude:
            return f"https://maps.google.com/maps?q={self.latitude},{self.longitude}&z=14&output=embed"
        return None

    @property
    def display_image_url(self):
        if self.photo:
            return self.photo.url
        return self.image_url

    @property
    def has_coordinates(self):
        return self.latitude is not None and self.longitude is not None

    @property
    def price_per_acre(self):
        if self.size_acres and self.size_acres > 0:
            return self.price / self.size_acres
        return None


class Testimonial(models.Model):
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=150, blank=True, help_text="e.g. 'Land Buyer, Kiambu County'")
    quote = models.TextField()
    avatar_url = models.URLField(blank=True)
    rating = models.PositiveSmallIntegerField(default=5)

    def __str__(self):
        return self.name


class PartnerLogo(models.Model):
    name = models.CharField(max_length=150)
    logo_url = models.URLField()
    website = models.URLField(blank=True)

    def __str__(self):
        return self.name


class Lead(models.Model):
    STATUS_CHOICES = [
        ("new", "New"),
        ("contacted", "Contacted"),
        ("qualified", "Qualified"),
        ("negotiating", "Negotiating"),
        ("won", "Won"),
        ("lost", "Lost"),
    ]
    SOURCE_CHOICES = [
        ("property_detail", "Property Detail Page"),
        ("homepage_cta", "Homepage CTA"),
        ("sell_form", "Sell Your Land Form"),
        ("other", "Other"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="inquiries")
    name = models.CharField(max_length=150)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    message = models.TextField(blank=True)
    property = models.ForeignKey(Property, on_delete=models.SET_NULL, null=True, blank=True, related_name="leads")
    source = models.CharField(max_length=30, choices=SOURCE_CHOICES, default="other")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    assigned_agent = models.ForeignKey(Agent, on_delete=models.SET_NULL, null=True, blank=True, related_name="leads")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.get_status_display()})"


class LeadNote(models.Model):
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="notes")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    note = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Note on {self.lead.name} at {self.created_at:%Y-%m-%d %H:%M}"


class Article(models.Model):
    CATEGORY_CHOICES = [
        ("buying_guide", "Buying Guides"),
        ("zoning", "Zoning & Land Use"),
        ("due_diligence", "Due Diligence"),
        ("financing", "Financing & Investment"),
        ("legal", "Legal & Title"),
        ("general", "General"),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default="general")
    excerpt = models.CharField(max_length=300, help_text="Short summary shown in listing cards and search results.")
    content = models.TextField(help_text="Main article body. Paragraphs separated by a blank line.")
    featured_image_url = models.URLField(blank=True)
    author = models.ForeignKey(Agent, on_delete=models.SET_NULL, null=True, blank=True, related_name="articles")
    meta_description = models.CharField(max_length=160, blank=True, help_text="SEO meta description (optional, falls back to excerpt).")
    is_published = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-published_at", "-created_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("listings:article_detail", kwargs={"slug": self.slug})

    @property
    def seo_description(self):
        return self.meta_description or self.excerpt
