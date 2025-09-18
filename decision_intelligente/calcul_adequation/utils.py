# calcul_adequation/utils.py
from gestion_postes.models import Poste
from gestion_utilisateurs.models import Utilisateur
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
import re
from datetime import datetime

def calculer_adequation_utilisateur(utilisateur):
    """
    Calcule l'adéquation entre un utilisateur et tous les postes disponibles
    Retourne une liste de tuples (poste, score) triés par score décroissant
    """
    try:
        # Récupérer tous les postes actifs
        postes = Poste.objects.filter(est_actif=True)
        
        if not postes:
            return []
        
        # Préparer les données pour le calcul de similarité
        donnees_utilisateur = preparer_donnees_utilisateur(utilisateur)
        donnees_poste = [preparer_donnees_poste(poste) for poste in postes]
        
        # Calculer la similarité cosinus
        vectorizer = TfidfVectorizer()
        matrice_tfidf = vectorizer.fit_transform([donnees_utilisateur] + donnees_poste)
        
        # Calculer les similarités
        similarites = cosine_similarity(matrice_tfidf[0:1], matrice_tfidf[1:])[0]
        
        # Créer la liste des recommandations
        recommandations = []
        for i, poste in enumerate(postes):
            score = round(similarites[i] * 100, 2)
            if score > 0:  # Ne garder que les postes avec un score positif
                recommandations.append({
                    'poste': poste,
                    'score': score
                })
        
        # Trier par score décroissant
        recommandations.sort(key=lambda x: x['score'], reverse=True)
        
        return recommandations[:10]  # Retourner les 10 meilleures recommandations
        
    except Exception as e:
        print(f"Erreur dans le calcul d'adéquation: {e}")
        return []

def preparer_donnees_utilisateur(utilisateur):
    """
    Prépare les données de l'utilisateur pour l'analyse
    """
    donnees = []
    
    # Compétences
    if utilisateur.competences:
        donnees.append(utilisateur.competences)
    
    # Diplôme
    if utilisateur.diplome:
        donnees.append(utilisateur.diplome)
    
    # Expérience professionnelle (calculée à partir de l'année d'entrée)
    if utilisateur.annee_entree:
        annee_courante = date.today().year
        utilisateur.experience = annee_courante - utilisateur.annee_entree
    else:
        utilisateur.experience = None
    
    context = {
        'utilisateur': utilisateur,
        'recommendations': recommendations
    }
    # Poste actuel
    if utilisateur.poste_actuel:
        donnees.append(utilisateur.poste_actuel)
    
    # Langues
    if utilisateur.langues:
        donnees.append(utilisateur.langues)
    
    return " ".join(donnees)

def preparer_donnees_poste(poste):
    """
    Prépare les données d'un poste pour l'analyse
    """
    donnees = []
    
    # Titre du poste
    if hasattr(poste, 'intitule_poste') and poste.intitule_poste:
        donnees.append(poste.intitule_poste)
    
    # Compétences requises (utiliser à la place de description)
    if hasattr(poste, 'competences_requises') and poste.competences_requises:
        donnees.append(poste.competences_requises)
    
    # Qualifications requises
    if hasattr(poste, 'qualifications_requises') and poste.qualifications_requises:
        donnees.append(poste.qualifications_requises)
    
    # Département
    if hasattr(poste, 'departement') and poste.departement and hasattr(poste.departement, 'nom'):
        donnees.append(poste.departement.nom)
    
    return " ".join(donnees)

def normaliser_texte(texte):
    """
    Normalise le texte pour l'analyse
    """
    if not texte:
        return ""
    
    # Convertir en minuscules
    texte = texte.lower()
    
    # Supprimer les caractères spéciaux
    texte = re.sub(r'[^a-z0-9\s]', ' ', texte)
    
    # Supprimer les espaces multiples
    texte = re.sub(r'\s+', ' ', texte).strip()
    
    return texte

def calculer_adequation_utilisateur_poste(utilisateur):
    """
    Calcule l'adéquation entre un utilisateur et tous les postes disponibles
    Adapté aux champs réels de votre modèle Poste
    """
    recommendations = []
    tous_les_postes = Poste.objects.filter(est_actif=True)  # Seulement les postes actifs
    
    for poste in tous_les_postes:
        # Calcul du score d'adéquation
        score = calculer_score_adequation(utilisateur, poste)
        
        recommendations.append({
            'poste': poste,
            'score': score
        })
    
    return recommendations

