from django.shortcuts import render, get_object_or_404
from django.views.generic import TemplateView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import datetime, timedelta
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django import forms
from django.core.mail import send_mail, mail_admins
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from decimal import Decimal
from django.views.generic import ListView
from Order.models import Order, OrderItem
from Wallet.models import Wallet, WalletTransaction, WalletTopUp
from Cart.models import Cart, CartItem
from django.contrib.auth import get_user_model
from accounts.forms import ProfileUpdateForm
from accounts.models import CustomUser
from django.views import View
from django.http import Http404

User = get_user_model()

class UserDashBoardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/user_dashboard.html'
    login_url = '/accounts/login/'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # User Profile Information
        context['user_profile'] = {
            'full_name': f"{user.first_name} {user.last_name}".strip() or user.username,
            'email': user.email,
            'phone': getattr(user, 'phone_number', 'Not provided'),
            'join_date': user.date_joined,
            'last_login': user.last_login,
        }
        
        # Wallet Information
        try:
            wallet = Wallet.objects.get(user=user)
            context['wallet'] = {
                'balance': wallet.balance,
                'recent_transactions': wallet.transactions.order_by('-created_at')[:5]
            }
        except Wallet.DoesNotExist:
            context['wallet'] = {
                'balance': 0.00,
                'recent_transactions': []
            }
        
        # Orders Summary
        orders = Order.objects.filter(user=user).order_by('-created_at')
        context['orders_summary'] = {
            'total_orders': orders.count(),
            'pending_orders': orders.filter(order_status='pending').count(),
            'confirmed_orders': orders.filter(order_status='confirmed').count(),
            'delivered_orders': orders.filter(order_status='delivered').count(),
            'recent_orders': orders[:5],
            'total_spent': orders.filter(payment_status='verified').aggregate(
                total=Sum('final_price')
            )['total'] or 0
        }
        
        # Cart Information
        try:
            cart = Cart.objects.get(user=user)
            cart_items = cart.items.all()
            context['cart_summary'] = {
                'total_items': sum(item.quantity for item in cart_items),
                'total_value': cart.total_price,
                'items_count': cart_items.count(),
                'has_items': cart_items.exists()
            }
        except Cart.DoesNotExist:
            context['cart_summary'] = {
                'total_items': 0,
                'total_value': 0.00,
                'items_count': 0,
                'has_items': False
            }
        
        # Recent Activity (last 30 days)
        thirty_days_ago = timezone.now() - timedelta(days=30)
        recent_orders = orders.filter(created_at__gte=thirty_days_ago)
        recent_transactions = WalletTransaction.objects.filter(
            user=user, created_at__gte=thirty_days_ago
        ).order_by('-created_at')[:10]
        
        context['recent_activity'] = {
            'orders': recent_orders[:5],
            'transactions': recent_transactions[:5]
        }
        
        # Statistics for charts/graphs
        context['statistics'] = self.get_user_statistics(user)
        
        return context
    
    def get_user_statistics(self, user):
        """Generate statistics for dashboard charts"""
        # Monthly order statistics (last 6 months)
        six_months_ago = timezone.now() - timedelta(days=180)
        monthly_orders = []
        monthly_spending = []
        
        for i in range(6):
            month_start = timezone.now().replace(day=1) - timedelta(days=30*i)
            month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
            
            orders_count = Order.objects.filter(
                user=user,
                created_at__gte=month_start,
                created_at__lte=month_end
            ).count()
            
            spending = Order.objects.filter(
                user=user,
                created_at__gte=month_start,
                created_at__lte=month_end,
                payment_status='verified'
            ).aggregate(total=Sum('final_price'))['total'] or 0
            
            monthly_orders.append({
                'month': month_start.strftime('%b %Y'),
                'orders': orders_count
            })
            monthly_spending.append({
                'month': month_start.strftime('%b %Y'),
                'amount': float(spending)
            })
        
        # Order status distribution
        status_distribution = []
        for status_code, status_name in Order.ORDER_STATUS_CHOICES:
            count = Order.objects.filter(user=user, order_status=status_code).count()
            if count > 0:
                status_distribution.append({
                    'status': status_name,
                    'count': count
                })
        
        return {
            'monthly_orders': list(reversed(monthly_orders)),
            'monthly_spending': list(reversed(monthly_spending)),
            'status_distribution': status_distribution
        }

