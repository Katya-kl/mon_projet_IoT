from django.db import models
import uuid


# Create your models here.
class User(models.Model):
	name = models.CharField(max_length=100)
	ID = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

	def __str__(self):
		return self.name

class FichierTransfert(models.Model):
    id = models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)
    nom = models.CharField(max_length=255)
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='fichiers_envoyes')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='fichiers_recus')
    fichier_chiffre = models.FileField(upload_to='fichiers_transferts/')
    timestamp = models.DateTimeField(auto_now_add=True)
    est_dechiffre = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.nom} de {self.sender.name} à {self.receiver.name}"