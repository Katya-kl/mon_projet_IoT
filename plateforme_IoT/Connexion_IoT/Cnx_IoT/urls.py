from django.urls import path
from .views import nouvelle_connexion

urlpatterns = [
    path('nouvelle/', nouvelle_connexion, name='nouvelle_connexion'),
]