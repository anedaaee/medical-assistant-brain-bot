from django.urls import path
from .views import MRIPredictionView

urlpatterns = [
    path('predict_mri/', MRIPredictionView, name='mri-predict'),
]