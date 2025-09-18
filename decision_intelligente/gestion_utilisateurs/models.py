from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone
from django.conf import settings
from django.dispatch import receiver
import json
from datetime import date, datetime
from decimal import Decimal

class GestionnaireUtilisateur(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('L\'email doit être renseigné')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'admin_technique')
        return self.create_user(email, password, **extra_fields)

class Utilisateur(AbstractBaseUser, PermissionsMixin):
    # Constantes pour les rôles
    EST_PERSONNEL = 'personnel'
    EST_ADMIN_TECHNIQUE = 'admin_technique'
    EST_SUPERVISEUR = 'superviseur'
    EST_GESTIONNAIRE = 'gestionnaire'
    
    ROLE_CHOICES = [
        (EST_PERSONNEL, 'Personnel'),
        (EST_ADMIN_TECHNIQUE, 'Administrateur Technique'),
        (EST_SUPERVISEUR, 'Superviseur'),
        (EST_GESTIONNAIRE, 'Gestionnaire'),
    ]
    
    TYPE_CONTRAT_CHOICES = [
        ('Interne', 'Interne'),
        ('Externe', 'Externe'),
    ]
    
    SITUATION_MATRIMONIALE_CHOICES = [
        ('Célibataire', 'Célibataire'),
        ('Marié(e)', 'Marié(e)'),
        ('Divorcé(e)', 'Divorcé(e)'),
        ('Veuf/Veuve', 'Veuf/Veuve'),
    ]
    
    # Informations de base
    email = models.EmailField(unique=True, verbose_name="Adresse email")
    matricule = models.CharField(max_length=20, unique=True, blank=True, null=True)
    prenom = models.CharField(max_length=100, blank=True)
    nom = models.CharField(max_length=100, blank=True)
    
    # Rôle dans l'application
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=EST_PERSONNEL)
    
    # Type de contrat
    type_contrat = models.CharField(max_length=20, choices=TYPE_CONTRAT_CHOICES, default='Interne')
    
    # Coordonnées
    telephone = models.CharField(max_length=20, blank=True)
    adresse = models.TextField(blank=True)
    
    # Informations personnelles
    date_naissance = models.DateField(null=True, blank=True)
    lieu_naissance = models.CharField(max_length=100, blank=True)
    ville_residence = models.CharField(max_length=100, blank=True)
    
    # Situation familiale
    situation_matrimoniale = models.CharField(max_length=20, choices=SITUATION_MATRIMONIALE_CHOICES, default='Célibataire')
    nombre_enfants = models.IntegerField(default=0)
    
    # Profession
    poste_actuel = models.CharField(max_length=100, blank=True)
    annee_entree = models.IntegerField(null=True, blank=True)
    experience = models.TextField(blank=True)
    
    # Formation
    diplome = models.CharField(max_length=100, blank=True)
    competences = models.TextField(blank=True)
    langues = models.TextField(blank=True)
    
    # Statut et permissions
    est_actif = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    
    # Dates
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    last_login = models.DateTimeField(null=True, blank=True)
    
    objects = GestionnaireUtilisateur()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['prenom', 'nom']
    
    # Propriétés pour faciliter les vérifications
    @property
    def est_personnel(self):
        return self.role == self.EST_PERSONNEL
    
    @property
    def est_admin_technique(self):
        return self.role == self.EST_ADMIN_TECHNIQUE
    
    @property
    def est_superviseur(self):
        return self.role == self.EST_SUPERVISEUR
    
    @property
    def est_gestionnaire(self):
        return self.role == self.EST_GESTIONNAIRE

    def __str__(self):
        return f"{self.prenom} {self.nom} - {self.get_role_display()}"
    
    def has_perm(self, perm, obj=None):
        return self.is_superuser
    
    def has_module_perms(self, app_label):
        return self.is_superuser
    
    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"
        ordering = ['nom', 'prenom']

