# Importer les outils de création de formulaires Django.
from django import forms

# Importer le modèle Candidature.
from .models import Candidature


# Formulaire permettant à un étudiant de postuler à une offre.
class CandidatureForm(forms.ModelForm):

    # Définir les champs affichés dans le formulaire.
    class Meta:

        # Associer le formulaire au modèle Candidature.
        model = Candidature

        # L'étudiant saisit uniquement sa lettre de motivation.
        # L'offre et l'étudiant seront définis côté serveur.
        fields = ['lettre_motivation']

        # Personnaliser le champ de lettre de motivation.
        widgets = {
            'lettre_motivation': forms.Textarea(attrs={
                'rows': 8,
                'placeholder': (
                    'Présentez votre motivation et expliquez '
                    'pourquoi vous souhaitez rejoindre cette entreprise...'
                )
            }),
        }

        # Ajouter un libellé clair au champ.
        labels = {
            'lettre_motivation': 'Votre lettre de motivation',
        }