from django import forms
from .models import Connexion

class ConnexionForm(forms.ModelForm):
    class Meta:
        model = Connexion
        fields = ['objet_a', 'objet_b']