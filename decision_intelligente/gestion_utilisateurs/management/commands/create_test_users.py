# gestion_utilisateurs/management/commands/create_test_users.py
from django.core.management.base import BaseCommand
from gestion_utilisateurs.models import Utilisateur
from django.utils import timezone

class Command(BaseCommand):
    help = 'Crée des utilisateurs de test pour tous les types de comptes'
    
    def handle(self, *args, **options):
        # Liste des utilisateurs à créer avec les champs corrects
        utilisateurs_data = [
            # Personnel (5 utilisateurs)
            {
                'matricule': 'DEV001',
                'email': 'dev1@example.com',
                'prenom': 'Jean',
                'nom': 'Dupont',
                'profil_type': 'Interne',
                'poste_actuel': 'Développeur Python',
                'date_naissance': '1990-05-15',
                'lieu_naissance': 'Paris',
                'ville_residence': 'Lyon',
                'situation_matrimoniale': 'Célibataire',
                'nombre_enfants': 0,
                'annee_entree': 2020,
                'experience': '''5 ans de développement Python
Expérience en Django et Flask
Développement d'API REST
Base de données SQL et NoSQL''',
                'diplome': 'Master en Informatique',
                'competences': '''Python, Django, Flask
JavaScript, React
SQL, PostgreSQL, MongoDB
Docker, Git''',
                'langues': 'Français (natif), Anglais (courant)',
                'role': 'Candidat',
                'password': 'password123'
            },
            {
                'matricule': 'DEV002',
                'email': 'dev2@example.com',
                'prenom': 'Marie',
                'nom': 'Martin',
                'profil_type': 'Interne',
                'poste_actuel': 'Développeuse Fullstack',
                'date_naissance': '1992-08-22',
                'lieu_naissance': 'Lyon',
                'ville_residence': 'Paris',
                'situation_matrimoniale': 'Marié(e)',
                'nombre_enfants': 1,
                'annee_entree': 2019,
                'experience': '''6 ans de développement web
Expérience frontend et backend
Projets e-commerce et applications web''',
                'diplome': 'Ingénieur en Informatique',
                'competences': '''Python, Django, FastAPI
JavaScript, Vue.js, React
HTML/CSS, Sass
AWS, Docker''',
                'langues': 'Français (natif), Anglais (courant), Espagnol (notions)',
                'role': 'Candidat',
                'password': 'password123'
            },
            {
                'matricule': 'DEV003',
                'email': 'dev3@example.com',
                'prenom': 'Pierre',
                'nom': 'Durand',
                'profil_type': 'Interne',
                'poste_actuel': 'Développeur Senior',
                'date_naissance': '1988-12-10',
                'lieu_naissance': 'Marseille',
                'ville_residence': 'Toulouse',
                'situation_matrimoniale': 'Divorcé(e)',
                'nombre_enfants': 2,
                'annee_entree': 2018,
                'experience': '''8 ans en développement software
Architecture de systèmes complexes
Lead technique sur plusieurs projets''',
                'diplome': 'Master en Génie Logiciel',
                'competences': '''Python, Java, C#
Django, Spring Boot
Microservices, Architecture cloud
CI/CD, DevOps''',
                'langues': 'Français (natif), Anglais (courant)',
                'role': 'Candidat',
                'password': 'password123'
            },
            {
                'matricule': 'DEV004',
                'email': 'dev4@example.com',
                'prenom': 'Sophie',
                'nom': 'Leroy',
                'profil_type': 'Interne',
                'poste_actuel': 'Data Scientist',
                'date_naissance': '1991-03-30',
                'lieu_naissance': 'Bordeaux',
                'ville_residence': 'Lille',
                'situation_matrimoniale': 'Célibataire',
                'nombre_enfants': 0,
                'annee_entree': 2021,
                'experience': '''4 ans en data science et machine learning
Analyse de données et modélisation
Développement de modèles prédictifs''',
                'diplome': 'Master en Data Science',
                'competences': '''Python, R, SQL
Machine Learning, Deep Learning
Pandas, NumPy, Scikit-learn
TensorFlow, PyTorch''',
                'langues': 'Français (natif), Anglais (courant), Allemand (notions)',
                'role': 'Candidat',
                'password': 'password123'
            },
            {
                'matricule': 'DEV005',
                'email': 'dev5@example.com',
                'prenom': 'Thomas',
                'nom': 'Moreau',
                'profil_type': 'Interne',
                'poste_actuel': 'Développeur Backend',
                'date_naissance': '1993-07-18',
                'lieu_naissance': 'Nantes',
                'ville_residence': 'Rennes',
                'situation_matrimoniale': 'Marié(e)',
                'nombre_enfants': 0,
                'annee_entree': 2020,
                'experience': '''4 ans en développement backend
API REST, bases de données
Optimisation de performances''',
                'diplome': 'Licence en Informatique',
                'competences': '''Python, Django, Node.js
PostgreSQL, MongoDB
Redis, RabbitMQ
Tests unitaires et d'intégration''',
                'langues': 'Français (natif), Anglais (courant)',
                'role': 'Candidat',
                'password': 'password123'
            },
            
            # Gestionnaire RH
            {
                'matricule': 'GEST001',
                'email': 'gestionnaire@example.com',
                'prenom': 'Marie',
                'nom': 'Martin',
                'profil_type': 'Interne',
                'poste_actuel': 'Gestionnaire RH',
                'date_naissance': '1985-06-20',
                'lieu_naissance': 'Lyon',
                'ville_residence': 'Paris',
                'situation_matrimoniale': 'Marié(e)',
                'nombre_enfants': 2,
                'annee_entree': 2015,
                'experience': '''10 ans en gestion des ressources humaines
Recrutement et gestion de carrière
Formation et développement des compétences''',
                'diplome': 'Master en RH',
                'competences': '''Gestion RH, Recrutement
Formation, Développement des compétences
Droit du travail, GPEC''',
                'langues': 'Français (natif), Anglais (courant)',
                'role': 'Gestionnaire',
                'password': 'password123'
            },
            
            # Administrateur technique
            {
                'matricule': 'ADMT001',
                'email': 'admin@example.com',
                'prenom': 'Pierre',
                'nom': 'Technique',
                'profil_type': 'Interne',
                'poste_actuel': 'Admin Système',
                'date_naissance': '1980-03-15',
                'lieu_naissance': 'Toulouse',
                'ville_residence': 'Lille',
                'situation_matrimoniale': 'Marié(e)',
                'nombre_enfants': 3,
                'annee_entree': 2010,
                'experience': '''15 ans en administration système
Gestion de parc informatique
Sécurité et maintenance des systèmes''',
                'diplome': 'Ingénieur Systèmes et Réseaux',
                'competences': '''Administration Linux/Windows
Réseaux, Sécurité informatique
Virtualisation, Cloud computing''',
                'langues': 'Français (natif), Anglais (courant)',
                'role': 'Responsable',
                'password': 'password123',
                'is_staff': True
            },
            
            # Superviseur
            {
                'matricule': 'SUP001',
                'email': 'superviseur@example.com',
                'prenom': 'Luc',
                'nom': 'Dubois',
                'profil_type': 'Interne',
                'poste_actuel': 'Responsable d\'équipe',
                'date_naissance': '1978-11-30',
                'lieu_naissance': 'Bordeaux',
                'ville_residence': 'Marseille',
                'situation_matrimoniale': 'Divorcé(e)',
                'nombre_enfants': 1,
                'annee_entree': 2008,
                'experience': '''16 ans en management d'équipe
Gestion de projets techniques
Coordination d'équipes de développement''',
                'diplome': 'Master en Management',
                'competences': '''Management d'équipe, Gestion de projet
Communication, Leadership
Planification stratégique''',
                'langues': 'Français (natif), Anglais (courant), Espagnol (notions)',
                'role': 'Responsable',
                'password': 'password123'
            }
        ]

        # Création des utilisateurs standard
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
                
                # Extraire le mot de passe et les champs spéciaux
                password = user_data.pop('password')
                is_staff = user_data.pop('is_staff', False)
                
                # Créer l'utilisateur
                user = Utilisateur(**user_data)
                user.set_password(password)
                user.is_staff = is_staff
                user.save()
                
                self.stdout.write(
                    self.style.SUCCESS(f"Utilisateur créé : {user.prenom} {user.nom} ({user.email}) - {user.role}")
                )
                
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f"Erreur lors de la création de {user_data['email']}: {str(e)}")
                )

        # Créer un superutilisateur supplémentaire
        try:
            if not Utilisateur.objects.filter(email='admin@entreprise.com').exists():
                superuser = Utilisateur(
                    email='admin@entreprise.com',
                    matricule='ADMIN001',
                    prenom='Admin',
                    nom='Système',
                    profil_type='Interne',
                    poste_actuel='Administrateur Principal',
                    date_naissance='1980-01-01',
                    lieu_naissance='Paris',
                    ville_residence='Paris',
                    situation_matrimoniale='Célibataire',
                    nombre_enfants=0,
                    annee_entree=2010,
                    experience='Administration système et sécurité',
                    diplome='Master en Informatique',
                    competences='Sécurité, Administration, DevOps',
                    langues='Français, Anglais',
                    role='Responsable',
                    is_staff=True,
                    is_superuser=True
                )
                superuser.set_password('adminpassword123')
                superuser.save()
                self.stdout.write(
                    self.style.SUCCESS('Superutilisateur admin@entreprise.com créé!')
                )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f"Erreur création superutilisateur: {str(e)}")
            )

        # Afficher le récapitulatif
        self.stdout.write(self.style.SUCCESS('\n' + '='*50))
        self.stdout.write(self.style.SUCCESS('CRÉATION DES UTILISATEURS TERMINÉE!'))
        self.stdout.write(self.style.SUCCESS('='*50))
        
        for role in ['Candidat', 'Gestionnaire', 'Responsable']:
            count = Utilisateur.objects.filter(role=role).count()
            self.stdout.write(
                self.style.SUCCESS(f'Total {role}: {count} utilisateurs')
            )
        
        total_utilisateurs = Utilisateur.objects.count()
        self.stdout.write(
            self.style.SUCCESS(f'Total général: {total_utilisateurs} utilisateurs')
        )
        
        # Informations de connexion
        self.stdout.write(self.style.SUCCESS('\nINFORMATIONS DE CONNEXION:'))
        self.stdout.write(self.style.SUCCESS('Superutilisateur: admin@entreprise.com / adminpassword123'))
        self.stdout.write(self.style.SUCCESS('Candidat: dev1@example.com / password123'))
        self.stdout.write(self.style.SUCCESS('Gestionnaire: gestionnaire@example.com / password123'))
        self.stdout.write(self.style.SUCCESS('Responsable: admin@example.com / password123'))
        self.stdout.write(self.style.SUCCESS('Superviseur: superviseur@example.com / password123'))