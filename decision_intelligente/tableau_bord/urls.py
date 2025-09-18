from django.urls import path
from . import views
from . import views_superviseur  
from . import views_gestionnaire  

urlpatterns = [
    path('tableau-bord/redirection/', views.redirection_tableau_bord, name='redirection_tableau_bord'),
    path('tableau-bord/personnel/', views.tableau_bord_personnel, name='tableau_bord_personnel'),
    path('tableau-bord/admin-technique/', views.tableau_bord_admin_technique, name='tableau_bord_admin_technique'),
    path('tableau-bord/superviseur/', views.tableau_bord_superviseur, name='tableau_bord_superviseur'),
    path('tableau-bord/gestionnaire/', views.tableau_bord_gestionnaire, name='tableau_bord_gestionnaire'),
    
    # URLs pour le superviseur
    path('superviseur/calcul-adequation/', views_superviseur.calcul_adequation_view, name='calcul_adequation'),
    path('superviseur/validation-operations/', views_superviseur.validation_operations_view, name='validation_operations'),
    path('superviseur/statistiques/', views_superviseur.statistiques_view, name='statistiques'),
    path('superviseur/rapports/', views_superviseur.rapports_view, name='rapports'),
    
    # URLs pour les rapports
    path('superviseur/rapports/personnel/<str:format_type>/', views_superviseur.generer_rapport_personnel, name='rapport_personnel'),
    path('superviseur/rapports/postes/<str:format_type>/', views_superviseur.generer_rapport_postes, name='rapport_postes'),
    path('superviseur/rapports/adequation/<str:format_type>/', views_superviseur.generer_rapport_adequation, name='rapport_adequation'),
    path('superviseur/rapports/complet/<str:format_type>/', views_superviseur.generer_rapport_complet, name='rapport_complet'),
    path('superviseur/gestion-equipes/', views_superviseur.gestion_equipes_view, name='gestion_equipes'),
    
    # URLs pour les paramètres du superviseur
    path('superviseur/parametres/', views_superviseur.parametres_superviseur, name='parametres_superviseur'),
    path('api/toggle-notifications/', views_superviseur.toggle_notifications_api, name='toggle_notifications_api'),
    path('superviseur/parametres/export-data/', views_superviseur.export_data, name='export_data'),
    path('superviseur/parametres/delete-account/', views_superviseur.delete_account, name='delete_account'),
    path('adequation-ia/<int:utilisateur_id>/<int:poste_id>/', views_superviseur.calculer_adequation_superviseur, name='calculer_adequation_ia'),
    path('superviseur/statistiques/', views_superviseur.statistiques_view, name='statistiques'),
    path('superviseur/historique/', views_superviseur.historique_activites, name='historique_activites'),
    path('superviseur/parametres/export-data/', views_superviseur.export_data, name='export_data'),
    path('superviseur/ia/', views_superviseur.interface_ia, name='interface_ia'),
    
    path('tableau-bord/personnel/modifier-mot-de-passe/', views.modifier_mot_de_passe_personnel, name='modifier_mot_de_passe_personnel'),
    path('recommandations/poste/<int:poste_id>/', views_superviseur.recommandations_poste, name='recommandations_poste'),
    path('recommandations/utilisateur/<int:utilisateur_id>/', views_superviseur.recommandations_utilisateur, name='recommandations_utilisateur'),

    # URLs pour le gestionnaire
    path('gestionnaire/utilisateurs/', views_gestionnaire.gestion_utilisateurs, name='gestion_utilisateurs_gestionnaire'),
    path('gestionnaire/postes/', views_gestionnaire.gestion_postes, name='gestion_postes_gestionnaire'),
    path('gestionnaire/operations/', views_gestionnaire.historique_operations, name='historique_operations_gestionnaire'),
    path('gestionnaire/profil/', views_gestionnaire.profil_gestionnaire, name='profil_gestionnaire'),
    path('gestionnaire/operation/<int:operation_id>/', views_gestionnaire.detail_operation, name='detail_operation_gestionnaire'),
    path('gestionnaire/utilisateurs/', views_gestionnaire.gestion_utilisateurs, name='gestion_utilisateurs_gestionnaire'),
    path('gestionnaire/postes/', views_gestionnaire.gestion_postes, name='gestion_postes_gestionnaire'),
    path('gestionnaire/operations/', views_gestionnaire.historique_operations, name='historique_operations_gestionnaire'),
    path('gestionnaire/profil/', views_gestionnaire.profil_gestionnaire, name='profil_gestionnaire'),
    path('gestionnaire/operation/<int:operation_id>/', views_gestionnaire.detail_operation, name='detail_operation_gestionnaire'),
    path('gestionnaire/utilisateur/modifier/<int:utilisateur_id>/', views_gestionnaire.modifier_utilisateur, name='modifier_utilisateur_gestionnaire'),
    path('gestionnaire/utilisateur/supprimer/<int:utilisateur_id>/', views_gestionnaire.supprimer_utilisateur, name='supprimer_utilisateur_gestionnaire'),
    path('api/gestionnaire/stats/', views_gestionnaire.stats_gestionnaire_api, name='stats_gestionnaire_api'),
    path('postes/supprimer/<int:poste_id>/', views_gestionnaire.supprimer_poste, name='supprimer_poste_gestionnaire'),
    path('postes/', views_gestionnaire.gestion_postes, name='gestion_postes'),
    path('postes/', views_gestionnaire.gestion_postes, name='gestion_postes'),
    path('postes/supprimer/<int:poste_id>/', views_gestionnaire.supprimer_poste, name='supprimer_poste_gestionnaire'),
    path('postes/modifier/<int:poste_id>/', views_gestionnaire.modifier_poste, name='modifier_poste_gestionnaire'),
    
    
    
]