from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction

class Command(BaseCommand):
    help = 'Crée un superutilisateur personnalisé'

    def add_arguments(self, parser):
        parser.add_argument('--email', required=True, help="Adresse email")
        parser.add_argument('--matricule', required=True, help="Matricule")
        parser.add_argument('--prenom', required=True, help="Prénom")
        parser.add_argument('--nom', required=True, help="Nom")
        parser.add_argument('--profil_type', required=True, help="Type de profil")
        parser.add_argument('--poste_actuel', required=True, help="Poste actuel")
        parser.add_argument('--password', required=True, help="Mot de passe")

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        
        email = options['email']
        matricule = options['matricule']
        prenom = options['prenom']
        nom = options['nom']
        profil_type = options['profil_type']
        poste_actuel = options['poste_actuel']
        password = options['password']
        
        if User.objects.filter(email=email).exists():
            self.stdout.write(self.style.WARNING(f"L'utilisateur avec l'email {email} existe déjà."))
            return
        
        if User.objects.filter(matricule=matricule).exists():
            self.stdout.write(self.style.WARNING(f"L'utilisateur avec le matricule {matricule} existe déjà."))
            return
        
        user = User.objects.create_user(
            email=email,
            matricule=matricule,
            prenom=prenom,
            nom=nom,
            profil_type=profil_type,
            poste_actuel=poste_actuel,
            password=password,
            is_staff=True,
            is_superuser=True
        )
        
        self.stdout.write(self.style.SUCCESS(f"Superutilisateur {prenom} {nom} créé avec succès!"))