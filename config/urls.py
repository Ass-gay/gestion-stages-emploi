
# Importer les routes de l'administration Django.
from django.contrib import admin

# Redirect
from django.shortcuts import redirect

# Importer les outils de création des URL.
from django.urls import path

# Importer les vues de l'application comptes.
from comptes.views import (
    espace_prive,
    accueil,
    inscription,
    inscription_etudiant,
    inscription_entreprise,
    choix_inscription,
    contact,
    statistiques_dashboard,
    gestion_etudiants,
    detail_etudiant,
    modifier_etudiant,
    supprimer_etudiant,
    gestion_entreprises,
    detail_entreprise,
    modifier_entreprise,
    supprimer_entreprise,
    gestion_offres,
    gestion_contacts,
    detail_contact,
    traiter_contact,
)

# Importer les vue d'oofre
from offres.views import (
    detail_offre_admin,
    modifier_offre_admin,
    supprimer_offre_admin,
    changer_statut_offre,
)
# Importer la vue qui teste la permission d'ajouter une offre.
from comptes.views import tester_permission_ajout

# Importer la vue de connexion intégrée à Django.
from django.contrib.auth import views as auth_views

# Importer include pour connecter les routes d'une autre application.
from django.urls import include

# Redirect
def rediriger_admin_vers_statistiques(request):
    """Rediriger l'accueil de l'administration vers le tableau de bord."""

    return redirect('statistiques_dashboard')


# Définir les URL accessibles dans le projet.
urlpatterns = [
    # Tableau de bord personnalisé.
    path(
        'admin/statistiques/',
        statistiques_dashboard,
        name='statistiques_dashboard'
    ),

    # Accueil de l'administration : redirection vers les statistiques.
    path(
        'admin/',
        rediriger_admin_vers_statistiques,
        name='admin_accueil'
    ),

    # Administration Django standard.
    path('administration/', admin.site.urls),

    # gestion Des Etudiants
    path(
    'gestion/etudiants/',
    gestion_etudiants,
    name='gestion_etudiants'
    ),

    path(
        'gestion/etudiants/<int:etudiant_id>/',
        detail_etudiant,
        name='detail_etudiant'
    ),

    path(
        'gestion/etudiants/<int:etudiant_id>/modifier/',
        modifier_etudiant,
        name='modifier_etudiant'
    ),
    
    path(
        'gestion/etudiants/<int:etudiant_id>/supprimer/',
        supprimer_etudiant,
        name='supprimer_etudiant'
    ),

    # Gestion Des Entreprise
    path(
    'gestion/entreprises/',
        gestion_entreprises,
        name='gestion_entreprises'
    ),

    path(
    'gestion/entreprises/<int:entreprise_id>/',
    detail_entreprise,
    name='detail_entreprise'
    ),

    path(
        'gestion/entreprises/<int:entreprise_id>/modifier/',
        modifier_entreprise,
        name='modifier_entreprise'
    ),

    path(
        'gestion/entreprises/<int:entreprise_id>/supprimer/',
        supprimer_entreprise,
        name='supprimer_entreprise'
    ),

    # Gestion des Offres
    path(
        'gestion/offres/',
        gestion_offres,
        name='gestion_offres'
    ),

        # Afficher les détails d'une offre.
    path(
        'gestion/offres/<int:offre_id>/',
        detail_offre_admin,
        name='detail_offre_admin'
    ),

    # Modifier une offre.
    path(
        'gestion/offres/<int:offre_id>/modifier/',
        modifier_offre_admin,
        name='modifier_offre_admin'
    ),

    # Supprimer une offre.
    path(
        'gestion/offres/<int:offre_id>/supprimer/',
        supprimer_offre_admin,
        name='supprimer_offre_admin'
    ),

    path(
        'gestion/offres/<int:offre_id>/statut/',
        changer_statut_offre,
        name='changer_statut_offre'
    ),

    # Gestion des contacts
    path(
        'gestion/contacts/',
        gestion_contacts,
        name='gestion_contacts'
    ),

    path(
        'gestion/contacts/<int:contact_id>/',
        detail_contact,
        name='detail_contact'
    ),

    path(
        'gestion/contacts/<int:contact_id>/traiter/',
        traiter_contact,
        name='traiter_contact'
    ),
   
    # Page d'accueil.
    path('', accueil, name='accueil'),

    # Formulaire de contact.
    path('contact/', contact, name='contact'),

    # Espace privé.
    path('espace-prive/', espace_prive, name='espace_prive'),

    # Test des permissions.
    path(
        'tester-permission/',
        tester_permission_ajout,
        name='tester_permission_ajout'
    ),

    # Connexion.
    path(
        'connexion/',
        auth_views.LoginView.as_view(
            template_name='registration/login.html'
        ),
        name='connexion'
    ),

    # Inscription.
    path('inscription/', inscription, name='inscription'),

    path(
        "inscription/choix/",
        choix_inscription,
        name="choix_inscription",
    ),

    path(
        "inscription/etudiant/",
        inscription_etudiant,
        name="inscription_etudiant",
    ),


    path(
        "inscription/entreprise/",
        inscription_entreprise,
        name="inscription_entreprise",
    ),

    # Déconnexion.
    path(
        'deconnexion/',
        auth_views.LogoutView.as_view(),
        name='deconnexion'
    ),

    # Routes de l'application offres.
    path('offres/', include('offres.urls')),

    # Routes de l'application candidatures.
    path('candidatures/', include('candidatures.urls')),

    
]