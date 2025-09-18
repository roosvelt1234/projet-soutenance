from django.contrib import admin
from django.http import HttpResponseRedirect
from django.urls import path
from django.shortcuts import render
from django.contrib import messages
from .models import ModeleIA, PredictionAdequation, AuditModeleIA
from .ia.recommandation import SystemeRecommandationIA

@admin.register(ModeleIA)
class ModeleIAAdmin(admin.ModelAdmin):
    list_display = ['nom', 'version', 'precision', 'date_entrainement', 'est_actif', 'nombre_donnees_entrainement']
    list_filter = ['est_actif', 'date_entrainement']
    readonly_fields = ['date_entrainement', 'date_mise_a_jour']
    actions = ['entrainer_modele', 'desactiver_modeles']
    
    def entrainer_modele(self, request, queryset):
        """Action pour entraîner les modèles sélectionnés"""
        ia = SystemeRecommandationIA()
        succes = ia.entrainer_modele()
        
        if succes:
            self.message_user(request, "Modèle IA entraîné avec succès!")
        else:
            self.message_user(request, "Erreur lors de l'entraînement du modèle", level=messages.ERROR)
    
    def desactiver_modeles(self, request, queryset):
        """Désactive les modèles sélectionnés"""
        queryset.update(est_actif=False)
        self.message_user(request, f"{queryset.count()} modèles désactivés")
    
    entrainer_modele.short_description = "Entraîner les modèles sélectionnés"
    desactiver_modeles.short_description = "Désactiver les modèles sélectionnés"

@admin.register(PredictionAdequation)
class PredictionAdequationAdmin(admin.ModelAdmin):
    list_display = ['utilisateur', 'poste', 'score_ia', 'score_traditionnel', 'date_prediction']
    list_filter = ['date_prediction', 'modele_utilise']
    readonly_fields = ['date_prediction']
    search_fields = ['utilisateur__username', 'poste__titre']
    
    def has_add_permission(self, request):
        return False  # Les prédictions sont créées automatiquement

@admin.register(AuditModeleIA)
class AuditModeleIAAdmin(admin.ModelAdmin):
    list_display = ['modele', 'type_audit', 'date_audit', 'est_conforme', 'auditeur']
    list_filter = ['type_audit', 'est_conforme', 'date_audit']
    readonly_fields = ['date_audit']
    
    def save_model(self, request, obj, form, change):
        if not change:  # Only on create
            obj.auditeur = request.user
        super().save_model(request, obj, form, change)

# Ajout d'une vue custom pour l'admin
admin.site.index_template = 'admin/custom_index.html'