def calculer_score_adequation(utilisateur, poste):
    """
    Calcule un score d'adéquation entre 0 et 100
    Basé sur les champs réels de votre modèle
    """
    score = 50  # Score de base
    
    # 1. Vérification des compétences (le champ le plus important)
    if utilisateur.competences and poste.competences_requises:
        competences_utilisateur = utilisateur.competences.lower()
        competences_requises = poste.competences_requises.lower()
        
        # Séparer les compétences par virgules ou espaces
        comp_utilisateur = set([comp.strip() for comp in competences_utilisateur.split(',')])
        comp_requises = set([comp.strip() for comp in competences_requises.split(',')])
        
        # Compter les compétences correspondantes
        mots_communs = comp_utilisateur.intersection(comp_requises)
        if mots_communs:
            # Augmenter le score en fonction du nombre de compétences correspondantes
            score += min(30, len(mots_communs) * 8)  # Maximum 30 points pour les compétences
    
    # 2. Vérification du diplôme (diplome_minimum au lieu de diplome_requis)
    if utilisateur.diplome and poste.diplome_minimum:
        # Logique simplifiée de comparaison de diplômes
        # Vous pourriez créer une hiérarchie des diplômes pour une comparaison plus précise
        diplome_utilisateur = utilisateur.diplome.lower()
        diplome_requis = poste.diplome_minimum.lower()
        
        # Si le diplôme correspond exactement
        if diplome_utilisateur == diplome_requis:
            score += 15
        # Si le diplôme de l'utilisateur est supérieur
        elif est_diplome_superieur(diplome_utilisateur, diplome_requis):
            score += 20
        # Si le diplôme est inférieur mais dans le même domaine
        elif poste.domaine_formation.lower() in diplome_utilisateur:
            score += 10
    
    # 3. Vérification du domaine de formation
    if utilisateur.diplome and poste.domaine_formation:
        domaine_formation = poste.domaine_formation.lower()
        diplome_utilisateur = utilisateur.diplome.lower()
        
        # Si le domaine de formation correspond au diplôme
        if domaine_formation in diplome_utilisateur:
            score += 10
    
    # 4. Vérification de l'expérience (basée sur l'année d'entrée)
    if utilisateur.annee_entree:
        annee_courante = 2025  # À remplacer par datetime.now().year
        experience = annee_courante - utilisateur.annee_entree
        
        # Score basé sur l'expérience (les postes seniors bénéficient plus de l'expérience)
        if experience >= 5:
            score += 15
        elif experience >= 3:
            score += 10
        elif experience >= 1:
            score += 5
    
    # 5. Vérification des qualités (si l'utilisateur a un profil)
    if hasattr(utilisateur, 'profil_type') and utilisateur.profil_type and poste.qualites_attendues:
        qualites_poste = poste.qualites_attendues.lower()
        profil_utilisateur = utilisateur.get_profil_type_display().lower()
        
        if any(qualite in profil_utilisateur for qualite in ['leader', 'manager', 'encadrement']):
            if any(mot in qualites_poste for mot in ['leadership', 'management', 'encadrement']):
                score += 10
    
    # Assurer que le score est entre 0 et 100
    return max(0, min(100, round(score)))

def est_diplome_superieur(diplome_utilisateur, diplome_requis):
    """
    Fonction simplifiée pour déterminer si un diplôme est supérieur à un autre
    À adapter selon votre système éducatif
    """
    hierarchy = {
        'doctorat': 5,
        'master': 4,
        'licence': 3,
        'bts': 2,
        'bac': 1,
        'baccalaureat': 1,
        'cap': 0,
        'cep': 0
    }
    
    niveau_utilisateur = 0
    niveau_requis = 0
    
    for mot, niveau in hierarchy.items():
        if mot in diplome_utilisateur:
            niveau_utilisateur = max(niveau_utilisateur, niveau)
        if mot in diplome_requis:
            niveau_requis = max(niveau_requis, niveau)
    
    return niveau_utilisateur > niveau_requis