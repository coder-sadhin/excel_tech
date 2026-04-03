import logging  # Import logging module

from django.views.generic.edit import CreateView, UpdateView
from django.urls import reverse_lazy
from django.contrib import messages
from .forms import CustomUserCreationForm, ProfileUpdateForm
from django.contrib.auth.views import LoginView, LogoutView
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import get_user_model
from allauth.account.views import LoginView as AllauthLoginView

User = get_user_model()

# Initialize logger
logger = logging.getLogger(__name__)

def get_client_ip(request):
    """Retrieve the client's IP address from the request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('login')  # Redirect to login page after successful registration

    def form_valid(self, form):
        # Save the form and get the user instance
        response = super().form_valid(form)  # This saves the user object and logs them in (if applicable)

        # Get the user's email (or username if available)
        user_email = getattr(self.object, 'email', None)
        username = getattr(self.object, 'first_name', None)
        user_identifier = username or user_email or "User"

        # Log successful registration with IP address
        client_ip = get_client_ip(self.request)
        logger.info("User registered successfully: %s, IP: %s", user_identifier, client_ip)

        # Send a confirmation email to the user
        user_email = self.object.email
        subject = 'Welcome to Our Platform!'
        message = (
            f'Hello {user_identifier},\n\n'
            'Thank you for registering on our platform. '
            'Your account has been created successfully. '
            'You can now log in and start using our services.\n\n'
            'Best regards,\n'
            'The Team'
        )
        from_email = settings.DEFAULT_FROM_EMAIL
        recipient_list = [user_email]

        try:
            send_mail(subject, message, from_email, recipient_list)
            messages.success(self.request, 'Account created successfully! A confirmation email has been sent to your inbox.')
            logger.info("Confirmation email sent successfully to: %s", user_email)
        except Exception as e:
            messages.warning(self.request, 'Account created successfully, but we were unable to send a confirmation email. Please try again later.')
            logger.warning("Failed to send confirmation email to %s: %s", user_email, str(e))

        return response

    def form_invalid(self, form):
        # Display an error message if the form is invalid
        messages.error(self.request, 'Please correct the errors below.')
        client_ip = get_client_ip(self.request)
        logger.warning("Registration failed due to invalid form submission. IP: %s", client_ip)
        return super().form_invalid(form)

# class CustomLoginView(LoginView):
#     form_class = LoginForm
#     template_name = 'accounts/login.html'
#     redirect_authenticated_user = True

#     def get_success_url(self):
#         client_ip = get_client_ip(self.request)
#         # Use email since your user model might not have a username
#         user_id = getattr(self.request.user, 'email', 'Unknown')
#         logger.info("User logged in successfully: %s, IP: %s", user_id, client_ip)
#         # logger.info("User logged in successfully: %s, IP: %s", self.request.user.username, client_ip)
#         return reverse_lazy('home')

class CustomLoginView(AllauthLoginView):
    template_name = 'accounts/login.html'
    
    def form_invalid(self, form):
        messages.error(self.request, 'The email address and/or password you specified are not correct.')
        return super().form_invalid(form)
    
    # Allauth uses this method instead of get_success_url sometimes, 
    # but setting this is safer:
    def get_success_url(self):
        client_ip = get_client_ip(self.request)
        # Allauth attaches the user to the form or request
        user_email = getattr(self.request.user, 'email', 'Unknown')
        logger.info("User logged in successfully: %s, IP: %s", user_email, client_ip)
        return reverse_lazy('home')

class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('login')

    def dispatch(self, request, *args, **kwargs):
        response = super().dispatch(request, *args, **kwargs)
        client_ip = get_client_ip(request)
        logger.info("User logged out successfully: %s, IP: %s", request.user.username, client_ip)
        messages.success(self.request, 'You have been successfully logged out.')
        return response

class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = ProfileUpdateForm
    template_name = 'accounts/profile_update.html'
    success_url = reverse_lazy('profile_update')

    def get_object(self, queryset=None):
        return self.request.user

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, 'Your profile has been updated successfully!')
        client_ip = get_client_ip(self.request)
        logger.info("User profile updated successfully: %s, IP: %s", self.request.user.username, client_ip)
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, 'Please correct the errors below.')
        client_ip = get_client_ip(self.request)
        logger.warning("Profile update failed for user: %s, IP: %s", self.request.user.username, client_ip)
        return super().form_invalid(form)