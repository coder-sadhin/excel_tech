from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from allauth.exceptions import ImmediateHttpResponse
from django.contrib.auth import get_user_model
from allauth.socialaccount.models import SocialLogin

User = get_user_model()

class MySocialAccountAdapter(DefaultSocialAccountAdapter):
    def pre_social_login(self, request, sociallogin):
        """
        Automatically connect social account to existing user by email.
        """
        if sociallogin.is_existing:  # Already connected
            return

        email = sociallogin.email_addresses[0].email if sociallogin.email_addresses else None
        if not email:
            return

        try:
            user = User.objects.get(email=email)
            # Connect the social account to the existing user
            sociallogin.connect(request, user)
        except User.DoesNotExist:
            pass  # Normal signup flow