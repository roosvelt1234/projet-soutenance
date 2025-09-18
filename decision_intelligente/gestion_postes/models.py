from django.db import models
from gestion_utilisateurs.models import Utilisateur
from django.conf import settings

# Définir STATUT_CHOICES au niveau du module, avant la classe Candidature
STATUT_CHOICES = [
    ('en_attente', 'En attente'),
    ('entretien', 'Convocation entretien'),
    ('accepte', 'Accepté'),
    ('refuse', 'Refusé')
]

class Poste(models.Model):
    # Informations de base
    intitule_poste = models.CharField(max_length=200, verbose_name="Intitulé du poste")
    unite_travail = models.CharField(max_length=200, verbose_name="Unité de travail")
    activites_poste = models.TextField(verbose_name="Activités du poste")
    
    # Exigences du poste
    domaine_formation = models.CharField(max_length=200, verbose_name="Domaine de formation")
    diplome_minimum = models.CharField(max_length=200, verbose_name="Diplôme minimum demandé")
    competences_requises = models.TextField(verbose_name="Compétences requises")
    exigences = models.TextField(blank=True, null=True, verbose_name="Exigences")
    qualites_attendues = models.TextField(verbose_name="Qualités attendues")
    effectif_demande = models.PositiveIntegerField(verbose_name="Effectif demandé")
    
    # Statut et métadonnées
    est_actif = models.BooleanField(default=True, verbose_name="Poste actif")
    date_creation = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    date_mise_a_jour = models.DateTimeField(auto_now=True, verbose_name="Date de mise à jour")
    createur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, verbose_name="Créateur")
    
    def __str__(self):
        return f"{self.intitule_poste} - {self.unite_travail}"
    
    class Meta:
        verbose_name = "Poste"
        verbose_name_plural = "Postes"
        ordering = ['-date_creation']
        
        
class Candidature(models.Model):
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name="Candidat"
    )
    poste = models.ForeignKey(
        'Poste',
        on_delete=models.CASCADE,
        verbose_name="Poste visé"
    )
    date_candidature = models.DateTimeField(auto_now_add=True, verbose_name="Date de candidature")
    score_adequation = models.FloatField(
        null=True,
        blank=True,
        verbose_name="Score d'adéquation",
        help_text="Score calculé par le système IA"
    )
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,  # Utilisez la constante définie plus haut
        default='en_attente',
        verbose_name="Statut de la candidature"
    )
    date_validation = models.DateTimeField(null=True, blank=True, verbose_name="Date de validation")
    valide_par = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='candidatures_validees',
        verbose_name="Validé par"
    )
    commentaires = models.TextField(blank=True, verbose_name="Commentaires")
    
    class Meta:
        verbose_name = "Candidature"
        verbose_name_plural = "Candidatures"
        unique_together = ['utilisateur', 'poste']
        ordering = ['-date_candidature']
    
    def __str__(self):
        return f"Candidature de {self.utilisateur} pour {self.poste}"