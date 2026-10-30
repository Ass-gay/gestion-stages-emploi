
# Importer les décorateurs Django pour protéger les vues.
from django.contrib.auth.decorators import login_required, permission_required

# Importer HttpResponse pour envoyer une réponse simple au navigateur.
from django.http import HttpResponse

# Model
from django.db import models

# Afficher un template HTML et rediriger après une opération.
from django.shortcuts import render, redirect, get_object_or_404



# Garantir la cohérence de la création du compte et de son profil.
from django.db import transaction

# Importer les modèles des profils.
from .models import Etudiant, Entreprise, Contact

# Pour les offre
from offres.models import Offre

from candidatures.models import Candidature, Notification

# Importer le formulaire d'inscription que nous avons préparé.
from .forms import (
    InscriptionForm,
    InscriptionEtudiantForm,
    InscriptionEntrepriseForm,
)

# Message contact
from django.contrib import messages

# compteur 
from django.contrib.admin.views.decorators import staff_member_required


# Exiger une connexion pour accéder à l'espace privé.
@login_required
def espace_prive(request):
    utilisateur = request.user

    est_etudiant = hasattr(utilisateur, "profil_etudiant")
    est_entreprise = hasattr(utilisateur, "profil_entreprise")

    nombre_notifications = 0

    if est_etudiant:
        nombre_notifications = Notification.objects.filter(
            etudiant=utilisateur.profil_etudiant,
            lue=False
        ).count()

    return render(
        request,
        "comptes/espace_prive.html",
        {
            "nom_utilisateur": utilisateur.username,
            "nombre_notifications": nombre_notifications,
            "est_etudiant": est_etudiant,
            "est_entreprise": est_entreprise,
        }
    )

# Exiger la permission d'ajouter une offre.
@permission_required('offres.add_offre', raise_exception=True)
def tester_permission_ajout(request):
    # Afficher ce message si la permission est accordée.
    return HttpResponse(
        "Autorisation accordée : vous pouvez ajouter une offre."
    )


# Gérer l'inscription d'un étudiant ou d'une entreprise.
def inscription(request):

    # Si le formulaire est envoyé, récupérer les données saisies.
    if request.method == "POST":
        formulaire = InscriptionForm(request.POST)

        # Vérifier les champs et les règles de validation.
        if formulaire.is_valid():

            # Créer le compte et son profil dans une même transaction.
            with transaction.atomic():

                # Enregistrer le compte avec le mot de passe haché par Django.
                utilisateur = formulaire.save(commit=False)

                # Enregistrer l'adresse e-mail.
                utilisateur.email = formulaire.cleaned_data["email"]

                # Sauvegarder le compte dans la base de données.
                utilisateur.save()

                # Lire le rôle choisi dans le formulaire.
                role = formulaire.cleaned_data["role"]

                # Créer le profil correspondant au rôle choisi.
                if role == "etudiant":
                    Etudiant.objects.create(
                        utilisateur=utilisateur,
                        formation=formulaire.cleaned_data["formation"],
                        niveau=formulaire.cleaned_data["niveau"],
                        etablissement=formulaire.cleaned_data["etablissement"],
                    )

                    # Ajouter l'étudiant au groupe des étudiants.
                    from django.contrib.auth.models import Group
                    groupe = Group.objects.get(name="Etudiants")
                    utilisateur.groups.add(groupe)

                elif role == "entreprise":
                    Entreprise.objects.create(
                        utilisateur=utilisateur,
                        nom_entreprise=formulaire.cleaned_data["nom_entreprise"],
                        secteur=formulaire.cleaned_data["secteur"],
                        adresse=formulaire.cleaned_data["adresse"],
                        telephone=formulaire.cleaned_data["telephone"],
                    )

                    # Ajouter l'entreprise au groupe des entreprises.
                    from django.contrib.auth.models import Group
                    groupe = Group.objects.get(name="Entreprises")
                    utilisateur.groups.add(groupe)

            # Rediriger vers la page de connexion après l'inscription.
            return redirect("connexion")

    else:
        # Afficher un formulaire vide lors de la première visite.
        formulaire = InscriptionForm()

    # Afficher la page HTML avec le formulaire.
    return render(
        request,
        "registration/register.html",
        {"formulaire": formulaire}
    )

