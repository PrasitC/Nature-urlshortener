from django.urls import path
from .views import home, redirect_short_url

urlpatterns = [
    path('', home, name='home'),
    path('redirect/<str:short_code>/', redirect_short_url, name='redirect_short_url'),
]