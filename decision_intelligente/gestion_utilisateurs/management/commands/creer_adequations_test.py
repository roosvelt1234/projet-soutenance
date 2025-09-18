from django.core.management.base import BaseCommand
from calcul_adequation.models import CalculAdequation
from gestion_postes.models import Poste
from gestion_utilisateurs.models import Utilisateur
import random
from django.utils import timezone

class Command(BaseCommand):
    help = 'Crée des calculs d\'adéquation de test entre utilisateurs et postes'
    
    def handle(self, *args, **options):
        # Récupérer les postes et utilisateurs
        postes = Poste.objects.all()
        utilisateurs = Utilisateur.objects.filter(profil_type='personnel')
        
        if not postes.exists():
            self.stdout.write(self.style.ERROR('Aucun poste trouvé. Créez d\'abord des postes.'))
            return
            
        if not utilisateurs.exists():
            self.stdout.write(self.style.ERROR('Aucun utilisateur personnel trouvé. Créez d\'abord des utilisateurs.'))
            return
        
        # Supprimer les anciens calculs de test
        CalculAdequation.objects.all().delete()
        self.stdout.write('Anciens calculs d\'adéquation supprimés.')
        
        # Créer des calculs d'adéquation aléatoires
        compteur = 0
        for user in utilisateurs:
            for poste in postes:
                # 70% de chance de créer un calcul pour cette combinaison
                if random.random() > 0.3:
                    score = round(random.uniform(60, 95), 2)
                    statut = random.choice(['en_attente', 'valide', 'rejete'])
                    
                    calcul = CalculAdequation(
                        personnel=user,
                        poste=poste,
                        score_adequation=score,
                        details_calcul=f"Calcul de test - Score basé sur les compétences correspondantes",
                        statut_validation=statut,
                        date_calcul=timezone.now()
                    )
                    
                    if statut == 'valide':
                        # Assigner un superviseur comme validateur
                        superviseur = Utilisateur.objects.filter(profil_type='superviseur').first()
                        if superviseur:
                            calcul.valide_par = superviseur
                            calcul.date_validation = timezone.now()
                    
                    calcul.save()
                    compteur += 1
                    
                    self.stdout.write(
                        self.style.SUCCESS(f"Adéquation créée: {user.prenom} - {poste.intitule_poste}: {score}")
                    )
        
        self.stdout.write(
            self.style.SUCCESS(f'{compteur} calculs d\'adéquation de test créés avec succès!')
        )