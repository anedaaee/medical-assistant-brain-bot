from django.urls import path
from .views import get_apikey,regenerate_apikey

urlpatterns = [
    path('get-api-key/', get_apikey),
    path('regenerate-apikey/', regenerate_apikey),
]