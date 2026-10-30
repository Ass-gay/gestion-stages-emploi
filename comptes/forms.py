
# Importer le formulaire Django qui gère la création sécurisée des comptes.
from django.contrib.auth.forms import UserCreationForm

# Importer le modèle User intégré à Django.
from django.contrib.auth.models import User

# Importer les outils permettant de créer des formulaires personnalisés.
from django import forms



# Définir le formulaire d'inscription personnalisé de notre plateforme.
class InscriptionForm(UserCreationForm):

    # Ajouter un champ pour demander l'adresse e-mail.
    email = forms.EmailField(
        required=True,
        label="Adresse e-mail"
    )


    # Proposer les deux types de comptes autorisés à l'inscription.
    ROLE_CHOICES = [
        ("etudiant", "Étudiant"),
        ("entreprise", "Entreprise"),
    ]

    # Ajouter un champ obligatoire pour choisir le rôle.
    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        required=True,
        label="Type de compte"
    )


    # Informations demandées aux étudiants.
    formation = forms.CharField(
        max_length=150,
        required=False,
        label="Formation"
    )

    niveau = forms.CharField(
        max_length=50,
        required=False,
        label="Niveau d'études"
    )

    etablissement = forms.CharField(
        max_length=150,
        required=False,
        label="Établissement"
    )

    # Informations demandées aux entreprises.
    nom_entreprise = forms.CharField(
        max_length=150,
        required=False,
        label="Nom de l'entreprise"
    )

    secteur = forms.CharField(
        max_length=100,
        required=False,
        label="Secteur d'activité"
    )

    adresse = forms.CharField(
        max_length=200,
        required=False,
        label="Adresse de l'entreprise"
    )

    telephone = forms.CharField(
        max_length=20,
        required=False,
        label="Téléphone"
    )

    # Définir les champs du compte que le formulaire doit utiliser.
    class Meta:
        # Indiquer que ce formulaire crée un compte Django User.
        model = User

        
        # Définir tous les champs qui seront affichés dans le formulaire.
        fields = (
            "username",
            "email",
            "password1",
            "password2",
            "role",
            "formation",
            "niveau",
            "etablissement",    
            "nom_entreprise",
            "secteur",
            "adresse",
            "telephone",
        )


    
    # Vérifier les informations saisies avant de créer le compte.
    def clean(self):
        # Récupérer les données déjà validées par Django.
        cleaned_data = super().clean()

        # Récupérer le rôle choisi par le visiteur.
        role = cleaned_data.get("role")

        # Si le visiteur est un étudiant, ses informations académiques sont obligatoires.
        if role == "etudiant":
            champs_etudiant = [
                "formation",
                "niveau",
                "etablissement",
            ]

            # Signaler les champs manquants.
            for champ in champs_etudiant:
                if not cleaned_data.get(champ):
                    self.add_error(
                        champ,
                        "Ce champ est obligatoire pour un étudiant."
                    )

        # Si le visiteur représente une entreprise, vérifier ses informations.
        elif role == "entreprise":
            champs_entreprise = [
                "nom_entreprise",
                "secteur",
                "adresse",
            ]

            # Signaler les champs manquants.
            for champ in champs_entreprise:
                if not cleaned_data.get(champ):
                    self.add_error(
                        champ,
                        "Ce champ est obligatoire pour une entreprise."
                    )

        # Renvoyer les données nettoyées.
        return cleaned_data

# Formulaire réservé à l'inscription des étudiants.
class InscriptionEtudiantForm(InscriptionForm):

    class Meta(InscriptionForm.Meta):
        fields = (
            "username",
            "email",
            "password1",
            "password2",
            "formation",
            "niveau",
            "etablissement",
        )

    def clean(self):
        cleaned_data = super().clean()

        for champ in ("formation", "niveau", "etablissement"):
            if not cleaned_data.get(champ):
                self.add_error(
                    champ,
                    "Ce champ est obligatoire pour un étudiant."
                )

        return cleaned_data

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        champs_autorises = [
            "username",
            "email",
            "password1",
            "password2",
            "formation",
            "niveau",
            "etablissement",
        ]

        for champ in list(self.fields):
            if champ not in champs_autorises:
                self.fields.pop(champ)


# Formulaire réservé à l'inscription des entreprises.
class InscriptionEntrepriseForm(InscriptionForm):

    class Meta(InscriptionForm.Meta):
        fields = (
            "username",
            "email",
            "password1",
            "password2",
            "nom_entreprise",
            "secteur",
            "adresse",
            "telephone",
        )

    def clean(self):
        cleaned_data = super().clean()

        for champ in ("nom_entreprise", "secteur", "adresse"):
            if not cleaned_data.get(champ):
                self.add_error(
                    champ,
                    "Ce champ est obligatoire pour une entreprise."
                )

        return cleaned_data

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        champs_autorises = [
            "username",
            "email",
            "password1",
            "password2",
            "nom_entreprise",
            "secteur",
            "adresse",
            "telephone",
        ]

        for champ in list(self.fields):
            if champ not in champs_autorises:
                self.fields.pop(champ)