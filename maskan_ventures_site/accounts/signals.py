from django.db.models.signals import post_save
from django.dispatch import receiver

from listings.models import Property
from .models import SavedSearch, Notification


@receiver(post_save, sender=Property)
def notify_saved_search_matches(sender, instance, created, **kwargs):
    """When a property is created (or un-archived/un-sold), check active saved
    searches for matches and create an in-app notification for each match."""
    if instance.is_archived or instance.is_sold:
        return

    active_searches = SavedSearch.objects.filter(is_active=True).select_related("user")
    for search in active_searches:
        if search.matches(instance):
            already_notified = Notification.objects.filter(
                user=search.user, saved_search=search, property=instance
            ).exists()
            if not already_notified:
                Notification.objects.create(
                    user=search.user,
                    notification_type="new_match",
                    message=f'New listing matches "{search.name}": {instance.title}',
                    property=instance,
                    saved_search=search,
                )
