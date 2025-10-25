from django.urls import path
from . import views

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('anciens/', views.liste_anciens, name='liste_anciens'),
    path('anciens/<int:ancien_id>/', views.detail_ancien, name='detail_ancien'),
    path('anciens/ajouter/', views.ajouter_ancien, name='ajouter_ancien'),
    path('anciens/<int:ancien_id>/modifier/', views.modifier_ancien, name='modifier_ancien'),
    path('anciens/<int:ancien_id>/ajouter-experience/', views.ajouter_experience, name='ajouter_experience'),
    path('anciens/telecharger/', views.telecharger_liste_etudiants, name='telecharger_liste_etudiants'),
    
    # Événements
    path('evenements/publier/', views.publier_evenement, name='publier_evenement'),
    
    # Authentification
    path('connexion/', views.connexion, name='connexion'),
    path('deconnexion/', views.deconnexion, name='deconnexion'),
    
    # Profil
    path('mon-profil/', views.mon_profil, name='mon_profil'),
    path('completer-profil/', views.completer_profil, name='completer_profil'),
    path('modifier-photo/', views.modifier_photo, name='modifier_photo'),
]