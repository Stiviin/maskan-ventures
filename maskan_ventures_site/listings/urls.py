from django.urls import path
from . import views

app_name = "listings"

urlpatterns = [
    path("", views.home, name="home"),
    path("search/", views.property_search, name="search_results"),
    path("property/<slug:slug>/", views.property_detail, name="property_detail"),
    path("contact/", views.submit_lead, name="submit_lead"),
    path("resources/", views.resource_list, name="resource_list"),
    path("resources/<slug:slug>/", views.resource_detail, name="article_detail"),
    path("resources/downloads/due-diligence-checklist.pdf", views.due_diligence_pdf, name="due_diligence_pdf"),
    path("map/", views.map_view, name="map_view"),
    path("compare/", views.compare_properties, name="compare"),
    path("finance/", views.finance_tool, name="finance_tool"),
]
