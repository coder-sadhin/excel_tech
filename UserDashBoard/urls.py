from django.urls import path
from . import views

app_name = 'user_dashboard'

urlpatterns = [
    path('', views.UserDashBoardView.as_view(), name='dashboard'),
    path('profile/', views.UserProfileView.as_view(), name='profile'),
    path('orders/', views.UserOrdersView.as_view(), name='orders'),
    path('order/<str:order_ref>/', views.OrderDetailAjaxView.as_view(), name='order_detail_ajax'),
    path('wallet/', views.UserWalletView.as_view(), name='wallet'),
    path('add-money/', views.AddMoneyView.as_view(), name='add-money'),
]