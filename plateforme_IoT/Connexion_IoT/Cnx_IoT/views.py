# Cnx_IoT/views.py
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .models import Connexion
from .forms import ConnexionForm 
import uuid

def nouvelle_connexion(request):
    if request.method == 'POST':
        form = ConnexionForm(request.POST, request.FILES)
        if form.is_valid():
            connexion = form.save(commit=False)
            connexion.utilisateur = request.user  # 👈 c’est ici qu’on injecte l’utilisateur connecté
            connexion.save()
            return redirect('liste_connexions')
    else:
        form = ConnexionForm()
    return render(request, 'Cnx_IoT/nouvelle_connexion.html', {'form': form})