class Profile(models.Model):
    utilisateur = models.OneToOneField(Utilisateur, on_delete=models.CASCADE, related_name='profile')
    email_notifications = models.BooleanField(default=True, verbose_name="Notifications email")
    two_factor_enabled = models.BooleanField(default=False, verbose_name="Double authentification")
    theme_preference = models.CharField(max_length=20, default='light', choices=[
        ('light', 'Clair'),
        ('dark', 'Sombre'),
        ('auto', 'Automatique')
    ], verbose_name="Thème")
    language = models.CharField(max_length=10, default='fr', choices=[
        ('fr', 'Français'),
        ('en', 'English')
    ], verbose_name="Langue")
    date_format = models.CharField(max_length=20, default='d/m/Y', choices=[
        ('d/m/Y', 'JJ/MM/AAAA'),
        ('m/d/Y', 'MM/JJ/AAAA'),
        ('Y-m-d', 'AAAA-MM-JJ')
    ], verbose_name="Format de date")
    
    # Préférences de notification
    notify_new_assignments = models.BooleanField(default=True, verbose_name="Nouvelles affectations")
    notify_validation_required = models.BooleanField(default=True, verbose_name="Validations requises")
    notify_system_updates = models.BooleanField(default=True, verbose_name="Mises à jour système")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profil de {self.utilisateur.email}"

# Signal pour créer automatiquement un profil
@receiver(models.signals.post_save, sender=Utilisateur)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(utilisateur=instance)

@receiver(models.signals.post_save, sender=Utilisateur)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()

class HistoriqueUtilisateur(models.Model):
    ACTION_CREATION = 'création'
    ACTION_MODIFICATION = 'modification'
    ACTION_CONNEXION = 'connexion'
    ACTION_DECONNEXION = 'déconnexion'
    
    ACTION_CHOICES = [
        (ACTION_CREATION, 'Création de compte'),
        (ACTION_MODIFICATION, 'Modification de compte'),
        (ACTION_CONNEXION, 'Connexion'),
        (ACTION_DECONNEXION, 'Déconnexion'),
    ]
    
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)
    details = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Historique utilisateur'
        verbose_name_plural = 'Historiques utilisateurs'
    
    def __str__(self):
        return f"{self.utilisateur.email} - {self.get_action_display()} - {self.timestamp}"

class OperationValidation(models.Model):
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('approuve', 'Approuvé'),
        ('rejete', 'Rejeté'),
    ]
    
    TYPE_OPERATION_CHOICES = [
        ('creation_utilisateur', 'Création utilisateur'),
        ('modification_utilisateur', 'Modification utilisateur'),
        ('suppression_utilisateur', 'Suppression utilisateur'),
        ('creation_poste', 'Création poste'),
        ('modification_poste', 'Modification poste'),
        ('suppression_poste', 'Suppression poste'),
    ]
    
    type_operation = models.CharField(max_length=50, choices=TYPE_OPERATION_CHOICES)
    donnees = models.JSONField()
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    initie_par = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='operations_initiees')
    approuve_par = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='operations_approuvees')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_validation = models.DateTimeField(null=True, blank=True)
    commentaires = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.get_type_operation_display()} - {self.statut}"
    
class HistoriqueModification(models.Model):
    ACTION_CHOICES = [
        ('create', 'Création'),
        ('update', 'Modification'),
        ('delete', 'Suppression'),
    ]
    
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='historique_modifications')
    action = models.CharField(max_length=10, choices=ACTION_CHOICES)
    modele = models.CharField(max_length=100)
    details = models.TextField()
    date_modification = models.DateTimeField(default=timezone.now)
    modifie_par = models.ForeignKey(Utilisateur, on_delete=models.SET_NULL, null=True, blank=True, related_name='modifications_effectuees')
    
    class Meta:
        ordering = ['-date_modification']
    
    def __str__(self):
        return f"{self.utilisateur} - {self.get_action_display()} - {self.date_modification}"
    
    def get_changes_display(self):
        try:
            changes = json.loads(self.details)
            display_text = ""
            for field, values in changes.items():
                display_text += f"{field}: {values.get('old', 'N/A')} → {values.get('new', 'N/A')}\n"
            return display_text
        except:
            return self.details