# Inscription réservée aux étudiants.
def inscription_etudiant(request):
    if request.method == "POST":
        formulaire = InscriptionEtudiantForm(request.POST)

        if formulaire.is_valid():
            with transaction.atomic():
                utilisateur = formulaire.save(commit=False)
                utilisateur.email = formulaire.cleaned_data["email"]
                utilisateur.save()

                Etudiant.objects.create(
                    utilisateur=utilisateur,
                    formation=formulaire.cleaned_data["formation"],
                    niveau=formulaire.cleaned_data["niveau"],
                    etablissement=formulaire.cleaned_data["etablissement"],
                )

                from django.contrib.auth.models import Group
                groupe = Group.objects.get(name="Etudiants")
                utilisateur.groups.add(groupe)

            messages.success(
                request,
                "Votre compte étudiant a été créé avec succès."
            )
            return redirect("connexion")

    else:
        formulaire = InscriptionEtudiantForm()

    return render(
        request,
        "registration/register_etudiant.html",
        {"formulaire": formulaire}
    )


# Inscription réservée aux entreprises.
def inscription_entreprise(request):
    if request.method == "POST":
        formulaire = InscriptionEntrepriseForm(request.POST)

        if formulaire.is_valid():
            with transaction.atomic():
                utilisateur = formulaire.save(commit=False)
                utilisateur.email = formulaire.cleaned_data["email"]
                utilisateur.save()

                Entreprise.objects.create(
                    utilisateur=utilisateur,
                    nom_entreprise=formulaire.cleaned_data["nom_entreprise"],
                    secteur=formulaire.cleaned_data["secteur"],
                    adresse=formulaire.cleaned_data["adresse"],
                    telephone=formulaire.cleaned_data["telephone"],
                )

                from django.contrib.auth.models import Group
                groupe = Group.objects.get(name="Entreprises")
                utilisateur.groups.add(groupe)

            messages.success(
                request,
                "Votre compte entreprise a été créé avec succès."
            )
            return redirect("connexion")

    else:
        formulaire = InscriptionEntrepriseForm()

    return render(
        request,
        "registration/register_entreprise.html",
        {"formulaire": formulaire}
    )


def accueil(request):
    """Afficher la page d'accueil de GestionStagesEmploi."""

    offres_recentes = Offre.objects.filter(
        statut="ouverte"
    ).order_by("-date_publication")[:6]

    return render(
        request,
        "index.html",
        {
            "offres_recentes": offres_recentes,
        }
    )

# Gérer les messages envoyés depuis le formulaire de contact.
def contact(request):

    # Traiter le formulaire lorsqu'il est soumis.
    if request.method == "POST":

        # Récupérer les informations saisies.
        nom = request.POST.get("nom", "").strip()
        email = request.POST.get("email", "").strip()
        sujet = request.POST.get("sujet", "").strip()
        message = request.POST.get("message", "").strip()

        # Vérifier que tous les champs sont renseignés.
        if nom and email and sujet and message:

            # Enregistrer le message dans la base de données.
            Contact.objects.create(
                nom=nom,
                email=email,
                sujet=sujet,
                message=message
            )

            # Afficher une confirmation.
            messages.success(
                request,
                "Votre message a été envoyé avec succès !"
            )

        else:
            # Signaler les champs manquants.
            messages.error(
                request,
                "Veuillez remplir tous les champs du formulaire."
            )

        # Revenir à la section Contact de la page d'accueil.
        return redirect("/#contact")

    # Rediriger si quelqu'un accède directement à cette vue en GET.
    return redirect("/#contact")


@staff_member_required
def statistiques_dashboard(request):
    """Afficher les statistiques générales de GestionStagesEmploi."""

    statistiques = {
        # Statistiques des étudiants.
        'total_etudiants': Etudiant.objects.count(),

        # Statistiques des entreprises.
        'total_entreprises': Entreprise.objects.count(),

        # Statistiques des offres.
        'total_offres': Offre.objects.count(),
        'offres_ouvertes': Offre.objects.filter(
            statut='ouverte'
        ).count(),

        # Statistiques des messages.
        'total_messages': Contact.objects.count(),
        'messages_traites': Contact.objects.filter(
            traite=True
        ).count(),
        'messages_en_attente': Contact.objects.filter(
            traite=False
        ).count(),

        # Statistiques des candidatures.
        'total_candidatures': Candidature.objects.count(),
        'candidatures_soumises': Candidature.objects.filter(
            statut='soumise'
        ).count(),
        'candidatures_en_etude': Candidature.objects.filter(
            statut='en_etude'
        ).count(),
        'candidatures_acceptees': Candidature.objects.filter(
            statut='acceptee'
        ).count(),
        'candidatures_refusees': Candidature.objects.filter(
            statut='refusee'
        ).count(),

        # Notifications non lues des étudiants.
        'notifications_non_lues': Notification.objects.filter(
            lue=False
        ).count(),
    }

    return render(
        request,
        'admin/statistiques.html',
        {'statistiques': statistiques}
    )

