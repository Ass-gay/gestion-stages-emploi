
# Importation des modèles Django pour créer les tables et les relations.
from django.db import models

# Importation du modèle User intégré à Django.
# Il gère les comptes, les noms d'utilisateur et les mots de passe.
from django.contrib.auth.models import User


# Profil professionnel d'une entreprise inscrite sur la plateforme.
class Entreprise(models.Model):

    # Compte Django associé à cette entreprise.
    # OneToOneField signifie qu'un compte possède au maximum
    # un profil entreprise et qu'un profil appartient à un seul compte.
    utilisateur = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profil_entreprise'
    )

    # Nom officiel ou commercial de l'entreprise.
    nom_entreprise = models.CharField(max_length=150)

    # Secteur d'activité : informatique, commerce, santé, etc.
    secteur = models.CharField(max_length=100)

    # Adresse ou localisation de l'entreprise.
    adresse = models.CharField(max_length=200)

    # Numéro de téléphone de l'entreprise.
    # blank=True et default='' rendent ce champ facultatif dans ce modèle.
    telephone = models.CharField(max_length=20, blank=True, default='')

    # Représentation lisible du profil dans l'administration Django.
    def __str__(self):
        return self.nom_entreprise



# Profil académique d'un étudiant inscrit sur la plateforme.
class Etudiant(models.Model):

    # Compte Django associé à cet étudiant.
    # OneToOneField garantit un seul profil étudiant par compte.
    utilisateur = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profil_etudiant'
    )

    # Formation suivie par l'étudiant.
    # Exemple : Informatique de gestion.
    formation = models.CharField(max_length=150)

    # Niveau d'études actuel.
    # Exemple : Licence 3.
    niveau = models.CharField(max_length=50)

    # Nom de l'université ou de l'établissement.
    etablissement = models.CharField(max_length=150)

    # Nom affiché lorsqu'on représente l'étudiant sous forme de texte.
    def __str__(self):
        return f"{self.utilisateur.username} - {self.formation}"

# Messages envoyés depuis le formulaire de contact. 
class Contact(models.Model):

    # Nom complet de la personne qui envoie le message.
    nom = models.CharField(max_length=150)

    # Adresse e-mail de la personne.
    email = models.EmailField()

    # Sujet du message.
    sujet = models.CharField(max_length=200)

    # Contenu du message.
    message = models.TextField()

    # Date et heure d'enregistrement du message.
    date_envoi = models.DateTimeField(auto_now_add=True)

    # Indique si le message a été traité.
    traite = models.BooleanField(default=False)

    # Représentation du message dans l'administration Django.
    def __str__(self):
        return f"{self.sujet} - {self.nom}"

    # Organiser les messages du plus récent au plus ancien.
    class Meta:
        ordering = ['-date_envoi']
        verbose_name = "Message de contact"
        verbose_name_plural = "Messages de contact"
