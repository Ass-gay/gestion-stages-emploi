# Importer les outils nécessaires pour gérer les pages.
from django.shortcuts import render, redirect, get_object_or_404

# Importer le décorateur qui protège les pages privées.
from django.contrib.auth.decorators import login_required

# Importer les messages de confirmation et d'erreur.
from django.contrib import messages

# Importer le modèle Offre.
from offres.models import Offre

# Importer le modèle Candidature.
from .models import Candidature, Notification

# Importer le formulaire de candidature.
from .forms import CandidatureForm

# Admin Candature
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Q
from django.db import transaction

def transition_statut_autorisee(ancien_statut, nouveau_statut):
    """Vérifier si le changement de statut d'une candidature est autorisé."""

    transitions_autorisees = {
        'soumise': ['en_etude'],
        'en_etude': ['acceptee', 'refusee'],
        'acceptee': [],
        'refusee': [],
    }

    return nouveau_statut in transitions_autorisees.get(
        ancien_statut,
        []
    )

# Permettre à un étudiant connecté de postuler à une offre.
@login_required
def postuler(request, offre_id):

    # Vérifier que l'utilisateur possède un profil étudiant.
    if not hasattr(request.user, 'profil_etudiant'):
        messages.error(
            request,
            "Seuls les étudiants peuvent postuler aux offres."
        )
        return redirect('liste_offres')

    # Récupérer l'offre demandée ou afficher une erreur 404.
    offre = get_object_or_404(Offre, id=offre_id)

    # Vérifier que l'offre est ouverte.
    if offre.statut != 'ouverte':
        messages.error(
            request,
            "Cette offre est fermée et n'accepte plus de candidatures."
        )
        return redirect('liste_offres')

    # Vérifier que la date limite n'est pas dépassée.
    from django.utils import timezone

    if offre.date_limite < timezone.localdate():
        messages.error(
            request,
            "La date limite de candidature est dépassée."
        )
        return redirect('liste_offres')

    # Récupérer le profil de l'étudiant connecté.
    etudiant = request.user.profil_etudiant

    # Empêcher une seconde candidature pour la même offre.
    if Candidature.objects.filter(
        etudiant=etudiant,
        offre=offre
    ).exists():
        messages.warning(
            request,
            "Vous avez déjà postulé à cette offre."
        )
        return redirect('liste_offres')

    # Traiter les données envoyées par le formulaire.
    if request.method == 'POST':
        formulaire = CandidatureForm(request.POST)

        # Vérifier que les données saisies sont valides.
        if formulaire.is_valid():

            # Préparer la candidature sans l'enregistrer immédiatement.
            candidature = formulaire.save(commit=False)

            # Associer la candidature à l'étudiant connecté.
            candidature.etudiant = etudiant

            # Associer la candidature à l'offre sélectionnée.
            candidature.offre = offre

            # Enregistrer la candidature dans la base de données.
            candidature.save()

            # Afficher un message de confirmation.
            messages.success(
                request,
                "Votre candidature a été envoyée avec succès."
            )

            # Revenir à la liste des offres.
            return redirect('liste_offres')

    else:
        # Afficher un formulaire vide lors de la première visite.
        formulaire = CandidatureForm()

    # Afficher la page contenant le formulaire.
    return render(
        request,
        'candidatures/postuler.html',
        {
            'formulaire': formulaire,
            'offre': offre,
        }
    )

# Permettre à un étudiant de consulter ses candidatures.
@login_required
def mes_candidatures(request):

    # Vérifier que l'utilisateur possède un profil étudiant.
    if not hasattr(request.user, 'profil_etudiant'):
        messages.error(
            request,
            "Cette page est réservée aux étudiants."
        )
        return redirect('liste_offres')

    # Récupérer uniquement les candidatures de l'étudiant connecté.
    candidatures = Candidature.objects.filter(
        etudiant=request.user.profil_etudiant
    ).select_related('offre').order_by('-date_candidature')

    # Afficher la liste des candidatures.
    return render(
        request,
        'candidatures/mes_candidatures.html',
        {
            'candidatures': candidatures,
        }
    )

