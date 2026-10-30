from django.contrib import admin
from .models import Offre


@admin.register(Offre)
class OffreAdmin(admin.ModelAdmin):
    list_display = (
        'titre',
        'type_offre',
        'lieu',
        'date_publication',
        'date_limite',
        'statut',
        'entreprise',
    )

    list_filter = ('type_offre', 'statut', 'lieu')

    search_fields = ('titre', 'description', 'lieu')

    ordering = ('-date_publication',)