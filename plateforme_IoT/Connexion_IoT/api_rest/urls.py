from django.urls import path
from .views import get_users, create_user, user_detail
from . import views
from . import views as api_views

urlpatterns = [
	path('users/', get_users, name='get_users'),
	path('users/create/', create_user, name='create_user'),
	path('users/<int:pk>/', user_detail, name='user_detail'),
	path('web/', views.users_page_view, name='users_web'),
	path('fichier/encrypt/', views.encrypt_file_view, name='encrypt_file'),
	path('fichier/decrypt/', views.decrypt_file_view, name='decrypt_file'),
	


]