
# Importation des outils Django pour créer le modèle et ses champs.
from django.db import models

# Importation du modèle Etudiant depuis l'application comptes.
from comptes.models import Etudiant

# Importation du modèle Offre depuis l'application offres.
from offres.models import Offre


# Modèle représentant une candidature déposée par un étudiant.
class Candidature(models.Model):

    # Choix possibles pour le statut de la candidature.
    # La première valeur est enregistrée en base de données.
    # La deuxième valeur est le libellé affiché aux utilisateurs.
    STATUTS_CANDIDATURE = [
        ('soumise', 'Soumise'),
        ('en_etude', "En cours d'étude"),
        ('acceptee', 'Acceptée'),
        ('refusee', 'Refusée'),
    ]

    # Étudiant qui dépose la candidature.
    # Un étudiant peut déposer plusieurs candidatures.
    etudiant = models.ForeignKey(
        Etudiant,
        on_delete=models.CASCADE,
        related_name='candidatures'
    )

    # Offre à laquelle l'étudiant postule.
    # Une offre peut recevoir plusieurs candidatures.
    offre = models.ForeignKey(
        Offre,
        on_delete=models.CASCADE,
        related_name='candidatures'
    )

    # Lettre de motivation rédigée par l'étudiant.
    # Le champ est facultatif pour conserver la compatibilité
    # avec les candidatures existantes.
    lettre_motivation = models.TextField(blank=True, default='')

    # Date et heure d'enregistrement de la candidature.
    # Django renseigne automatiquement cette valeur à la création.
    date_candidature = models.DateTimeField(auto_now_add=True)

    # Statut initial : la candidature vient d'être soumise.
    statut = models.CharField(
        max_length=10,
        choices=STATUTS_CANDIDATURE,
        default='soumise'
    )

    # Affichage lisible d'une candidature dans l'administration Django.
    def __str__(self):
        return f"{self.etudiant} - {self.offre}"

    
    # Configuration complémentaire du modèle Candidature.
    class Meta:

        # Interdit d'enregistrer deux candidatures ayant
        # le même étudiant et la même offre.
        constraints = [
            models.UniqueConstraint(
                fields=['etudiant', 'offre'],
                name='candidature_unique_etudiant_offre'
            )
        ]

# Modèle représentant une notification destinée à un étudiant.
class Notification(models.Model):

    # Étudiant qui recevra la notification.
    etudiant = models.ForeignKey(
        Etudiant,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    # Candidature concernée par la notification.
    candidature = models.ForeignKey(
        Candidature,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    # Titre de la notification.
    titre = models.CharField(max_length=150)

    # Message détaillé de la notification.
    message = models.TextField()

    # Indique si l'étudiant a consulté la notification.
    lue = models.BooleanField(default=False)

    # Date et heure de création de la notification.
    date_creation = models.DateTimeField(auto_now_add=True)

    # Affichage lisible dans l'administration Django.
    def __str__(self):
        return f"{self.titre} - {self.etudiant}"
