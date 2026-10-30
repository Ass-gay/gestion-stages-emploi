# Importer la fonction permettant de définir les routes.
from django.urls import path

# Importer les vues de l'application candidatures.
from . import views


# Définir les URL de l'application candidatures.
urlpatterns = [
    # Afficher le formulaire permettant de postuler à une offre.
    path(
        'postuler/<int:offre_id>/',
        views.postuler,
        name='postuler'
    ),

    # Afficher les candidatures de l'étudiant connecté.
    path(
        'mes-candidatures/',
        views.mes_candidatures,
        name='mes_candidatures'
    ),

    # Afficher les candidatures reçues par l'entreprise connectée.
    path(
        'candidatures-recues/',
        views.candidatures_recues,
        name='candidatures_recues'
    ),

    # Afficher l’URL de modification du statut
    path(
        'modifier-statut/<int:candidature_id>/',
        views.modifier_statut_candidature,
        name='modifier_statut_candidature'
    ),

    # Afficher l’URL de notification
    path(
        'mes-notifications/',
        views.mes_notifications,
        name='mes_notifications'
    ),

    # Marque l’URL de notification
    path(
        'notification/<int:notification_id>/lue/',
        views.marquer_notification_lue,
        name='marquer_notification_lue'
    ),

        # Gestion administrative des candidatures.
    path(
        'gestion/',
        views.gestion_candidatures_admin,
        name='gestion_candidatures_admin'
    ),

    # Modifier le statut d'une candidature depuis le dashboard.
    path(
        'gestion/<int:candidature_id>/statut/',
        views.changer_statut_candidature_admin,
        name='changer_statut_candidature_admin'
    ),

    # Afficher les détails d'une candidature dans le dashboard.
    path(
        'gestion/<int:candidature_id>/',
        views.detail_candidature_admin,
        name='detail_candidature_admin'
    ),
]