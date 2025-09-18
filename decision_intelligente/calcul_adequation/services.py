from datetime import datetime, timedelta
from django.db.models import Count, Avg, Q
from django.contrib.auth import get_user_model
from gestion_postes.models import Poste, Candidature

Utilisateur = get_user_model()

class ServiceIntelligenceArtificielle:
    """Services avancés d'analyse et de recommandation"""
    
    @staticmethod
    def analyser_tendances_embauche():
        """Analyse les tendances du marché pour des recommandations proactives"""
        # Analyse des compétences les plus demandées
        postes_actifs = Poste.objects.filter(est_actif=True)
        
        toutes_competences = []
        for poste in postes_actifs:
            if poste.competences_requises:
                toutes_competences.extend(str(poste.competences_requises).split(','))
        
        # Comptage des compétences
        comptage_competences = {}
        for comp in toutes_competences:
            comp = comp.strip().lower()
            if comp:
                comptage_competences[comp] = comptage_competences.get(comp, 0) + 1
        
        # Top 10 des compétences recherchées
        competences_emergentes = sorted(
            comptage_competences.items(), 
            key=lambda x: x[1], 
            reverse=True
        )[:10]
        
        # Analyse des postes difficiles à pourvoir
        postes_difficiles = []
        for poste in postes_actifs:
            candidatures = Candidature.objects.filter(poste=poste)
            if candidatures.count() > 0:
                score_moyen = candidatures.aggregate(avg_score=Avg('score_adequation'))['avg_score'] or 0
                if score_moyen < 40:
                    postes_difficiles.append({
                        'poste': poste,
                        'score_moyen': score_moyen,
                        'nb_candidatures': candidatures.count()
                    })
        
        return {
            'competences_emergentes': competences_emergentes,
            'postes_difficiles_pourvoir': sorted(
                postes_difficiles, 
                key=lambda x: x['score_moyen']
            )[:5],
            'recommandations_formation': [
                comp for comp, count in competences_emergentes[:3]
            ]
        }
    
    @staticmethod
    def generer_insights_utilisateur(utilisateur_id):
        """Génère des insights personnalisés pour l'utilisateur"""
        try:
            utilisateur = Utilisateur.objects.get(id=utilisateur_id)
            
            # Calcul du niveau de compétitivité
            niveau_competitivite = ServiceIntelligenceArtificielle.calculer_niveau_competitivite(utilisateur)
            
            # Suggestions de chemins de carrière
            chemins_carriere = ServiceIntelligenceArtificielle.suggerer_chemins_carriere(utilisateur)
            
            # Formations recommandées
            formations = ServiceIntelligenceArtificielle.suggerer_formations(utilisateur)
            
            return {
                'niveau_competitivite': niveau_competitivite,
                'chemins_carriere_recommandes': chemins_carriere,
                'formations_recommandees': formations,
                'analyse_marche': ServiceIntelligenceArtificielle.analyser_position_marche(utilisateur)
            }
            
        except Utilisateur.DoesNotExist:
            return None
    
    @staticmethod
    def calculer_niveau_competitivite(utilisateur):
        """Calcule le niveau de compétitivité sur le marché"""
        from .ia.analyse_semantique import AnalyseurSemantique
        
        analyseur = AnalyseurSemantique()
        comp_utilisateur = analyseur.extraire_competences(utilisateur.competences or "")
        
        # Analyse des compétences recherchées
        tendances = ServiceIntelligenceArtificielle.analyser_tendances_embauche()
        competences_recherchees = [comp for comp, count in tendances['competences_emergentes']]
        
        # Calcul du overlap
        overlap = set(comp_utilisateur) & set(competences_recherchees)
        pourcentage_overlap = len(overlap) / len(competences_recherchees) * 100 if competences_recherchees else 0
        
        return min(100, max(0, pourcentage_overlap * 2))  # Normalisation à 100
    
    @staticmethod
    def suggerer_chemins_carriere(utilisateur):
        """Suggère des chemins de carrière basés sur le profil"""
        # Implémentation simplifiée - à enrichir avec des données métier
        return [
            "Spécialisation technique",
            "Management d'équipe",
            "Consultance expert",
            "Entrepreneuriat"
        ]
    
    @staticmethod
    def suggerer_formations(utilisateur):
        """Suggère des formations pertinentes"""
        from .ia.analyse_semantique import AnalyseurSemantique
        
        analyseur = AnalyseurSemantique()
        comp_utilisateur = analyseur.extraire_competences(utilisateur.competences or "")
        
        tendances = ServiceIntelligenceArtificielle.analyser_tendances_embauche()
        competences_recherchees = [comp for comp, count in tendances['competences_emergentes'][:5]]
        
        # Formations pour combler les gaps
        formations = []
        for comp in competences_recherchees:
            if comp not in comp_utilisateur:
                formations.append(f"Formation {comp.replace('_', ' ').title()}")
        
        return formations[:3]
    
    @staticmethod
    def analyser_position_marche(utilisateur):
        """Analyse la position de l'utilisateur sur le marché"""
        score_competitivite = ServiceIntelligenceArtificielle.calculer_niveau_competitivite(utilisateur)
        
        if score_competitivite >= 80:
            return "Position très forte - Profil très recherché"
        elif score_competitivite >= 60:
            return "Position forte - Bonnes opportunités"
        elif score_competitivite >= 40:
            return "Position moyenne - Développement recommandé"
        else:
            return "Position faible - Formation nécessaire"