class UserProfileView(LoginRequiredMixin, UpdateView):
    model = CustomUser
    form_class = ProfileUpdateForm
    template_name = 'dashboard/user_profile.html'
    login_url = '/accounts/login/'
    success_url = reverse_lazy('user_dashboard:profile')
    
    def get_object(self):
        return self.request.user
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['instance'] = self.request.user
        return kwargs
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Add user data to context
        context['user'] = user
        
        # Add account statistics with error handling
        try:
            # Total orders
            total_orders = Order.objects.filter(user=user).count()
            context['total_orders'] = total_orders
        except Exception as e:
            context['total_orders'] = 0
            messages.error(self.request, f"Error loading order data: {str(e)}")
        
        try:
            # Wallet balance
            wallet = Wallet.objects.get(user=user)
            context['wallet_balance'] = wallet.balance
        except Wallet.DoesNotExist:
            context['wallet_balance'] = Decimal('0.00')
        except Exception as e:
            context['wallet_balance'] = Decimal('0.00')
            messages.error(self.request, f"Error loading wallet data: {str(e)}")
        
        try:
            # Cart items count
            cart = Cart.objects.get(user=user)
            cart_items_count = sum(item.quantity for item in cart.items.all())
            context['cart_items'] = cart_items_count
        except Cart.DoesNotExist:
            context['cart_items'] = 0
        except Exception as e:
            context['cart_items'] = 0
            messages.error(self.request, f"Error loading cart data: {str(e)}")
        
        return context
    
    def form_valid(self, form):
        # Ensure the user can only update their own profile
        if form.instance != self.request.user:
            messages.error(self.request, "You can only update your own profile.")
            return redirect('user_dashboard:profile')
        
        messages.success(self.request, "Your profile has been updated successfully!")
        return super().form_valid(form)
    
    def form_invalid(self, form):
        # Add detailed error messages
        for field, errors in form.errors.items():
            for error in errors:
                if field == '__all__':
                    messages.error(self.request, f"Form error: {error}")
                else:
                    field_name = form.fields[field].label or field.replace('_', ' ').title()
                    messages.error(self.request, f"{field_name}: {error}")
        
        return super().form_invalid(form)

class OrderDetailAjaxView(View):
    """This view is ONLY for the modal (returns HTML fragment)"""
    
    def get(self, request, order_ref):
        if not request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            raise Http404("AJAX only")

        order = get_object_or_404(Order, order_ref=order_ref, user=request.user)

        order_items = order.items.select_related('variant').all()

        try:
            wallet = Wallet.objects.get(user=request.user)
            wallet_balance = wallet.balance
        except Wallet.DoesNotExist:
            wallet_balance = Decimal('0.00')

        context = {
            'order': order,
            'order_items': order_items,
            'wallet_balance': wallet_balance,
        }

        # IMPORTANT: Use the new MODAL fragment template
        return render(request, 'dashboard/order_detail_modal.html', context)



class UserOrdersView(LoginRequiredMixin, ListView):
    model = Order
    template_name = 'dashboard/user_orders.html'
    context_object_name = 'orders'
    paginate_by = 10
    login_url = '/accounts/login/'

    def get_queryset(self):
        queryset = Order.objects.filter(user=self.request.user).order_by('-created_at')

        # Search (order_ref or product name inside items)
        search = self.request.GET.get('search', '').strip()
        if search:
            queryset = queryset.filter(
                Q(order_ref__icontains=search) |
                Q(items__product_name__icontains=search)
            ).distinct()

        # Status filter
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(order_status=status)

        # Date range filter
        date_range = self.request.GET.get('date_range')
        if date_range:
            try:
                days = int(date_range)
                date_from = timezone.now() - timedelta(days=days)
                queryset = queryset.filter(created_at__gte=date_from)
            except ValueError:
                pass

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Preserve filter values in template
        context['search_query'] = self.request.GET.get('search', '')
        context['selected_status'] = self.request.GET.get('status', '')
        context['selected_date_range'] = self.request.GET.get('date_range', '')
        return context

