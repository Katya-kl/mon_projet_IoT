from django import forms
from .models import User
from Cnx_IoT.models import Connexion

class UserForm(forms.ModelForm):
    class Meta:
        model = Connexion
        fields = ['objet_a', 'objet_b', 'fichier']

class FileCryptoForm(forms.Form):
    fichier = forms.FileField(label="Fichier à traiter")
    objet_a = forms.CharField(label="Objet A")
    objet_b = forms.CharField(label="Objet B")