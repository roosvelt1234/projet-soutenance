from django.db.models import Q
from django.shortcuts import get_object_or_404
from gestion_utilisateurs.models import Utilisateur
from gestion_postes.models import Poste
from .recommandation import SystemeRecommandationIA
from .analyse_semantique import AnalyseurSemantique
from .conformite_droit import VerificateurConformite
from django.core.exceptions import ValidationError







class ServiceMatchingIA:
    """Service intelligent de matching candidats-postes"""
    
    def __init__(self):
        self.recommandation_ia = SystemeRecommandationIA()
        self.analyseur_semantique = AnalyseurSemantique()
        self.verificateur_conformite = VerificateurConformite()
    
    def trouver_candidats_ideaux(self, poste_id, seuil=60, max_results=10):
        """Trouve les candidats idéaux pour un poste avec explications"""
        try:
            poste = Poste.objects.get(id=poste_id)
            # CORRIGEZ cette ligne - utilisez un champ qui existe
            candidats = Utilisateur.objects.filter(is_active=True)
            
            recommendations = []
            
            for candidat in candidats:
                # Vérification de conformité
                try:
                    self.verificateur_conformite.verifier_criteres_legaux(
                        {k: v for k, v in candidat.__dict__.items() if not k.startswith('_')},
                        {k: v for k, v in poste.__dict__.items() if not k.startswith('_')}
                    )
                    
                    # Calcul du score
                    score = self.recommandation_ia.calculer_adequation_ia(candidat, poste)
                    
                    if score >= seuil:
                        explication = self.recommandation_ia.expliquer_decision(candidat, poste, score)
                        
                        recommendations.append({
                            'candidat': candidat,
                            'score_adequation': score,
                            'explication': explication,
                            'points_forts': self.analyser_points_forts(candidat, poste),
                            'points_amelioration': self.analyser_points_faibles(candidat, poste),
                            'compatibilite_legale': True
                        })
                        
                except ValidationError:
                    # Candidat non conforme, skip
                    continue
            
            # Tri par score décroissant et limite des résultats
            recommendations.sort(key=lambda x: x['score_adequation'], reverse=True)
            return recommendations[:max_results]
            
        except Poste.DoesNotExist:
            return []
    
    def suggerer_postes_utilisateur(self, utilisateur_id, seuil=50, max_results=5):
        """Suggère les postes idéaux pour un utilisateur"""
        try:
            utilisateur = Utilisateur.objects.get(id=utilisateur_id)
            postes = Poste.objects.filter(est_actif=True)
            
            suggestions = []
            
            for poste in postes:
                try:
                    self.verificateur_conformite.verifier_criteres_legaux(
                        {k: v for k, v in utilisateur.__dict__.items() if not k.startswith('_')},
                        {k: v for k, v in poste.__dict__.items() if not k.startswith('_')}
                    )
                    
                    score = self.recommandation_ia.calculer_adequation_ia(utilisateur, poste)
                    
                    if score >= seuil:
                        competences_manquantes = self.trouver_competences_manquantes(utilisateur, poste)
                        
                        suggestions.append({
                            'poste': poste,
                            'score_adequation': score,
                            'competences_manquantes': competences_manquantes,
                            'potentiel_evolution': self.calculer_potentiel_evolution(utilisateur, poste),
                            'compatibilite_legale': True
                        })
                        
                except ValidationError:
                    continue
            
            suggestions.sort(key=lambda x: x['score_adequation'], reverse=True)
            return suggestions[:max_results]
            
        except Utilisateur.DoesNotExist:
            return []
    
    def analyser_points_forts(self, utilisateur, poste):
        """Analyse les points forts du candidat pour le poste"""
        comp_utilisateur = self.analyseur_semantique.extraire_competences(utilisateur.competences or "")
        comp_poste = self.analyseur_semantique.extraire_competences(poste.competences_requises or "")
        
        correspondances = set(comp_utilisateur) & set(comp_poste)
        return list(correspondances)
    
    def analyser_points_faibles(self, utilisateur, poste):
        """Analyse les points à améliorer du candidat"""
        comp_utilisateur = self.analyseur_semantique.extraire_competences(utilisateur.competences or "")
        comp_poste = self.analyseur_semantique.extraire_competences(poste.competences_requises or "")
        
        manquantes = set(comp_poste) - set(comp_utilisateur)
        return list(manquantes)
    
    def trouver_competences_manquantes(self, utilisateur, poste):
        """Trouve les compétences manquantes pour un poste"""
        return self.analyser_points_faibles(utilisateur, poste)
    
    def calculer_potentiel_evolution(self, utilisateur, poste):
        """Calcule le potentiel d'évolution du candidat dans le poste"""
        score = self.recommandation_ia.calculer_adequation_ia(utilisateur, poste)
        competences_manquantes = self.trouver_competences_manquantes(utilisateur, poste)
        
        # Moins il manque de compétences, plus le potentiel est élevé
        potentiel = max(0, 100 - (len(competences_manquantes) * 10))
        return min(100, potentiel)
    
    
    def recommander_utilisateurs_pour_poste(self, poste_id, max_results=5):
        """Recommande les meilleurs utilisateurs pour un poste spécifique"""
        poste = get_object_or_404(Poste, id=poste_id)
        utilisateurs = Utilisateur.objects.filter(profil_type='personnel', est_actif=True)
        
        recommendations = []
        
        for utilisateur in utilisateurs:
            score = self.recommandation_ia.calculer_adequation_ia(utilisateur, poste)
            
            if score >= 40:  # Seuil minimum
                explication = self.recommandation_ia.expliquer_decision(utilisateur, poste, score)
                
                recommendations.append({
                    'utilisateur': utilisateur,
                    'score': score,
                    'explication': explication,
                    'competences_correspondantes': self.analyser_points_forts(utilisateur, poste),
                    'competences_manquantes': self.analyser_points_faibles(utilisateur, poste)
                })
        
        # Trier par score décroissant
        recommendations.sort(key=lambda x: x['score'], reverse=True)
        return recommendations[:max_results]
    
    def recommander_postes_pour_utilisateur(self, utilisateur_id, max_results=5):
        """Recommande les meilleurs postes pour un utilisateur spécifique"""
        utilisateur = get_object_or_404(Utilisateur, id=utilisateur_id)
        postes = Poste.objects.filter(est_actif=True)
        
        recommendations = []
        
        for poste in postes:
            score = self.recommandation_ia.calculer_adequation_ia(utilisateur, poste)
            
            if score >= 40:  # Seuil minimum
                explication = self.recommandation_ia.expliquer_decision(utilisateur, poste, score)
                
                recommendations.append({
                    'poste': poste,
                    'score': score,
                    'explication': explication,
                    'competences_correspondantes': self.analyser_points_forts(utilisateur, poste),
                    'competences_manquantes': self.analyser_points_faibles(utilisateur, poste)
                })
        
        # Trier par score décroissant
        recommendations.sort(key=lambda x: x['score'], reverse=True)
        return recommendations[:max_results]