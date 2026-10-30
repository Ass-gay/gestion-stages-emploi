# Importer render pour afficher une page HTML.
# Importer redirect pour rediriger l'utilisateur après une action.
from django.shortcuts import render, redirect, get_object_or_404
# Importer login_required pour obliger l'utilisateur à se connecter.
from django.contrib.auth.decorators import login_required

# Importer messages pour afficher des messages de confirmation ou d'erreur.
from django.contrib import messages

# Importer le modèle Offre.
from .models import Offre

# Importer le formulaire de création d'une offre.
from .forms import OffreForm

# Afficher les détails d'une offre depuis le tableau de bord.
from django.contrib.admin.views.decorators import staff_member_required


# Afficher la liste publique des offres ouvertes.
def liste_offres(request):
    offres = Offre.objects.filter(
        statut="ouverte"
    ).order_by("-date_publication")

    return render(
        request,
        "offres/liste.html",
        {"offres": offres}
    )


# Afficher les détails publics d'une offre.
def detail_offre(request, offre_id):
    offre = get_object_or_404(
        Offre,
        id=offre_id,
        statut="ouverte"
    )

    return render(
        request,
        "offres/detail.html",
        {
            "offre": offre,
        }
    )

# Permettre à une entreprise connectée de publier une offre.
@login_required
def creer_offre(request):

    # Vérifier que l'utilisateur possède un profil entreprise.
    if not hasattr(request.user, "profil_entreprise"):
        # Informer l'utilisateur qu'il ne peut pas publier d'offre.
        messages.error(
            request,
            "Seules les entreprises peuvent publier des offres."
        )

        # Rediriger vers la liste des offres.
        return redirect("liste_offres")

    # Traiter les données envoyées lorsque le formulaire est soumis.
    if request.method == "POST":

        # Vérifier les données saisies par l'entreprise.
        formulaire = OffreForm(request.POST)

        # Enregistrer l'offre uniquement si les données sont valides.
        if formulaire.is_valid():

            # Préparer l'offre sans l'enregistrer immédiatement.
            offre = formulaire.save(commit=False)

            # Associer automatiquement l'offre à l'entreprise connectée.
            offre.entreprise = request.user.profil_entreprise

            # Enregistrer l'offre dans la base de données.
            offre.save()

            # Afficher un message de confirmation.
            messages.success(
                request,
                "Votre offre a été publiée avec succès."
            )

            return redirect("liste_offres")

    else:
        # Afficher un formulaire vide lors du premier accès.
        formulaire = OffreForm()

    return render(
        request,
        "offres/creer.html",
        {"formulaire": formulaire}
    )

    # Permettre à une entreprise de consulter ses propres offres.
@login_required
def mes_offres(request):

    # Vérifier que l'utilisateur possède un profil entreprise.
    if not hasattr(request.user, "profil_entreprise"):

        # Informer l'utilisateur qu'il ne possède pas de profil entreprise.
        messages.error(
            request,
            "Cette page est réservée aux entreprises."
        )

        # Rediriger vers la liste publique des offres.
        return redirect("liste_offres")

    # Récupérer uniquement les offres de l'entreprise connectée.
    offres = Offre.objects.filter(
        entreprise=request.user.profil_entreprise
    ).order_by("-date_publication")

    return render(
        request,
        "offres/mes_offres.html",
        {"offres": offres}
    )

    # Permettre à une entreprise de modifier l'une de ses offres.
@login_required
def modifier_offre(request, offre_id):

    # Vérifier que l'utilisateur possède un profil entreprise.
    if not hasattr(request.user, "profil_entreprise"):
        # Informer l'utilisateur que l'accès est interdit.
        messages.error(
            request,
            "Seules les entreprises peuvent modifier des offres."
        )

        return redirect("liste_offres")

    # Rechercher uniquement une offre appartenant à l'entreprise connectée.
    # get_object_or_404 renvoie une erreur 404 si l'offre n'existe pas
    # ou si elle appartient à une autre entreprise.
    from django.shortcuts import get_object_or_404

    offre = get_object_or_404(
        Offre,
        id=offre_id,
        entreprise=request.user.profil_entreprise
    )

    # Si le formulaire est soumis, traiter les données envoyées.
    if request.method == "POST":

        # Charger les données envoyées dans le formulaire existant.
        # instance=offre permet de modifier l'offre sans en créer une autre.
        formulaire = OffreForm(request.POST, instance=offre)

        # Vérifier les données saisies.
        if formulaire.is_valid():

            # Enregistrer les modifications de l'offre.
            formulaire.save()

            # Afficher un message de confirmation.
            messages.success(
                request,
                "Votre offre a été modifiée avec succès."
            )

            return redirect("mes_offres")

    else:
        # Préremplir le formulaire avec les informations existantes.
        formulaire = OffreForm(instance=offre)

    return render(
        request,
        "offres/modifier.html",
        {
            "formulaire": formulaire,
            "offre": offre
        }
    )

    # Cette vue permet à une entreprise de supprimer l'une de ses offres.
@login_required
def supprimer_offre(request, offre_id):

    # Vérifier que l'utilisateur possède un profil d'entreprise.
    if not hasattr(request.user, "profil_entreprise"):
        messages.error(
            request,
            "Seules les entreprises peuvent supprimer des offres."
        )
        return redirect("liste_offres")

    # Récupérer uniquement une offre appartenant à cette entreprise.
    offre = get_object_or_404(
        Offre,
        id=offre_id,
        entreprise=request.user.profil_entreprise
    )

    # Supprimer l'offre uniquement après une confirmation par formulaire POST.
    if request.method == "POST":
        offre.delete()

        # Afficher un message de confirmation après la suppression.
        messages.success(
            request,
            "Votre offre a été supprimée avec succès."
        )
        return redirect("mes_offres")

    return render(
        request,
        "offres/supprimer.html",
        {"offre": offre}
    )


@staff_member_required
def detail_offre_admin(request, offre_id):
    offre = get_object_or_404(Offre, id=offre_id)

    return render(
        request,
        'dashboard/offres/detail.html',
        {
            'offre': offre,
        }
    )

@staff_member_required
def modifier_offre_admin(request, offre_id):
    offre = get_object_or_404(Offre, id=offre_id)

    if request.method == "POST":
        formulaire = OffreForm(request.POST, instance=offre)

        if formulaire.is_valid():
            formulaire.save()

            messages.success(
                request,
                "L'offre a été modifiée avec succès."
            )

            return redirect("gestion_offres")

    else:
        formulaire = OffreForm(instance=offre)

    return render(
        request,
        "dashboard/offres/modifier.html",
        {
            "formulaire": formulaire,
            "offre": offre,
        }
    )

@staff_member_required
def supprimer_offre_admin(request, offre_id):
    offre = get_object_or_404(Offre, id=offre_id)

    if request.method == "POST":
        offre.delete()

        messages.success(
            request,
            "L'offre a été supprimée avec succès."
        )

        return redirect("gestion_offres")

    return render(
        request,
        "dashboard/offres/supprimer.html",
        {
            "offre": offre,
        }
    )

@staff_member_required
def changer_statut_offre(request, offre_id):
    if request.method != "POST":
        return redirect("gestion_offres")

    offre = get_object_or_404(Offre, id=offre_id)

    if offre.statut == "ouverte":
        offre.statut = "fermee"
        message = "L'offre a été fermée."
    else:
        offre.statut = "ouverte"
        message = "L'offre a été ouverte."

    offre.save(update_fields=["statut"])

    messages.success(request, message)

    return redirect("gestion_offres")