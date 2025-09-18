from django.db.models.signals import post_save
from django.dispatch import receiver
from gestion_postes.models import Candidature
from .ia.recommandation import SystemeRecommandationIA

@receiver(post_save, sender=Candidature)
def entrainer_apres_candidature(sender, instance, created, **kwargs):
    """
    Déclenche un ré-entraînement du modèle IA après un certain nombre
    de nouvelles candidatures avec scores
    """
    if created and instance.score_adequation is not None:
        # Compter le nombre de candidatures avec score
        candidatures_avec_score = Candidature.objects.exclude(
            score_adequation__isnull=True
        ).count()
        
        # Ré-entraîner tous les 10 nouvelles candidatures
        if candidatures_avec_score % 10 == 0:
            ia = SystemeRecommandationIA()
            ia.entrainer_modele()