from django.db import models
from gestion_utilisateurs.models import Utilisateur
from gestion_postes.models import Poste
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator








class CalculAdequation(models.Model):
    STATUT_CHOICES = (
        ('en_attente', 'En attente de validation'),
        ('valide', 'Validé'),
        ('rejete', 'Rejeté'),
    )
    
    personnel = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='calculs_adequation')
    poste = models.ForeignKey(Poste, on_delete=models.CASCADE)
    score_adequation = models.FloatField(verbose_name="Score d'adéquation")
    date_calcul = models.DateTimeField(auto_now_add=True, verbose_name="Date du calcul")
    details_calcul = models.TextField(verbose_name="Détails du calcul")
    statut_validation = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    valide_par = models.ForeignKey(Utilisateur, on_delete=models.SET_NULL, null=True, blank=True, 
                                related_name='calculs_valides')
    date_validation = models.DateTimeField(null=True, blank=True, verbose_name="Date de validation")
    
    class Meta:
        unique_together = ('personnel', 'poste')
        verbose_name = "Calcul d'adéquation"
        verbose_name_plural = "Calculs d'adéquation"
    
    def __str__(self):
        return f"Adequation {self.personnel} - {self.poste}: {self.score_adequation}"
    
    
    
class ModeleIA(models.Model):
    """Modèle pour stocker les métadonnées des modèles IA"""
    nom = models.CharField(max_length=100)
    version = models.CharField(max_length=50)
    precision = models.FloatField(
        null=True, 
        blank=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)]
    )
    date_entrainement = models.DateTimeField(auto_now_add=True)
    date_mise_a_jour = models.DateTimeField(auto_now=True)
    est_actif = models.BooleanField(default=True)
    fichier_modele = models.FileField(upload_to='modeles_ia/')
    nombre_donnees_entrainement = models.IntegerField(default=0)
    métriques = models.JSONField(default=dict)  # Stocke les métriques d'évaluation
    
    class Meta:
        verbose_name = "Modèle IA"
        verbose_name_plural = "Modèles IA"
        ordering = ['-date_entrainement']
    
    def __str__(self):
        return f"{self.nom} v{self.version} (Précision: {self.precision or 'N/A'})"

class PredictionAdequation(models.Model):
    """Stocke les prédictions d'adéquation pour traçabilité et audit"""
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        related_name='predictions_adequation'
    )
    poste = models.ForeignKey(
        'gestion_postes.Poste',
        on_delete=models.CASCADE,
        related_name='predictions_adequation'
    )
    score_ia = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)]
    )
    score_traditionnel = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)]
    )
    confiance_prediction = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)]
    )
    date_prediction = models.DateTimeField(auto_now_add=True)
    modele_utilise = models.ForeignKey(
        ModeleIA,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    donnees_utilisees = models.JSONField()  # Pour l'explicabilité et l'audit
    explication_decision = models.JSONField(default=dict)  # Explication de la décision
    
    class Meta:
        verbose_name = "Prédiction d'adéquation"
        verbose_name_plural = "Prédictions d'adéquation"
        unique_together = ['utilisateur', 'poste', 'date_prediction']
        ordering = ['-date_prediction']
    
    def __str__(self):
        return f"Adéquation {self.utilisateur} - {self.poste}: {self.score_ia}%"

class AuditModeleIA(models.Model):
    """Audit et traçabilité des modèles IA"""
    modele = models.ForeignKey(
        ModeleIA,
        on_delete=models.CASCADE,
        related_name='audits'
    )
    date_audit = models.DateTimeField(auto_now_add=True)
    type_audit = models.CharField(max_length=50, choices=[
        ('performance', 'Audit de Performance'),
        ('biais', 'Audit de Biais'),
        ('conformite', 'Audit de Conformité'),
        ('securite', 'Audit de Sécurité')
    ])
    resultat = models.JSONField()  # Résultats détaillés de l'audit
    recommendations = models.TextField()
    auditeur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    est_conforme = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = "Audit de Modèle IA"
        verbose_name_plural = "Audits de Modèles IA"
        ordering = ['-date_audit']
    
    def __str__(self):
        return f"Audit {self.type_audit} - {self.modele} - {self.date_audit}"