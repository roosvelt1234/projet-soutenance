from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone
import json
from django.conf import settings
from .models import HistoriqueModification
from django.contrib.auth.signals import user_logged_in, user_logged_out
from .models import Utilisateur, HistoriqueUtilisateur





@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def track_utilisateur_changes(sender, instance, created, **kwargs):
    # Vérifiez si c'est un utilisateur personnel
    if hasattr(instance, 'profil_type') and instance.profil_type != 'personnel':
        return
    
    if created:
        # Création d'un nouvel utilisateur
        HistoriqueModification.objects.create(
            utilisateur=instance,
            action='create',
            modele='Profil',
            details=json.dumps({'action': 'Profil créé'}),
            modifie_par=instance
        )
    else:
        # Vérifier les changements
        try:
            original = sender.objects.get(pk=instance.pk)
        except sender.DoesNotExist:
            return
        
        changes = {}
        fields_to_track = ['nom', 'prenom', 'email', 'date_naissance', 'lieu_naissance', 
                          'ville_residence', 'situation_matrimoniale', 'nombre_enfants',
                          'experience_professionnelle', 'competences', 'diplome', 'langues']
        
        for field in fields_to_track:
            if hasattr(original, field) and hasattr(instance, field):
                original_value = getattr(original, field)
                new_value = getattr(instance, field)
                if original_value != new_value:
                    changes[field] = {
                        'old': str(original_value),
                        'new': str(new_value)
                    }
        
        if changes:
            HistoriqueModification.objects.create(
                utilisateur=instance,
                action='update',
                modele='Profil',
                details=json.dumps(changes),
                modifie_par=instance
            )
            
            
@receiver(pre_save, sender=Utilisateur)
def track_user_changes(sender, instance, **kwargs):
    if instance.pk:  # Si l'utilisateur existe déjà
        try:
            old_instance = Utilisateur.objects.get(pk=instance.pk)
            changes = {}
            
            for field in instance._meta.fields:
                field_name = field.name
                old_value = getattr(old_instance, field_name)
                new_value = getattr(instance, field_name)
                
                if old_value != new_value and field_name not in ['password', 'last_login', 'date_modification']:
                    changes[field_name] = {
                        'ancien': str(old_value),
                        'nouveau': str(new_value)
                    }
            
            if changes:
                # Stocker les changements temporairement
                instance._changes = changes
        except Utilisateur.DoesNotExist:
            pass

@receiver(post_save, sender=Utilisateur)
def create_user_history(sender, instance, created, **kwargs):
    """
    Signal pour créer un historique lors de la création ou modification d'un utilisateur
    """
    try:
        # Tentative de récupération de la requête depuis le middleware
        from .middleware import get_current_request
        request = get_current_request()
    except (ImportError, AttributeError, RuntimeError):
        request = None
    
    # Déterminer les valeurs pour ip_address et user_agent
    ip_address = None
    user_agent = None
    
    if request:
        # Récupération depuis la requête HTTP
        ip_address = request.META.get('REMOTE_ADDR')
        user_agent = request.META.get('HTTP_USER_AGENT', '')[:500]  # Limiter la longueur
    else:
        # Valeurs par défaut pour les créations via commande ou script
        ip_address = "127.0.0.1"
        user_agent = "System/Command"
    
    if created:
        # Historique de création
        try:
            HistoriqueUtilisateur.objects.create(
                utilisateur=instance,
                action=HistoriqueUtilisateur.ACTION_CREATION,
                details={
                    'created_by': instance.email,
                    'via': 'createsuperuser' if user_agent == "System/Command" else 'web'
                },
                ip_address=ip_address,
                user_agent=user_agent
            )
        except Exception as e:
            # Fallback en cas d'erreur
            print(f"Erreur création historique: {e}")
            HistoriqueUtilisateur.objects.create(
                utilisateur=instance,
                action=HistoriqueUtilisateur.ACTION_CREATION,
                details={'error': 'fallback_creation'},
                ip_address=ip_address,
                user_agent=user_agent
            )
    
    elif hasattr(instance, '_changes') and instance._changes:
        # Historique de modification (seulement si changements détectés)
        try:
            # Convertir les changements en format sérialisable
            serializable_changes = {}
            for field, (old_value, new_value) in instance._changes.items():
                serializable_changes[field] = {
                    'ancienne_valeur': str(old_value),
                    'nouvelle_valeur': str(new_value)
                }
            
            HistoriqueUtilisateur.objects.create(
                utilisateur=instance,
                action=HistoriqueUtilisateur.ACTION_MODIFICATION,
                details=serializable_changes,
                ip_address=ip_address,
                user_agent=user_agent
            )
        except Exception as e:
            print(f"Erreur historique modification: {e}")
            # Ne pas bloquer l'opération principale en cas d'erreur d'historique

@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    HistoriqueUtilisateur.objects.create(
        utilisateur=user,
        action=HistoriqueUtilisateur.ACTION_CONNEXION,
        ip_address=request.META.get('REMOTE_ADDR'),
        user_agent=request.META.get('HTTP_USER_AGENT')
    )

@receiver(user_logged_out)
def log_user_logout(sender, request, user, **kwargs):
    if user and user.is_authenticated:
        HistoriqueUtilisateur.objects.create(
            utilisateur=user,
            action=HistoriqueUtilisateur.ACTION_DECONNEXION,
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT')
        )