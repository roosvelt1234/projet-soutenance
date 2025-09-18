import re
from collections import Counter
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class AnalyseurSemantique:
    """Analyseur sémantique pour l'extraction et la comparaison de compétences"""
    
    # Listes de compétences courantes au Cameroun
    COMPETENCES_TECHNIQUES = [
        'python', 'java', 'javascript', 'html', 'css', 'react', 'angular',
        'vue', 'django', 'flask', 'nodejs', 'sql', 'mongodb', 'postgresql',
        'git', 'docker', 'kubernetes', 'aws', 'azure', 'linux', 'windows',
        'analyse_donnees', 'machine_learning', 'intelligence_artificielle'
    ]
    
    COMPETENCES_LINGUISTIQUES = [
        'français', 'anglais', 'allemand', 'espagnol', 'chinois',
        'fulfulde', 'ewondo', 'bassa', 'douala', 'yemba'
    ]
    
    COMPETENCES_SECTORIELLES = [
        'agriculture', 'agroalimentaire', 'minier', 'pétrolier',
        'télécommunications', 'banque', 'assurance', 'santé',
        'éducation', 'tourisme', 'bâtiment', 'transport'
    ]
    
    def __init__(self):
        self.competences_reference = set(
            self.COMPETENCES_TECHNIQUES + 
            self.COMPETENCES_LINGUISTIQUES + 
            self.COMPETENCES_SECTORIELLES
        )
    
    def normaliser_texte(self, texte):
        """Normalise le texte pour l'analyse"""
        if not texte:
            return ""
        
        texte = texte.lower()
        texte = re.sub(r'[^\w\s]', ' ', texte)  # Remove punctuation
        texte = re.sub(r'\s+', ' ', texte)       # Remove extra spaces
        return texte.strip()
    
    def extraire_competences(self, texte):
        """Extrait les compétences d'un texte"""
        texte_normalise = self.normaliser_texte(texte)
        mots = texte_normalise.split()
        
        competences_trouvees = []
        
        # Recherche des compétences exactes
        for competence in self.competences_reference:
            if competence in texte_normalise:
                competences_trouvees.append(competence)
        
        # Recherche de variantes
        for mot in mots:
            if len(mot) > 3 and mot not in competences_trouvees:
                for comp_ref in self.competences_reference:
                    if mot in comp_ref or comp_ref in mot:
                        competences_trouvees.append(comp_ref)
        
        return list(set(competences_trouvees))
    
    def calculer_similarite(self, competences1, competences2):
        """Calcule la similarité entre deux ensembles de compétences"""
        if not competences1 or not competences2:
            return 0.0
        
        # Conversion en vecteurs binaires
        toutes_competences = list(set(competences1 + competences2))
        vec1 = [1 if comp in competences1 else 0 for comp in toutes_competences]
        vec2 = [1 if comp in competences2 else 0 for comp in toutes_competences]
        
        # Calcul de la similarité cosinus
        similarity = cosine_similarity([vec1], [vec2])[0][0]
        return float(similarity)
    
    def generer_rapport_competences(self, competences_utilisateur, competences_poste):
        """Génère un rapport détaillé sur les compétences"""
        correspondances = set(competences_utilisateur) & set(competences_poste)
        manquantes = set(competences_poste) - set(competences_utilisateur)
        excelentes = set(competences_utilisateur) - set(competences_poste)
        
        return {
            'correspondances': list(correspondances),
            'manquantes': list(manquantes),
            'excelentes': list(excelentes),
            'taux_couverture': len(correspondances) / len(competences_posto) if competences_poste else 0,
            'score_similarite': self.calculer_similarite(competences_utilisateur, competences_poste)
        }