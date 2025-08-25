from rest_framework.decorators import api_view 
from rest_framework.response import Response
from rest_framework import status
from .models import User
from .serializer import UserSerializer
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from Cnx_IoT.forms import ConnexionForm
from outils.crypto import generate_keys, load_ecc_keys, derive_shared_key
from Crypto.PublicKey import ECC
import requests
from django.utils.text import slugify
import uuid
from .forms import FileCryptoForm
from outils.crypto import encrypt, decrypt, load_ecc_keys, connexion_ECDH
from outils.crypto import DOSSIERS
from outils.Blockchain import blockchain
from django.http import JsonResponse
from outils.cnx_blockchain import charger_blockchain_depuis_fichier, parcourir_liste, test_connexion
import os

# Create your views here.

@api_view(['GET'])
def get_users(request): 
	users = User.objects.all()
	serializer = UserSerializer(users, many= True) 
	return Response(serializer.data)


@api_view(['POST'])
def create_user(request):
	serializer= UserSerializer(data=request.data)
	if serializer.is_valid():
		serializer.save()
		return Response(serializer.data, status = status.HTTP_201_CREATED)
	return Response(serializer.errors, status = status.HTTP_400_BAD_REQUEST)

#gérer les opérations CRUD (lecture, mise à jour, suppression) d’un utilisateur spécifique (User) via son identifiant (pk).
@api_view(['GET' , 'PUT', 'DELETE'])
def user_detail(request, pk):
	try:
		user = User.objects.get(pk=pk)#primary_key, Ex: GET /api/users/3 → retourne les infos de l'utilisateur ayant id=3.
	except User.DoesNotExist:
		return Response(status = status.HTTP__404_NOT_FOUND)

	if request.method == 'GET':#lire/recuperer les données d'un utilisateur
		serializer = UserSerializer(user)
		return Response(serializer.data)

	elif request.method == 'PUT':#modifier les données
		serializer = UserSerializer(user, data=request.data)
		if serializer.is_valid():
			serializer.save()
			return Response(serializer.data)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

	elif request.method == 'DELETE':
		user.delete()
		return Response(status=status.HTTP__204_NOT_CONTENT)


@csrf_exempt
def users_page_view(request):
    users = User.objects.all().order_by('name')
    form_connexion = ConnexionForm()

    if request.method == 'POST':
        form_connexion = ConnexionForm(request.POST, request.FILES)
        if form_connexion.is_valid():
            connexion = form_connexion.save(commit=False)

            # Créer ou récupérer Objet A
            objet_a_name = connexion.objet_a
            user_a, created_a = User.objects.get_or_create(name=objet_a_name)
            if created_a or not user_a.ID:
                user_a.ID = uuid.uuid4()
                user_a.save()
                generate_keys(user_a.name)
            else:
                print(f"[INFO] Clés déjà existantes pour {user_a.name}, génération ignorée.")

            # Créer ou récupérer Objet B
            objet_b_name = connexion.objet_b
            user_b, created_b = User.objects.get_or_create(name=objet_b_name)
            if created_b or not user_b.ID:
                user_b.ID = uuid.uuid4()
                user_b.save()
                generate_keys(user_b.name)
            else:
                print(f"[INFO] Clés déjà existantes pour {user_b.name}, génération ignorée.")

            connexion.save()
            print("Connexion sécurisée validée !")
            return redirect('/api_rest/web/')

    return render(request, 'users.html', {
        'users': users,
        'form': form_connexion,
    })

@csrf_exempt
def encrypt_file_view(request):
    if request.method == 'POST':
        form = FileCryptoForm(request.POST, request.FILES)
        if form.is_valid():
            fichier = request.FILES['fichier']
            objet_a = form.cleaned_data['objet_a']
            objet_b = form.cleaned_data['objet_b']

            # Créer le chemin de stockage temporaire
            upload_dir = os.path.join(DOSSIERS["cles"], "uploads")
            os.makedirs(upload_dir, exist_ok=True)

            # Sauvegarde temporaire du fichier
            filepath = os.path.join(upload_dir, fichier.name)
            with open(filepath, 'wb') as f:
                for chunk in fichier.chunks():
                    f.write(chunk)

            #  Vérifier la blockchain d'abord
            if test_connexion(objet_a, objet_b):
                print(f"[INFO] Connexion déjà validée (blockchain) entre {objet_a} et {objet_b}.")
                pub_b, _ = load_ecc_keys(objet_b)
                _, priv_a = load_ecc_keys(objet_a)
            else:
                print(f"[INFO] Aucune connexion trouvée, génération de nouvelles clés.")
                connexion_ECDH(objet_a, objet_b)
                pub_b, _ = load_ecc_keys(objet_b)
                _, priv_a = load_ecc_keys(objet_a)

            # Chiffrement
            #pub_b, priv_a = load_ecc_keys(objet_b)[0], load_ecc_keys(objet_a)[1]
            encrypt(filepath, pub_b, priv_a, sender_name=objet_a, receiver_name=objet_b)

            # Nettoyage (optionnel)
            os.remove(filepath)

            return render(request, 'result.html', {'message': 'Fichier chiffré avec succès'})
    else:
        form = FileCryptoForm()

    return render(request, 'encrypt_file.html', {'form': form})


@csrf_exempt
def decrypt_file_view(request):
    if request.method == 'POST':
        form = FileCryptoForm(request.POST, request.FILES)
        if form.is_valid():
            fichier = request.FILES['fichier']
            objet_a = form.cleaned_data['objet_a']
            objet_b = form.cleaned_data['objet_b']

            upload_dir = os.path.join(DOSSIERS["cles"], "uploads")
            os.makedirs(upload_dir, exist_ok=True)

            filepath = os.path.join(upload_dir, fichier.name)
            with open(filepath, 'wb') as f:
                for chunk in fichier.chunks():
                    f.write(chunk)

            #  Vérifier d'abord si la connexion existe déjà dans la blockchain
            if test_connexion(objet_a, objet_b):
                print(f"[INFO] Connexion déjà validée (blockchain) entre {objet_a} et {objet_b}.")
                pub_a, _ = load_ecc_keys(objet_a)
                _, priv_b = load_ecc_keys(objet_b)
            else:
                print(f"[INFO] Aucune connexion trouvée, génération de nouvelles clés.")
                connexion_ECDH(objet_a, objet_b)
                pub_a, _ = load_ecc_keys(objet_a)
                _, priv_b = load_ecc_keys(objet_b)


           #pub_a, priv_b = load_ecc_keys(objet_a)[0], load_ecc_keys(objet_b)[1]
            decrypt(filepath, pub_a, priv_b, sender_name=objet_a, receiver_name=objet_b)

            os.remove(filepath)

            return render(request, 'result.html', {'message': 'Fichier déchiffré avec succès'})
    else:
        form = FileCryptoForm()

    return render(request, 'decrypt_file.html', {'form': form})



def enregistrer_connexion(objet_a, objet_b):
    # Connexion validée → enregistrer
    blockchain = Blockchain()
    blockchain.add_block(objet_a, objet_b, pub_key_a, pub_key_b)



def tester_connexion_view(request):
    objetA = request.GET.get("objetA")
    objetB = request.GET.get("objetB")

    if not objetA or not objetB:
        return JsonResponse({"error": "Veuillez fournir objetA et objetB"}, status=400)

    liste_couples = charger_blockchain_depuis_fichier("blockchain.json")
    est_connecte = parcourir_liste(liste_couples, objetA, objetB)

    return JsonResponse({
        "objetA": objetA,
        "objetB": objetB,
        "connexion": est_connecte
    })