from django.urls import path
from .views import HomePageView, HomePage_detailsView

urlpatterns = [
    path('', HomePageView.as_view(), name='blog_home'),
    path('details/', HomePage_detailsView.as_view(), name='blog_details'),
]