class UserWalletView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/user_wallet.html'
    login_url = '/accounts/login/'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        try:
            wallet = Wallet.objects.get(user=user)
            transactions = wallet.transactions.order_by('-created_at')
            
            # Pagination for transactions
            paginator = Paginator(transactions, 15)
            page_number = self.request.GET.get('page')
            page_obj = paginator.get_page(page_number)
            
            # Calculate totals using the new methods
            total_deposits = wallet.get_total_deposits()
            total_withdrawals = wallet.get_total_withdrawals()
            total_transactions = wallet.get_total_transactions()
            
            context['wallet'] = wallet
            context['transactions'] = page_obj
            context['page_obj'] = page_obj
            context['total_deposits'] = wallet.get_total_deposits()
            context['total_withdrawals'] = wallet.get_total_withdrawals()
            context['total_transactions'] = total_transactions
            
        except Wallet.DoesNotExist:
            context['wallet'] = None
            context['transactions'] = []
            context['total_deposits'] = Decimal('0.00')
            context['total_withdrawals'] = Decimal('0.00')
            context['total_transactions'] = 0
        
        return context

# Add this form class
class AddMoneyForm(forms.ModelForm):
    class Meta:
        model = WalletTopUp
        fields = ['amount', 'payment_method', 'mobile_bank', 'mobile_account_number', 
                 'reference_id', 'bank_name', 'account_holder_name', 'bank_account_number', 
                 'receipt_image', 'transaction_reference']
        widgets = {
            'amount': forms.NumberInput(attrs={
                'class': 'w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Enter amount (minimum ৳ 200)',
                'min': '200',
                'step': '0.01'
            }),
            'payment_method': forms.Select(attrs={
                'class': 'w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500',
                'onchange': 'togglePaymentFields()'
            }),
            'mobile_bank': forms.Select(attrs={
                'class': 'w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500'
            }),
            'mobile_account_number': forms.TextInput(attrs={
                'class': 'w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Enter mobile account number'
            }),
            'reference_id': forms.TextInput(attrs={
                'class': 'w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Enter transaction reference ID'
            }),
            'bank_name': forms.TextInput(attrs={
                'class': 'w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Enter bank name'
            }),
            'account_holder_name': forms.TextInput(attrs={
                'class': 'w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Enter account holder name'
            }),
            'bank_account_number': forms.TextInput(attrs={
                'class': 'w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Enter bank account number'
            }),
            'receipt_image': forms.FileInput(attrs={
                'class': 'w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500',
                'accept': 'image/*',
                'required': True
            }),
            'transaction_reference': forms.TextInput(attrs={
                'class': 'w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Enter transaction reference (optional)'
            })
        }
    
    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount and amount < 200:
            raise forms.ValidationError("Minimum top-up amount is ৳200")
        if amount and amount > 500000:
            raise forms.ValidationError("Maximum top-up amount is ৳50,000")
        return amount
    
    def clean(self):
        cleaned_data = super().clean()
        payment_method = cleaned_data.get('payment_method')
        
        if payment_method == 'mobile_banking':
            mobile_bank = cleaned_data.get('mobile_bank')
            mobile_account_number = cleaned_data.get('mobile_account_number')
            reference_id = cleaned_data.get('reference_id')
            
            if not mobile_bank:
                raise forms.ValidationError("Mobile bank is required for mobile banking")
            if not mobile_account_number:
                raise forms.ValidationError("Mobile account number is required for mobile banking")
            if not reference_id:
                raise forms.ValidationError("Reference ID is required for mobile banking")
        
        elif payment_method == 'bank_transfer':
            bank_name = cleaned_data.get('bank_name')
            account_holder_name = cleaned_data.get('account_holder_name')
            bank_account_number = cleaned_data.get('bank_account_number')
            
            if not bank_name:
                raise forms.ValidationError("Bank name is required for bank transfer")
            if not account_holder_name:
                raise forms.ValidationError("Account holder name is required for bank transfer")
            if not bank_account_number:
                raise forms.ValidationError("Bank account number is required for bank transfer")
        
        return cleaned_data
    
