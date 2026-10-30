from django.contrib import admin
from .models import Etudiant, Entreprise, Contact


@admin.register(Etudiant)
class EtudiantAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'formation', 'niveau', 'etablissement')
    search_fields = ('utilisateur__username', 'formation', 'etablissement')
    list_filter = ('formation', 'niveau')


@admin.register(Entreprise)
class EntrepriseAdmin(admin.ModelAdmin):
    list_display = ('nom_entreprise', 'secteur', 'adresse', 'telephone')
    search_fields = ('nom_entreprise', 'secteur', 'adresse')
    list_filter = ('secteur',)


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('nom', 'email', 'sujet', 'date_envoi', 'traite')
    list_filter = ('traite', 'date_envoi')
    search_fields = ('nom', 'email', 'sujet', 'message')
    list_editable = ('traite',)
    readonly_fields = ('date_envoi',)
    ordering = ('-date_envoi',)

    fieldsets = (
        ('Informations sur l’expéditeur', {
            'fields': ('nom', 'email')
        }),
        ('Détails du message', {
            'fields': ('sujet', 'message')
        }),
        ('Suivi du message', {
            'fields': ('date_envoi', 'traite')
        }),
    )