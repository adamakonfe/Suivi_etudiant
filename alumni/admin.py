from django.contrib import admin
from .models import Filiere, Diplome, Ancien, Experience, Evenement

@admin.register(Filiere)
class FiliereAdmin(admin.ModelAdmin):
    list_display = ('nom', 'description')
    search_fields = ('nom',)

@admin.register(Diplome)
class DiplomeAdmin(admin.ModelAdmin):
    list_display = ('nom', 'niveau', 'filiere')
    list_filter = ('niveau', 'filiere')
    search_fields = ('nom',)

@admin.register(Ancien)
class AncienAdmin(admin.ModelAdmin):
    list_display = ('nom', 'prenom', 'email', 'diplome', 'annee_obtention', 'statut_actuel')
    list_filter = ('diplome', 'annee_obtention', 'statut_actuel')
    search_fields = ('nom', 'prenom', 'email')
    fieldsets = (
        ('Informations personnelles', {
            'fields': ('nom', 'prenom', 'sexe', 'date_naissance', 'email', 'telephone', 'adresse')
        }),
        ('Formation', {
            'fields': ('diplome', 'annee_obtention')
        }),
        ('Situation professionnelle', {
            'fields': ('statut_actuel', 'entreprise_actuelle', 'poste_actuel')
        }),
    )

@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ('ancien', 'entreprise', 'poste', 'date_debut', 'date_fin', 'est_actuel')
    list_filter = ('est_actuel',)
    search_fields = ('entreprise', 'poste')

@admin.register(Evenement)
class EvenementAdmin(admin.ModelAdmin):
    list_display = ('titre', 'date', 'lieu', 'date_publication', 'publie_par')
    list_filter = ('date', 'date_publication')
    search_fields = ('titre', 'description', 'lieu')
    date_hierarchy = 'date'
    fieldsets = (
        ('Informations sur l\'événement', {
            'fields': ('titre', 'description', 'date', 'lieu', 'image')
        }),
        ('Publication', {
            'fields': ('publie_par',)
        }),
    )