# Permettre à une entreprise de consulter les candidatures reçues.
@login_required
def candidatures_recues(request):

    # Vérifier que l'utilisateur possède un profil entreprise.
    if not hasattr(request.user, 'profil_entreprise'):
        messages.error(
            request,
            "Cette page est réservée aux entreprises."
        )
        return redirect('espace_prive')

    # Récupérer uniquement les candidatures concernant
    # les offres publiées par l'entreprise connectée.
    candidatures = Candidature.objects.filter(
        offre__entreprise=request.user.profil_entreprise
    ).select_related(
        'etudiant__utilisateur',
        'offre'
    ).order_by('-date_candidature')

    # Afficher la liste des candidatures reçues et modifier leur statu.
    return render(
        request,
        'candidatures/candidatures_recues.html',
        {
            'candidatures': candidatures,
            'statuts_candidature': Candidature.STATUTS_CANDIDATURE,
        }
    )

# Permettre à une entreprise de modifier le statut d'une candidature.
@login_required
def modifier_statut_candidature(request, candidature_id):

    if request.method != 'POST':
        messages.error(request, "Action non autorisée.")
        return redirect('candidatures_recues')

    if not hasattr(request.user, 'profil_entreprise'):
        messages.error(
            request,
            "Cette action est réservée aux entreprises."
        )
        return redirect('espace_prive')

    candidature = get_object_or_404(
        Candidature,
        id=candidature_id,
        offre__entreprise=request.user.profil_entreprise
    )

    nouveau_statut = request.POST.get('statut', '').strip()

    statuts_autorises = [
        choix[0] for choix in Candidature.STATUTS_CANDIDATURE
    ]

    if nouveau_statut not in statuts_autorises:
        messages.error(
            request,
            "Le statut sélectionné n'est pas valide."
        )
        return redirect('candidatures_recues')

    ancien_statut = candidature.statut

    if not transition_statut_autorisee(
        ancien_statut,
        nouveau_statut
    ):
        messages.error(
            request,
            "Ce changement de statut n'est pas autorisé. "
            "Une candidature acceptée ou refusée est définitive."
        )
        return redirect('candidatures_recues')

    candidature.statut = nouveau_statut
    candidature.save(update_fields=['statut'])

    libelles_statuts = dict(Candidature.STATUTS_CANDIDATURE)

    Notification.objects.create(
        etudiant=candidature.etudiant,
        candidature=candidature,
        titre="Mise à jour de votre candidature",
        message=(
            f"Le statut de votre candidature pour l'offre "
            f"« {candidature.offre.titre} » est maintenant : "
            f"{libelles_statuts[nouveau_statut]}."
        )
    )

    messages.success(
        request,
        "Le statut a été modifié et l'étudiant a été notifié."
    )

    return redirect('candidatures_recues')


# Permettre à un étudiant de consulter ses notifications.
@login_required
def mes_notifications(request):

    # Vérifier que l'utilisateur possède un profil étudiant.
    if not hasattr(request.user, 'profil_etudiant'):
        messages.error(
            request,
            "Cette page est réservée aux étudiants."
        )
        return redirect('espace_prive')

    # Récupérer uniquement les notifications de l'étudiant connecté.
    notifications = Notification.objects.filter(
        etudiant=request.user.profil_etudiant
    ).select_related(
        'candidature__offre'
    ).order_by('-date_creation')

    # Afficher la page des notifications.
    return render(
        request,
        'candidatures/mes_notifications.html',
        {
            'notifications': notifications,
        }
    )

# Permettre à un étudiant de marquer une notification comme lue.
@login_required
def marquer_notification_lue(request, notification_id):

    # Autoriser uniquement les requêtes POST.
    if request.method != 'POST':
        messages.error(
            request,
            "Action non autorisée."
        )
        return redirect('mes_notifications')

    # Vérifier que l'utilisateur possède un profil étudiant.
    if not hasattr(request.user, 'profil_etudiant'):
        messages.error(
            request,
            "Cette action est réservée aux étudiants."
        )
        return redirect('espace_prive')

    # Récupérer uniquement une notification appartenant
    # à l'étudiant connecté.
    notification = get_object_or_404(
        Notification,
        id=notification_id,
        etudiant=request.user.profil_etudiant
    )

    # Marquer la notification comme lue.
    if not notification.lue:
        notification.lue = True
        notification.save(update_fields=['lue'])

        messages.success(
            request,
            "Notification marquée comme lue."
        )
    else:
        messages.info(
            request,
            "Cette notification est déjà marquée comme lue."
        )

    # Revenir à la liste des notifications.
    return redirect('mes_notifications')

# ============================================================
# GESTION ADMINISTRATIVE DES CANDIDATURES
# ============================================================


