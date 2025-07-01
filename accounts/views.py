from django.views.generic.edit import CreateView, UpdateView
from django.urls import reverse_lazy
from django.contrib import messages
from .forms import CustomUserCreationForm, ProfileUpdateForm
from django.contrib.auth.views import LoginView, LogoutView
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import get_user_model

User = get_user_model()

class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('login')  # Redirect to login page after successful registration

    def form_valid(self, form):
        # Save the form and get the user instance
        response = super().form_valid(form)  # This saves the user object and logs them in (if applicable)
        
        # Get the user's email (or username if available)
        # Get the user's email and username (if available)
        user_email = getattr(self.object, 'email', None)
        username = getattr(self.object, 'first_name', None)
        # Determine the user identifier (fallback to email or "User" if both are missing)
        user_identifier = username or user_email or "User"
        
        # Send a confirmation email to the user
        user_email = self.object.email  # Get the user's email from the saved object
        subject = 'Welcome to Our Platform!'
        message = (
            f'Hello {user_identifier},\n\n'
            'Thank you for registering on our platform. '
            'Your account has been created successfully. '
            'You can now log in and start using our services.\n\n'
            'Best regards,\n'
            'The Team'
        )
        from_email = settings.DEFAULT_FROM_EMAIL  # Use the default sender email from settings
        recipient_list = [user_email]

        try:
            send_mail(subject, message, from_email, recipient_list)
            messages.success(self.request, 'Account created successfully! A confirmation email has been sent to your inbox.')
        except Exception as e:
            # Log the error and notify the user if email sending fails
            messages.warning(self.request, 'Account created successfully, but we were unable to send a confirmation email. Please try again later.')

        return response

    def form_invalid(self, form):
        # Display an error message if the form is invalid
        messages.error(self.request, 'Please correct the errors below.')
        return super().form_invalid(form)

class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True
    
    
    def get_success_url(self):
        return reverse_lazy('home')


class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('login')

    def dispatch(self, request, *args, **kwargs):
        response = super().dispatch(request, *args, **kwargs)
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
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Please correct the errors below.')
        return super().form_invalid(form)



    
    
