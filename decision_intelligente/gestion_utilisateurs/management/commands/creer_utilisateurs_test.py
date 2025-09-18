from django.core.management.base import BaseCommand
from gestion_utilisateurs.models import Utilisateur
from django.contrib.auth.hashers import make_password
from django.utils import timezone

class Command(BaseCommand):
    help = 'Crée des utilisateurs de test pour les calculs d\'adéquation'
    
    def handle(self, *args, **options):
        # Liste des utilisateurs à créer
        utilisateurs_data = [
            {
                'matricule': 'DEV001',
                'email': 'dev1@example.com',
                'prenom': 'Jean',
                'nom': 'Dupont',
                'profil_type': 'personnel',
                'poste_actuel': 'Développeur Python',
                'date_naissance': '1990-05-15',
                'lieu_naissance': 'Paris',
                'ville_residence': 'Lyon',
                'situation_matrimoniale': 'Célibataire',
                'nombre_enfants': 0,
                'annee_entree': 2020,
                'experience_professionnelle': '''5 ans de développement Python
Expérience en Django et Flask
Développement d'API REST
Base de données SQL et NoSQL''',
                'diplome': 'Master en Informatique',
                'competences': '''Python, Django, Flask
JavaScript, React
SQL, PostgreSQL, MongoDB
Docker, Git''',
                'langues': 'Français (natif), Anglais (courant)',
                'password': 'password123'
            },
            {
                'matricule': 'DEV002',
                'email': 'dev2@example.com',
                'prenom': 'Marie',
                'nom': 'Martin',
                'profil_type': 'personnel',
                'poste_actuel': 'Développeuse Fullstack',
                'date_naissance': '1992-08-22',
                'lieu_naissance': 'Lyon',
                'ville_residence': 'Paris',
                'situation_matrimoniale': 'Marié',
                'nombre_enfants': 1,
                'annee_entree': 2019,
                'experience_professionnelle': '''6 ans de développement web
Expérience frontend et backend
Projets e-commerce et applications web''',
                'diplome': 'Ingénieur en Informatique',
                'competences': '''Python, Django, FastAPI
JavaScript, Vue.js, React
HTML/CSS, Sass
AWS, Docker''',
                'langues': 'Français (natif), Anglais (courant), Espagnol (notions)',
                'password': 'password123'
            },
            {
                'matricule': 'DEV003',
                'email': 'dev3@example.com',
                'prenom': 'Pierre',
                'nom': 'Durand',
                'profil_type': 'personnel',
                'poste_actuel': 'Développeur Senior',
                'date_naissance': '1988-12-10',
                'lieu_naissance': 'Marseille',
                'ville_residence': 'Toulouse',
                'situation_matrimoniale': 'Divorcé',
                'nombre_enfants': 2,
                'annee_entree': 2018,
                'experience_professionnelle': '''8 ans en développement software
Architecture de systèmes complexes
Lead technique sur plusieurs projets''',
                'diplome': 'Master en Génie Logiciel',
                'competences': '''Python, Java, C#
Django, Spring Boot
Microservices, Architecture cloud
CI/CD, DevOps''',
                'langues': 'Français (natif), Anglais (courant)',
                'password': 'password123'
            },
            {
                'matricule': 'DEV004',
                'email': 'dev4@example.com',
                'prenom': 'Sophie',
                'nom': 'Leroy',
                'profil_type': 'personnel',
                'poste_actuel': 'Data Scientist',
                'date_naissance': '1991-03-30',
                'lieu_naissance': 'Bordeaux',
                'ville_residence': 'Lille',
                'situation_matrimoniale': 'Célibataire',
                'nombre_enfants': 0,
                'annee_entree': 2021,
                'experience_professionnelle': '''4 ans en data science et machine learning
Analyse de données et modélisation
Développement de modèles prédictifs''',
                'diplome': 'Master en Data Science',
                'competences': '''Python, R, SQL
Machine Learning, Deep Learning
Pandas, NumPy, Scikit-learn
TensorFlow, PyTorch''',
                'langues': 'Français (natif), Anglais (courant), Allemand (notions)',
                'password': 'password123'
            },
            {
                'matricule': 'DEV005',
                'email': 'dev5@example.com',
                'prenom': 'Thomas',
                'nom': 'Moreau',
                'profil_type': 'personnel',
                'poste_actuel': 'Développeur Backend',
                'date_naissance': '1993-07-18',
                'lieu_naissance': 'Nantes',
                'ville_residence': 'Rennes',
                'situation_matrimoniale': 'Marié',
                'nombre_enfants': 0,
                'annee_entree': 2020,
                'experience_professionnelle': '''4 ans en développement backend
API REST, bases de données
Optimisation de performances''',
                'diplome': 'Licence en Informatique',
                'competences': '''Python, Django, Node.js
PostgreSQL, MongoDB
Redis, RabbitMQ
Tests unitaires et d'intégration''',
                'langues': 'Français (natif), Anglais (courant)',
                'password': 'password123'
            }
        ]

        # Création des utilisateurs
        for user_data in utilisateurs_data:
            try:
                # Vérifier si l'utilisateur existe déjà
                if Utilisateur.objects.filter(email=user_data['email']).exists():
                    self.stdout.write(
                        self.style.WARNING(f"L'utilisateur {user_data['email']} existe déjà. Skipping...")
                    )
                    continue
                
                if Utilisateur.objects.filter(matricule=user_data['matricule']).exists():
                    self.stdout.write(
                        self.style.WARNING(f"Le matricule {user_data['matricule']} existe déjà. Skipping...")
                    )
                    continue
                
                # Extraire le mot de passe
                password = user_data.pop('password')
                
                # Créer l'utilisateur
                user = Utilisateur(**user_data)
                user.set_password(password)
                user.save()
                
                self.stdout.write(
                    self.style.SUCCESS(f"Utilisateur créé : {user.prenom} {user.nom} ({user.email})")
                )
                
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f"Erreur lors de la création de {user_data['email']}: {e}")
                )

        self.stdout.write(self.style.SUCCESS('Création des utilisateurs de test terminée avec succès!'))
        
        # Afficher le récapitulatif
        total_utilisateurs = Utilisateur.objects.filter(profil_type='personnel').count()
        self.stdout.write(
            self.style.SUCCESS(f'Total des utilisateurs personnel: {total_utilisateurs}')
        )