@staff_member_required
def gestion_candidatures_admin(request):
    """Afficher et filtrer toutes les candidatures du dashboard."""

    candidatures = Candidature.objects.select_related(
        'etudiant__utilisateur',
        'offre__entreprise'
    ).order_by('-date_candidature')

    # Recherche par étudiant, offre ou entreprise.
    recherche = request.GET.get('q', '').strip()

    if recherche:
        candidatures = candidatures.filter(
            Q(etudiant__utilisateur__username__icontains=recherche)
            | Q(etudiant__utilisateur__first_name__icontains=recherche)
            | Q(etudiant__utilisateur__last_name__icontains=recherche)
            | Q(offre__titre__icontains=recherche)
            | Q(offre__entreprise__nom_entreprise__icontains=recherche)
        )

    # Filtrage par statut.
    statut = request.GET.get('statut', '').strip()

    statuts_autorises = [
        choix[0] for choix in Candidature.STATUTS_CANDIDATURE
    ]

    if statut in statuts_autorises:
        candidatures = candidatures.filter(statut=statut)
    else:
        statut = ''

    # Compteurs globaux.
    total_candidatures = Candidature.objects.count()
    total_soumises = Candidature.objects.filter(
        statut='soumise'
    ).count()
    total_en_etude = Candidature.objects.filter(
        statut='en_etude'
    ).count()
    total_acceptees = Candidature.objects.filter(
        statut='acceptee'
    ).count()
    total_refusees = Candidature.objects.filter(
        statut='refusee'
    ).count()

    context = {
        'candidatures': candidatures,
        'recherche': recherche,
        'statut_selectionne': statut,
        'statuts_candidature': Candidature.STATUTS_CANDIDATURE,
        'total_candidatures': total_candidatures,
        'total_soumises': total_soumises,
        'total_en_etude': total_en_etude,
        'total_acceptees': total_acceptees,
        'total_refusees': total_refusees,
    }

    return render(
        request,
        'dashboard/candidatures/liste.html',
        context
    )

@staff_member_required
def changer_statut_candidature_admin(request, candidature_id):
    """Modifier le statut d'une candidature depuis le dashboard."""

    if request.method != 'POST':
        messages.error(
            request,
            "Cette action doit être effectuée depuis le formulaire."
        )
        return redirect('gestion_candidatures_admin')

    candidature = get_object_or_404(
        Candidature.objects.select_related(
            'etudiant',
            'offre'
        ),
        id=candidature_id
    )

    nouveau_statut = request.POST.get('statut', '').strip()

    statuts_autorises = dict(Candidature.STATUTS_CANDIDATURE)

    if nouveau_statut not in statuts_autorises:
        messages.error(
            request,
            "Le statut sélectionné est invalide."
        )
        return redirect('gestion_candidatures_admin')

    ancien_statut = candidature.statut

    if not transition_statut_autorisee(
        ancien_statut,
        nouveau_statut
    ):
        messages.error(
            request,
            "Ce changement de statut n'est pas autorisé. "
            "Une candidature acceptée ou refusée est définitive."
        )
        return redirect('gestion_candidatures_admin')

    # Mettre à jour le statut et créer la notification ensemble.
    with transaction.atomic():
        candidature.statut = nouveau_statut
        candidature.save(update_fields=['statut'])

        Notification.objects.create(
            etudiant=candidature.etudiant,
            candidature=candidature,
            titre="Mise à jour de votre candidature",
            message=(
                f"Le statut de votre candidature pour l'offre "
                f"« {candidature.offre.titre} » est maintenant : "
                f"{statuts_autorises[nouveau_statut]}."
            )
        )

    messages.success(
        request,
        "Le statut a été modifié et l'étudiant a été notifié."
    )

    return redirect('gestion_candidatures_admin')
# ============================================================
# DÉTAILS D'UNE CANDIDATURE POUR L'ADMINISTRATEUR
# ============================================================

@staff_member_required
def detail_candidature_admin(request, candidature_id):
    """Afficher les informations complètes d'une candidature."""

    candidature = get_object_or_404(
        Candidature.objects.select_related(
            'etudiant__utilisateur',
            'offre__entreprise'
            
        ),
        id=candidature_id
    )

    context = {
        'candidature': candidature,
        'statuts_candidature': Candidature.STATUTS_CANDIDATURE,
    }

    return render(
        request,
        'dashboard/candidatures/detail.html',
        context
    )