# se qui transforme notre modele en données Json auxquelles nous pouvons accéder dans notre API 
from rest_framework import serializers 
from .models import User 


class UserSerializer(serializers.ModelSerializer):
	class Meta:
		model = User
		fields = '__all__'