class AddMoneyView(LoginRequiredMixin, CreateView):
    model = WalletTopUp
    form_class = AddMoneyForm
    template_name = 'dashboard/add_money.html'
    login_url = '/accounts/login/'
    success_url = reverse_lazy('user_dashboard:wallet')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Get or create wallet
        wallet, created = Wallet.objects.get_or_create(user=user)
        context['wallet'] = wallet
        
        # Recent top-ups
        recent_topups = WalletTopUp.objects.filter(user=user).order_by('-created_at')[:5]
        context['recent_topups'] = recent_topups
        
        return context
    
    def send_user_email(self, topup):
        """Send confirmation email to user"""
        try:
            subject = f'Wallet Top-up Request Submitted - ৳{topup.amount}'
            
            # Create email context
            email_context = {
                'user': topup.user,
                'topup': topup,
                'amount': topup.amount,
                'payment_method': topup.get_payment_method_display(),
                'reference_id': topup.reference_id or topup.transaction_reference,
                'site_name': 'Excel Tech',
            }
            
            # Render HTML email template
            html_message = render_to_string('emails/topup_user_confirmation.html', email_context)
            plain_message = strip_tags(html_message)
            
            # Send email
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[topup.user.email],
                html_message=html_message,
                fail_silently=False,
            )
            
        except Exception as e:
            print(f"Failed to send user email: {str(e)}")
    
    def send_admin_email(self, topup):
        """Send notification email to admin"""
        try:
            subject = f'New Wallet Top-up Request - {topup.user.username} - ৳{topup.amount}'
            
            # Create email context
            email_context = {
                'user': topup.user,
                'topup': topup,
                'amount': topup.amount,
                'payment_method': topup.get_payment_method_display(),
                'mobile_bank': topup.get_mobile_bank_display() if topup.mobile_bank else None,
                'mobile_account': topup.mobile_account_number,
                'reference_id': topup.reference_id,
                'bank_name': topup.bank_name,
                'account_holder': topup.account_holder_name,
                'bank_account': topup.bank_account_number,
                'has_receipt': bool(topup.receipt_image),
                'admin_url': f"{settings.SITE_URL}/admin/Wallet/wallettopup/{topup.id}/change/" if hasattr(settings, 'SITE_URL') else None,
                'site_name': 'Excel Tech',
            }
            
            # Render HTML email template
            html_message = render_to_string('emails/topup_admin_notification.html', email_context)
            plain_message = strip_tags(html_message)
            
            # Send to admins using mail_admins
            mail_admins(
                subject=subject,
                message=plain_message,
                html_message=html_message,
                fail_silently=False,
            )
            
        except Exception as e:
            print(f"Failed to send admin email: {str(e)}")
    
    def form_valid(self, form):
        # Get or create wallet for the user
        wallet, created = Wallet.objects.get_or_create(user=self.request.user)
        
        # Set the user and wallet for the top-up
        form.instance.user = self.request.user
        form.instance.wallet = wallet
        form.instance.created_by = self.request.user
        
        # Save the form
        response = super().form_valid(form)
        
        # Send emails after successful form submission
        try:
            self.send_user_email(self.object)
            self.send_admin_email(self.object)
        except Exception as e:
            print(f"Error sending emails: {str(e)}")
            # Don't fail the form submission if email fails
        
        # Add success message
        messages.success(
            self.request, 
            f"Top-up request of ৳{form.instance.amount} has been submitted successfully. "
            "You will receive an email confirmation shortly. It will be processed within 24 hours after verification."
        )
        
        return response
    
    def form_invalid(self, form):
        messages.error(
            self.request,
            "There was an error with your top-up request. Please check the form and try again."
        )
        return super().form_invalid(form)
    
    def get_success_url(self):
        return reverse_lazy('user_dashboard:wallet')