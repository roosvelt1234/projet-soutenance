from django.urls import path
from . import views

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('connexion/', views.vue_connexion, name='connexion'),
    path('deconnexion/', views.vue_deconnexion, name='deconnexion'),
    
    # Gestion des utilisateurs
    path('utilisateurs/', views.gestion_utilisateurs, name='gestion_utilisateurs'),
    path('utilisateurs/modifier/<int:id>/', views.modifier_utilisateur, name='modifier_utilisateur'),
    path('utilisateurs/changer-statut/<int:id>/', views.changer_statut_utilisateur, name='changer_statut_utilisateur'),
    path('utilisateurs/supprimer/<int:id>/', views.supprimer_utilisateur, name='supprimer_utilisateur'),
    
    # Profil
    path('profil/', views.profil_personnel, name='profil_personnel'),
    path('profil/modifier-mot-de-passe/', views.modifier_mot_de_passe, name='modifier_mot_de_passe'),
    path('changement-mot-de-passe/', views.changement_mot_de_passe, name='changement_mot_de_passe'),
]