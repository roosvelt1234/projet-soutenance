from django.apps import AppConfig



class CalculAdequationConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'calcul_adequation'


    
    def ready(self):
        # Import des signaux pour l'entraînement automatique
        import calcul_adequation.signals