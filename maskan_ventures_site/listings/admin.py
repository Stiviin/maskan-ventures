from django.contrib import admin
from .models import Property, Testimonial, PartnerLogo, Agent, Lead, LeadNote, Article


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ("title", "county", "property_type", "price", "size_acres", "is_featured", "is_top_pick", "is_archived")
    list_filter = ("county", "property_type", "is_featured", "is_top_pick", "is_verified", "is_archived")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "county", "location")


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "rating")


@admin.register(PartnerLogo)
class PartnerLogoAdmin(admin.ModelAdmin):
    list_display = ("name", "website")


@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ("__str__", "phone", "is_active")


class LeadNoteInline(admin.TabularInline):
    model = LeadNote
    extra = 0


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ("name", "status", "property", "assigned_agent", "source", "created_at")
    list_filter = ("status", "source", "assigned_agent")
    search_fields = ("name", "email", "phone")
    inlines = [LeadNoteInline]


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "is_published", "published_at", "author")
    list_filter = ("category", "is_published")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "excerpt", "content")