@staff_member_required
def gestion_etudiants(request):
    etudiants = Etudiant.objects.select_related('utilisateur')

    recherche = request.GET.get('q', '').strip()

    if recherche:
        etudiants = etudiants.filter(
            models.Q(utilisateur__username__icontains=recherche)
            | models.Q(utilisateur__email__icontains=recherche)
            | models.Q(formation__icontains=recherche)
            | models.Q(niveau__icontains=recherche)
            | models.Q(etablissement__icontains=recherche)
        )

    etudiants = etudiants.order_by('utilisateur__username')

    return render(
        request,
        'dashboard/etudiants/liste.html',
        {'etudiants': etudiants}
    )

@staff_member_required
def detail_etudiant(request, etudiant_id):
    etudiant = get_object_or_404(
    Etudiant.objects.select_related('utilisateur'),
    id=etudiant_id
    )

    return render(
        request,
        'dashboard/etudiants/detail.html',
        {'etudiant': etudiant}
    )

@staff_member_required
def modifier_etudiant(request, etudiant_id):
    etudiant = get_object_or_404(
    Etudiant.objects.select_related('utilisateur'),
    id=etudiant_id
    )

    if request.method == 'POST':
        formation = request.POST.get('formation', '').strip()
        niveau = request.POST.get('niveau', '').strip()
        etablissement = request.POST.get('etablissement', '').strip()

        if formation and niveau and etablissement:
            etudiant.formation = formation
            etudiant.niveau = niveau
            etudiant.etablissement = etablissement

            etudiant.save(update_fields=[
                'formation',
                'niveau',
                'etablissement'
            ])

            messages.success(
                request,
                "Les informations de l'étudiant ont été modifiées."
            )
            return redirect('gestion_etudiants')

        messages.error(
            request,
            "Veuillez remplir tous les champs."
        )

    return render(
        request,
        'dashboard/etudiants/modifier.html',
        {'etudiant': etudiant}
    )

@staff_member_required
def supprimer_etudiant(request, etudiant_id):
    etudiant = get_object_or_404(Etudiant, id=etudiant_id)

    if request.method == 'POST':
        utilisateur = etudiant.utilisateur
        etudiant.delete()

        messages.success(
            request,
            "Le profil étudiant a été supprimé."
        )

        return redirect('gestion_etudiants')

    return render(
        request,
        'dashboard/etudiants/supprimer.html',
        {'etudiant': etudiant}
    )

@staff_member_required
def gestion_entreprises(request):
    recherche = request.GET.get('q', '').strip()

    entreprises = Entreprise.objects.select_related(
        'utilisateur'
    ).order_by('nom_entreprise')

    if recherche:
        entreprises = entreprises.filter(
            models.Q(nom_entreprise__icontains=recherche)
            | models.Q(secteur__icontains=recherche)
            | models.Q(adresse__icontains=recherche)
            | models.Q(telephone__icontains=recherche)
        )

    return render(
        request,
        'dashboard/entreprises/liste.html',
        {
            'entreprises': entreprises,
            'total_entreprises': Entreprise.objects.count(),
            'recherche': recherche,
        }
    )

@staff_member_required
def gestion_offres(request):
    recherche = request.GET.get('q', '').strip()

    offres = Offre.objects.select_related(
        'entreprise'
    ).order_by('-date_publication')

    if recherche:
        offres = offres.filter(
            models.Q(titre__icontains=recherche)
            | models.Q(description__icontains=recherche)
            | models.Q(lieu__icontains=recherche)
            | models.Q(entreprise__nom_entreprise__icontains=recherche)
        )

    return render(
        request,
        'dashboard/offres/liste.html',
        {
            'offres': offres,
            'total_offres': Offre.objects.count(),
            'recherche': recherche,
        }
    )

