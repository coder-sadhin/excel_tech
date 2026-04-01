from django.contrib.auth.signals import user_logged_out
from django.dispatch import receiver

@receiver(user_logged_out)
def clear_session_on_logout(sender, request, user, **kwargs):
    # This manually clears the session dictionary
    request.session.flush()