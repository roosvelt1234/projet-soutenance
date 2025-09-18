# calcul_adequation/views.py
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .ia.recommandation import SystemeRecommandationIA
from .ia.matching_ia import ServiceMatchingIA
from gestion_utilisateurs.models import Utilisateur
from gestion_postes.models import Poste

@login_required
def dashboard_ia(request):
    """Tableau de bord de l'IA"""
    ia = SystemeRecommandationIA()
    service_matching = ServiceMatchingIA()
    
    # Calculer l'adéquation pour l'utilisateur connecté
    utilisateur = request.user
    postes_recommandes = service_matching.suggerer_postes_utilisateur(utilisateur.id)
    
    context = {
        'utilisateur': utilisateur,
        'postes_recommandes': postes_recommandes,
        'score_global': ia.calculer_adequation_ia(utilisateur, Poste.objects.first()) if Poste.objects.exists() else 0,
    }
    
    return render(request, 'calcul_adequation/dashboard_ia.html', context)

@login_required
def calculer_adequation_view(request, poste_id):
    """Calcule et affiche l'adéquation pour un poste spécifique"""
    ia = SystemeRecommandationIA()
    poste = get_object_or_404(Poste, id=poste_id)
    utilisateur = request.user
    
    score = ia.calculer_adequation_ia(utilisateur, poste)
    explication = ia.expliquer_decision(utilisateur, poste, score)
    
    context = {
        'poste': poste,
        'score': score,
        'explication': explication,
        'utilisateur': utilisateur,
    }
    
    return render(request, 'calcul_adequation/resultat_adequation.html', context)

@login_required
def candidats_recommandes(request, poste_id):
    """Affiche les candidats recommandés pour un poste"""
    service = ServiceMatchingIA()
    poste = get_object_or_404(Poste, id=poste_id)
    
    candidats = service.trouver_candidats_ideaux(poste.id)
    
    context = {
        'poste': poste,
        'candidats_recommandes': candidats,
        'total_candidats': len(candidats)
    }
    
    return render(request, 'calcul_adequation/candidats_recommandes.html', context)