# ==========================================
# GESTION DES ENTREPRISES - ADMINISTRATION
# ==========================================

@staff_member_required
def detail_entreprise(request, entreprise_id):
    entreprise = get_object_or_404(
        Entreprise.objects.select_related('utilisateur'),
        id=entreprise_id
    )

    return render(
        request,
        'dashboard/entreprises/detail.html',
        {'entreprise': entreprise}
    )


@staff_member_required
def modifier_entreprise(request, entreprise_id):
    entreprise = get_object_or_404(
        Entreprise.objects.select_related('utilisateur'),
        id=entreprise_id
    )

    if request.method == 'POST':
        nom_entreprise = request.POST.get(
            'nom_entreprise', ''
        ).strip()
        secteur = request.POST.get('secteur', '').strip()
        adresse = request.POST.get('adresse', '').strip()
        telephone = request.POST.get('telephone', '').strip()

        if nom_entreprise and secteur and adresse:
            entreprise.nom_entreprise = nom_entreprise
            entreprise.secteur = secteur
            entreprise.adresse = adresse
            entreprise.telephone = telephone

            entreprise.save(update_fields=[
                'nom_entreprise',
                'secteur',
                'adresse',
                'telephone'
            ])

            messages.success(
                request,
                "Les informations de l'entreprise ont été modifiées."
            )

            return redirect('gestion_entreprises')

        messages.error(
            request,
            "Veuillez renseigner le nom, le secteur et l'adresse."
        )

    return render(
        request,
        'dashboard/entreprises/modifier.html',
        {'entreprise': entreprise}
    )


@staff_member_required
def supprimer_entreprise(request, entreprise_id):
    entreprise = get_object_or_404(
        Entreprise.objects.select_related('utilisateur'),
        id=entreprise_id
    )

    if request.method == 'POST':
        entreprise.delete()

        messages.success(
            request,
            "Le profil de l'entreprise a été supprimé."
        )

        return redirect('gestion_entreprises')

    return render(
        request,
        'dashboard/entreprises/supprimer.html',
        {'entreprise': entreprise}
    )


# ==========================================
# GESTION DES MESSAGES DE CONTACT
# ==========================================

@staff_member_required
def gestion_contacts(request):
    """Afficher les messages reçus depuis le formulaire de contact."""

    recherche = request.GET.get('q', '').strip()
    statut = request.GET.get('statut', '').strip()

    contacts = Contact.objects.all()

    # Recherche par nom, email, sujet ou contenu.
    if recherche:
        contacts = contacts.filter(
            models.Q(nom__icontains=recherche)
            | models.Q(email__icontains=recherche)
            | models.Q(sujet__icontains=recherche)
            | models.Q(message__icontains=recherche)
        )

    # Filtrer les messages selon leur état de traitement.
    if statut == 'traites':
        contacts = contacts.filter(traite=True)
    elif statut == 'en_attente':
        contacts = contacts.filter(traite=False)

    contexte = {
        'contacts': contacts,
        'recherche': recherche,
        'statut': statut,
        'total_contacts': Contact.objects.count(),
        'contacts_traites': Contact.objects.filter(traite=True).count(),
        'contacts_en_attente': Contact.objects.filter(traite=False).count(),
    }

    return render(
        request,
        'dashboard/contacts/liste.html',
        contexte
    )


# ==========================================
# DÉTAILS D'UN MESSAGE DE CONTACT
# ==========================================

@staff_member_required
def detail_contact(request, contact_id):
    """Afficher le contenu complet d'un message de contact."""

    contact = get_object_or_404(Contact, id=contact_id)

    return render(
        request,
        'dashboard/contacts/detail.html',
        {'contact': contact}
    )

# ==========================================
# MARQUER UN MESSAGE COMME TRAITÉ
# ==========================================

@staff_member_required
def traiter_contact(request, contact_id):
    """Marquer un message de contact comme traité."""

    contact = get_object_or_404(Contact, id=contact_id)

    if request.method == 'POST':
        contact.traite = True
        contact.save(update_fields=['traite'])
        messages.success(request, "Le message a été marqué comme traité.")
    else:
        messages.error(request, "Action non autorisée.")

    return redirect('gestion_contacts')


# Page permettant de choisir le type de compte à créer.
def choix_inscription(request):
    return render(
        request,
        "registration/choix_inscription.html"
    )
