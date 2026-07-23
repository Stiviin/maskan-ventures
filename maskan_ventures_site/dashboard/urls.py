from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

app_name = "dashboard"

urlpatterns = [
    path("login/", auth_views.LoginView.as_view(template_name="dashboard/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(next_page="dashboard:login"), name="logout"),

    path("", views.overview, name="overview"),

    # Listings
    path("listings/", views.listing_list, name="listing_list"),
    path("listings/add/", views.listing_form, name="listing_add"),
    path("listings/<int:pk>/edit/", views.listing_form, name="listing_edit"),
    path("listings/<int:pk>/archive/", views.listing_archive, name="listing_archive"),
    path("listings/<int:pk>/restore/", views.listing_restore, name="listing_restore"),
    path("listings/<int:pk>/delete/", views.listing_delete, name="listing_delete"),
    path("listings/<int:pk>/toggle-sold/", views.listing_toggle_sold, name="listing_toggle_sold"),

    # Top picks
    path("top-picks/", views.top_picks, name="top_picks"),
    path("top-picks/<int:pk>/toggle-featured/", views.toggle_featured, name="toggle_featured"),
    path("top-picks/<int:pk>/set-top-pick/", views.set_top_pick, name="set_top_pick"),

    # Leads (CRM)
    path("leads/", views.lead_list, name="lead_list"),
    path("leads/<int:pk>/", views.lead_detail, name="lead_detail"),

    # Appointments
    path("appointments/", views.appointment_list, name="appointment_list"),
    path("appointments/<int:pk>/", views.appointment_detail, name="appointment_detail"),

    # Agents (property staff)
    path("agents/", views.agent_list, name="agent_list"),
    path("agents/add/", views.agent_form, name="agent_add"),
    path("agents/<int:pk>/edit/", views.agent_form, name="agent_edit"),
    path("agents/<int:pk>/toggle-active/", views.agent_toggle_active, name="agent_toggle_active"),
    path("agents/<int:pk>/delete/", views.agent_delete, name="agent_delete"),

    # Users (buyer accounts)
    path("users/", views.user_list, name="user_list"),
    path("users/add/", views.user_form, name="user_add"),
    path("users/<int:pk>/edit/", views.user_form, name="user_edit"),
    path("users/<int:pk>/toggle-active/", views.user_toggle_active, name="user_toggle_active"),
    path("users/<int:pk>/delete/", views.user_delete, name="user_delete"),

    # Resource Center / Blog
    path("articles/", views.article_list, name="article_list"),
    path("articles/add/", views.article_form, name="article_add"),
    path("articles/<int:pk>/edit/", views.article_form, name="article_edit"),
    path("articles/<int:pk>/delete/", views.article_delete, name="article_delete"),
    path("articles/<int:pk>/toggle-publish/", views.article_toggle_publish, name="article_toggle_publish"),
]
