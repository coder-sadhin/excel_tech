from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.contrib.auth import get_user_model
import uuid

User = get_user_model()


class MySocialAccountAdapter(DefaultSocialAccountAdapter):

    def pre_social_login(self, request, sociallogin):
        """
        Automatically connect social account to existing user by email.
        """
        if sociallogin.is_existing:
            return

        email = sociallogin.account.extra_data.get('email')
        if not email:
            return

        try:
            user = User.objects.get(email=email)
            sociallogin.connect(request, user)
        except User.DoesNotExist:
            pass


    def save_user(self, request, sociallogin, form=None):
        """
        🔥 CRITICAL FIX: Ensure username is ALWAYS set
        """
        user = sociallogin.user

        # Generate unique username ONLY if your model has the field
        if hasattr(user, 'username') and (not user.username or User.objects.filter(username=user.username).exists()):
            user.username = f"user_{uuid.uuid4().hex[:12]}"

        return super().save_user(request, sociallogin, form=form)