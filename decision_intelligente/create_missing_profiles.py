# create_missing_profiles.py
import os
import django

# Configurez les paramètres Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'decision_intelligente.settings')

# Initialisez Django
django.setup()

from gestion_utilisateurs.models import Utilisateur, Profile

def create_missing_profiles():
    # Trouver tous les utilisateurs sans profil
    users_without_profile = Utilisateur.objects.filter(profile__isnull=True)
    count = 0
    
    print(f"Nombre d'utilisateurs sans profil: {users_without_profile.count()}")
    
    for user in users_without_profile:
        try:
            # Créer le profil pour cet utilisateur
            Profile.objects.create(utilisateur=user)
            count += 1
            print(f"✓ Création du profil pour {user.email} (ID: {user.id})")
        except Exception as e:
            print(f"✗ Erreur pour {user.email}: {str(e)}")
    
    print(f"\n{count} profils créés avec succès")
    
    # Vérifier s'il reste des utilisateurs sans profil
    remaining = Utilisateur.objects.filter(profile__isnull=True).count()
    if remaining == 0:
        print("✓ Tous les utilisateurs ont maintenant un profil!")
    else:
        print(f"⚠ Il reste {remaining} utilisateurs sans profil")

if __name__ == "__main__":
    create_missing_profiles()