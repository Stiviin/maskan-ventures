from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("signup/", views.signup, name="signup"),
    path("verify/<str:uidb64>/<str:token>/", views.verify_email, name="verify_email"),
    path("verify/resend/", views.resend_verification, name="resend_verification"),
    path("login/", views.BuyerLoginView.as_view(), name="login"),
    path("logout/", views.BuyerLogoutView.as_view(), name="logout"),
    path("", views.account_dashboard, name="dashboard"),

    path("profile/", views.profile, name="profile"),
    path("profile/change-password/", views.change_password, name="change_password"),

    path("favourites/", views.favorites, name="favorites"),
    path("favourites/toggle/<int:property_id>/", views.toggle_favorite, name="toggle_favorite"),
    path("favourites/folders/create/", views.create_folder, name="create_folder"),
    path("favourites/<int:favorite_id>/assign-folder/", views.assign_folder, name="assign_folder"),

    path("saved-searches/", views.saved_searches, name="saved_searches"),
    path("saved-searches/save/", views.save_search, name="save_search"),
    path("saved-searches/<int:pk>/delete/", views.delete_saved_search, name="delete_saved_search"),
    path("saved-searches/<int:pk>/toggle/", views.toggle_saved_search, name="toggle_saved_search"),

    path("notifications/", views.notifications, name="notifications"),

    path("history/", views.history, name="history"),
    path("history/clear/", views.clear_history, name="clear_history"),

    path("inquiries/", views.inquiries, name="inquiries"),

    path("appointments/", views.appointments, name="appointments"),
    path("appointments/book/<slug:slug>/", views.book_appointment, name="book_appointment"),
    path("appointments/<int:pk>/cancel/", views.cancel_appointment, name="cancel_appointment"),
]
