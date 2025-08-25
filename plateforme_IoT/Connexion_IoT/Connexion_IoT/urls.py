
from django.contrib import admin
from django.urls import include
from django.urls import path
from auth_app import views as auth_views
from api_rest import views as api_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', auth_views.inscription, name='inscription'),
    path('connexion/', auth_views.connexion, name='connexion'),
    path('acceuil/', auth_views.acceuil, name='acceuil'),
    path('deconnexion/', auth_views.deconnexion, name='deconnexion'),
    path('api_rest/', include('api_rest.urls')),
    path('connexion/', include('Cnx_IoT.urls')),



    

]
