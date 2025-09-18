import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import joblib
import os
from django.conf import settings
from django.core.exceptions import ValidationError  # ✅ Ajouté




class SystemeRecommandationIA:
    """Système intelligent de recommandation basé sur l'apprentissage automatique"""
    
    def __init__(self):
        self.vectorizer_competences = TfidfVectorizer(max_features=1000, stop_words=['fr'])
        self.vectorizer_experience = TfidfVectorizer(max_features=500, stop_words=['fr'])
        self.modele_adequation = None
        self.entraine = False
        self.chemin_modele = os.path.join(settings.BASE_DIR, 'modeles_ia/modele_adequation.joblib')
        
        # Assurer l'existence du dossier modèles
        os.makedirs(os.path.dirname(self.chemin_modele), exist_ok=True)
    
    def preparer_donnees_entrainement(self):
        """Prépare les données pour l'entraînement du modèle"""
        from gestion_utilisateurs.models import Utilisateur
        from gestion_postes.models import Poste, Candidature
        
        donnees = []
        
        # Récupérer les données historiques avec scores réels
        candidatures = Candidature.objects.select_related(
            'utilisateur', 'poste'
        ).exclude(score_adequation__isnull=True)
        
        for cand in candidatures:
            if cand.score_adequation and cand.utilisateur.competences and cand.poste.competences_requises:
                donnees.append({
                    'competences_utilisateur': str(cand.utilisateur.competences),
                    'competences_poste': str(cand.poste.competences_requises),
                    'experience_utilisateur': str(cand.utilisateur.experience or ''),
                    'exigences_poste': str(cand.poste.exigences or ''),
                    'score_reel': float(cand.score_adequation)
                })
        
        return pd.DataFrame(donnees)
    
    def entrainer_modele(self, force_retrain=False):
        """Entraîne le modèle d'IA sur les données historiques"""
        try:
            df = self.preparer_donnees_entrainement()
            
            if len(df) < 5:  # Minimum de données pour l'entraînement
                print("Données insuffisantes pour l'entraînement. Utilisation du modele par défaut.")
                self.entraine = False
                return False
            
            # Préparation des features
            texte_competences = df['competences_utilisateur'] + " " + df['competences_poste']
            texte_experience = df['experience_utilisateur'] + " " + df['exigences_poste']
            
            # Vectorisation
            X_competences = self.vectorizer_competences.fit_transform(texte_competences)
            X_experience = self.vectorizer_experience.fit_transform(texte_experience)
            
            # Combinaison des features
            X = np.hstack([X_competences.toarray(), X_experience.toarray()])
            y = df['score_reel'].values
            
            # Division train/test
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            # Entraînement du modèle
            self.modele_adequation = RandomForestRegressor(
                n_estimators=100, 
                random_state=42,
                max_depth=10
            )
            
            self.modele_adequation.fit(X_train, y_train)
            
            # Évaluation
            score_train = self.modele_adequation.score(X_train, y_train)
            score_test = self.modele_adequation.score(X_test, y_test)
            
            print(f"Modèle entraîné - Score train: {score_train:.3f}, Score test: {score_test:.3f}")
            
            self.entraine = True
            self.sauvegarder_modele()
            
            return True
            
        except Exception as e:
            print(f"Erreur lors de l'entraînement: {str(e)}")
            self.entraine = False
            return False
    
    def calculer_adequation_ia(self, utilisateur, poste):
        """Calcule le score d'adéquation avec IA"""
        from .conformite_droit import VerificateurConformite
        
        # Vérification de conformité légale
        try:
            VerificateurConformite.verifier_criteres_legaux(
                {k: v for k, v in utilisateur.__dict__.items() if not k.startswith('_')},
                {k: v for k, v in poste.__dict__.items() if not k.startswith('_')}
            )
        except ValidationError as e:
            print(f"Erreur de conformité: {e}")
            return self.calculer_adequation_traditionnelle(utilisateur, poste)
        
        if not self.entraine:
            self.charger_modele()
        
        if self.entraine:
            try:
                # Préparation des données
                texte_competences = f"{utilisateur.competences or ''} {poste.competences_requises or ''}"
                texte_experience = f"{utilisateur.experience or ''} {poste.exigences or ''}"
                
                # Vectorisation
                X_comp = self.vectorizer_competences.transform([texte_competences])
                X_exp = self.vectorizer_experience.transform([texte_experience])
                
                # Prédiction
                X = np.hstack([X_comp.toarray(), X_exp.toarray()])
                score = self.modele_adequation.predict(X)[0]
                
                # Assurance du score entre 0 et 100
                return max(0, min(100, float(score)))
                
            except Exception as e:
                print(f"Erreur prédiction IA: {e}")
                return self.calculer_adequation_traditionnelle(utilisateur, poste)
        else:
            return self.calculer_adequation_traditionnelle(utilisateur, poste)
    
    def calculer_adequation_traditionnelle(self, utilisateur, poste):
        """Méthode de fallback basée sur des règles métier"""
        # Implémentation existante ou simplifiée
        score = 50  # Score de base
        
        # Logique simplifiée de matching
        if utilisateur.competences and poste.competences_requises:
            competences_utilisateur = set(str(utilisateur.competences).lower().split())
            competences_poste = set(str(poste.competences_requises).lower().split())
            
            correspondance = competences_utilisateur.intersection(competences_poste)
            if competences_poste:
                score += min(40, len(correspondance) / len(competences_poste) * 40)
        
        return min(100, max(0, score))
    
    def sauvegarder_modele(self):
        """Sauvegarde le modèle entraîné"""
        if self.modele_adequation:
            joblib.dump({
                'modele': self.modele_adequation,
                'vectorizer_competences': self.vectorizer_competences,
                'vectorizer_experience': self.vectorizer_experience,
                'entraine': self.entraine
            }, self.chemin_modele)
    
    def charger_modele(self):
        """Charge le modèle sauvegardé"""
        try:
            if os.path.exists(self.chemin_modele):
                data = joblib.load(self.chemin_modele)
                self.modele_adequation = data['modele']
                self.vectorizer_competences = data['vectorizer_competences']
                self.vectorizer_experience = data['vectorizer_experience']
                self.entraine = data['entraine']
                print("Modèle IA chargé avec succès")
            else:
                print("Aucun modèle sauvegardé trouvé")
                self.entraine = False
        except Exception as e:
            print(f"Erreur chargement modèle: {e}")
            self.entraine = False
    
    def expliquer_decision(self, utilisateur, poste, score):
        """Fournit une explication de la décision algorithmique"""
        explications = []
        
        # Analyse des compétences correspondantes
        if utilisateur.competences and poste.competences_requises:
            comp_utilisateur = set(str(utilisateur.competences).lower().split(','))
            comp_poste = set(str(poste.competences_requises).lower().split(','))
            
            correspondances = comp_utilisateur.intersection(comp_poste)
            manquantes = comp_poste - comp_utilisateur
            
            if correspondances:
                explications.append(f"Compétences correspondantes: {', '.join(correspondances)}")
            if manquantes:
                explications.append(f"Compétences à développer: {', '.join(manquantes)}")
        
        # Analyse de l'expérience
        if utilisateur.experience and poste.exigences:
            explications.append("L'expérience correspond partiellement aux exigences")
        
        return {
            'score': score,
            'explications': explications,
            'niveau_confiance': 'élevé' if score > 70 else 'moyen' if score > 50 else 'faible',
            'recommandation': 'Fortement recommandé' if score > 80 else 
                             'Recommandé' if score > 60 else 
                             'À considérer' if score > 40 else 
                             'Non recommandé'
        }