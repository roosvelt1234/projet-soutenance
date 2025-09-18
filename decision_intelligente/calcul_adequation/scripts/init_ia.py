#!/usr/bin/env python
import os
import sys
import django

# Configuration de l'environnement Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'decision_intelligente.settings')
django.setup()

from calcul_adequation.ia.recommandation import SystemeRecommandationIA
from calcul_adequation.ia.conformite_droit import VerificateurConformite

def initialiser_systeme_ia():
    """Initialise le système IA avec des données de base"""
    print("🚀 Initialisation du système IA...")
    
    # Vérification de la conformité
    print("⚖️ Vérification de la conformité réglementaire...")
    rapport = VerificateurConformite.generer_rapport_conformite()
    print(f"✅ Conformité: {rapport['conformite_code_travail']}")
    
    # Entraînement initial du modèle
    print("🧠 Entraînement du modèle IA...")
    ia = SystemeRecommandationIA()
    succes = ia.entrainer_modele()
    
    if succes:
        print("✅ Modèle IA entraîné avec succès!")
        
        # Test de prédiction avec des données existantes
        try:
            from gestion_utilisateurs.models import Utilisateur
            from gestion_postes.models import Poste
            
            utilisateur = Utilisateur.objects.first()
            poste = Poste.objects.first()
            
            if utilisateur and poste:
                score = ia.calculer_adequation_ia(utilisateur, poste)
                print(f"📊 Test de prédiction: {score}%")
                
        except Exception as e:
            print(f"⚠️ Test de prédiction non réalisé: {e}")
            
    else:
        print("⚠️ Le modèle utilisera la méthode traditionnelle en attendant plus de données")
    
    print("🎉 Initialisation du système IA terminée!")

if __name__ == "__main__":
    initialiser_systeme_ia()