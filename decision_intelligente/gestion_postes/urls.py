from django.urls import path
from . import views

urlpatterns = [
    path('gestion-postes/', views.gestion_postes, name='gestion_postes'),
    path('modifier-poste/<int:id>/', views.modifier_poste, name='modifier_poste'),
    path('changer-statut-poste/<int:id>/', views.changer_statut_poste, name='changer_statut_poste'),
    path('supprimer-poste/<int:id>/', views.supprimer_poste, name='supprimer_poste'),
]