from django.urls import path
from . import views

urlpatterns = [
    # Liste des offres.
    path('', views.liste_offres, name='liste_offres'),

    path(
        '<int:offre_id>/',
        views.detail_offre,
        name='detail_offre'
    ),

    # Créer une offre.
    path('creer/', views.creer_offre, name='creer_offre'),

    # Consulter les offres de l'entreprise connectée.
    path('mes-offres/', views.mes_offres, name='mes_offres'),

    # Détails d'une offre dans le tableau de bord administrateur.
    path(
        'gestion/<int:offre_id>/',
        views.detail_offre_admin,
        name='detail_offre_admin'
    ),

    # Modifier une offre.
    path(
        'modifier/<int:offre_id>/',
        views.modifier_offre,
        name='modifier_offre'
    ),

    # Supprimer une offre.
    path(
        'supprimer/<int:offre_id>/',
        views.supprimer_offre,
        name='supprimer_offre'
    ),
]
