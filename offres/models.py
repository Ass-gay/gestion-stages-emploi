
# Importation du module models de Django.
# Il permet de créer des modèles et des champs pour la base de données.
from django.db import models

# Importation du modèle Entreprise créé dans l'application comptes.
from comptes.models import Entreprise

# La classe Offre représente une offre de stage ou d'emploi.
# models.Model permet à Django de gérer cette classe comme un modèle de données.
class Offre(models.Model):

    # Titre de l'offre, par exemple : "Développeur web junior".
    # CharField est utilisé pour un texte court de 200 caractères maximum.
    titre = models.CharField(max_length=200)

    # Description détaillée de l'offre :
    # missions, compétences demandées et informations complémentaires.
    # TextField accepte un texte plus long que CharField.
    description = models.TextField()


    # Choix autorisés pour le type d'offre.
    # La première valeur est enregistrée en base de données.
    # La deuxième valeur est le texte affiché aux utilisateurs.
    TYPES_OFFRE = [
        ('stage', 'Stage'),
        ('emploi', 'Emploi'),
        
    ]

    # Type de l'offre : stage ou emploi.
    # choices empêche de choisir un type en dehors de la liste définie.
    type_offre = models.CharField(
        max_length=10,
        choices=TYPES_OFFRE
    )

    # Ville ou lieu où se déroule le stage ou l'emploi.
    # Exemple : Dakar, Thiès ou Saint-Louis.
    lieu = models.CharField(max_length=100)


    # Date et heure auxquelles l'offre est publiée.
    # auto_now_add=True renseigne automatiquement cette valeur
    # lors de la création de l'offre.
    date_publication = models.DateTimeField(auto_now_add=True)

    # Date limite pour déposer une candidature.
    # DateField stocke uniquement une date, sans heure.
    date_limite = models.DateField()

    # Liste des statuts possibles pour une offre.
    STATUTS_OFFRE = [
        ('ouverte', 'Ouverte'),
        ('fermee', 'Fermée'),
    ]

    # Statut de l'offre, ouverte par défaut.
    # choices définit les valeurs autorisées.
    statut = models.CharField(
        max_length=10,
        choices=STATUTS_OFFRE,
        default='ouverte'
    )


    # Entreprise qui publie cette offre.
    # ForeignKey permet à une entreprise de publier plusieurs offres.
    # Chaque offre est associée à une seule entreprise.
    entreprise = models.ForeignKey(
        Entreprise,
        on_delete=models.CASCADE,
        related_name='offres'
    )


