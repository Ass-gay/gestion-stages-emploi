# Importer ModelForm pour créer un formulaire à partir d'un modèle Django.
from django import forms

# Importer le modèle Offre.
from .models import Offre


# Définir le formulaire utilisé pour créer et modifier une offre.
class OffreForm(forms.ModelForm):

    class Meta:
        model = Offre

        # L'entreprise ne choisit ni son propriétaire ni son statut.
        fields = [
            'titre',
            'description',
            'type_offre',
            'lieu',
            'date_limite',
        ]

        widgets = {
            'titre': forms.TextInput(attrs={
                'placeholder': 'Exemple : Développeur web junior'
            }),

            'description': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Décrivez les missions et les compétences demandées...'
            }),

            'date_limite': forms.DateInput(attrs={
                'type': 'date'
            }),
        }