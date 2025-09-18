from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import HttpResponseForbidden, HttpResponse
from gestion_utilisateurs.models import Utilisateur, Profile
from gestion_postes.models import Poste
from calcul_adequation.models import CalculAdequation
from django.db import models
import csv
import json
from django.template.loader import render_to_string
from django.utils import timezone
from io import BytesIO
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_protect
from django.core import serializers
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import user_passes_test
from calcul_adequation.ia.recommandation import SystemeRecommandationIA
from calcul_adequation.ia.matching_ia import ServiceMatchingIA
from gestion_utilisateurs.models import Utilisateur, Profile
from gestion_postes.models import Poste
from calcul_adequation.models import CalculAdequation
from gestion_postes.models import Candidature
from calcul_adequation.utils import calculer_adequation_utilisateur
from datetime import date
from calcul_adequation.utils import calculer_adequation_utilisateur_poste
from datetime import datetime, timedelta
import random

















def est_superviseur(user):
    """Vérifie si l'utilisateur est un superviseur"""
    return user.is_authenticated and hasattr(user, 'role') and user.role == 'superviseur'


@require_POST
@login_required
@user_passes_test(est_superviseur)
def toggle_notifications_api(request):
    """API pour activer/désactiver les notifications"""
    try:
        enabled = request.POST.get('enabled') == 'true'
        # Ici vous sauvegarderiez la préférence dans la base de données
        # request.user.profile.email_notifications = enabled
        # request.user.profile.save()

        return JsonResponse({'success': True, 'enabled': enabled})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})
    
    


# Essayer d'importer WeasyPrint d'abord, sinon utiliser xhtml2pdf
try:
    from weasyprint import HTML
    HAS_WEASYPRINT = True
    HAS_XHTML2PDF = False
except ImportError:
    HAS_WEASYPRINT = False
    try:
        from xhtml2pdf import pisa
        HAS_XHTML2PDF = True
    except ImportError:
        HAS_XHTML2PDF = False

# Vérifier si l'utilisateur est un superviseur
def est_superviseur(utilisateur):
    return utilisateur.is_authenticated and utilisateur.profil_type == 'superviseur'

@login_required
@user_passes_test(est_superviseur)
def calcul_adequation_view(request):
    if request.method == 'POST':
        # Récupérer les données du formulaire
        personnel_id = request.POST.get('personnel')
        poste_id = request.POST.get('poste')
        
        try:
            personnel = Utilisateur.objects.get(id=personnel_id, profil_type='personnel')
            poste = Poste.objects.get(id=poste_id)
            
            # Simuler un calcul d'adéquation (à remplacer par l'algorithme IA)
            score = simuler_calcul_adequation(personnel, poste)
            
            # Créer ou mettre à jour le calcul d'adéquation
            calcul, created = CalculAdequation.objects.update_or_create(
                personnel=personnel,
                poste=poste,
                defaults={
                    'score_adequation': score,
                    'details_calcul': f"Calcul simulé basé sur les compétences et exigences",
                    'statut_validation': 'en_attente'
                }
            )
            
            messages.success(request, f"Calcul d'adéquation effectué : {score}/100")
            return redirect('validation_operations')
            
        except (Utilisateur.DoesNotExist, Poste.DoesNotExist):
            messages.error(request, "Personnel ou poste non trouvé")
    
    # Lister tout le personnel et les postes pour le formulaire
    personnels = Utilisateur.objects.filter(profil_type='personnel', est_actif=True)
    postes = Poste.objects.filter(est_actif=True)
    
    context = {
        'titre': 'Calcul d\'adéquation',
        'personnels': personnels,
        'postes': postes
    }
    return render(request, 'tableau_bord/superviseur/calcul_adequation.html', context)

def simuler_calcul_adequation(personnel, poste):
    """Fonction simulée pour le calcul d'adéquation (à remplacer par l'IA)"""
    # Simulation basique - à remplacer par l'algorithme réel
    import random
    return round(random.uniform(60, 95), 2)

@login_required
@user_passes_test(est_superviseur)
def validation_operations_view(request):
    operations_a_valider = CalculAdequation.objects.filter(statut_validation='en_attente')
    
    if request.method == 'POST':
        operation_id = request.POST.get('operation_id')
        action = request.POST.get('action')
        
        try:
            operation = CalculAdequation.objects.get(id=operation_id)
            
            if action == 'valider':
                operation.statut_validation = 'valide'
                operation.valide_par = request.user
                operation.date_validation = timezone.now()
                operation.save()
                messages.success(request, "Opération validée avec succès")
            elif action == 'rejeter':
                operation.statut_validation = 'rejete'
                operation.valide_par = request.user
                operation.date_validation = timezone.now()
                operation.save()
                messages.success(request, "Opération rejetée")
                
        except CalculAdequation.DoesNotExist:
            messages.error(request, "Opération non trouvée")
        
        return redirect('validation_operations')
    
    context = {
        'titre': 'Validation des opérations',
        'operations_a_valider': operations_a_valider
    }
    return render(request, 'tableau_bord/superviseur/validation_operations.html', context)

@login_required
@user_passes_test(est_superviseur)
def statistiques_view(request):
    # Statistiques de base
    total_personnel = Utilisateur.objects.filter(profil_type='personnel').count()
    total_postes = Poste.objects.count()
    postes_actifs = Poste.objects.filter(est_actif=True).count()
    
    # Calcul des statistiques d'adéquation
    stats_adequation = CalculAdequation.objects.aggregate(
        moyenne=models.Avg('score_adequation'),
        total=models.Count('id'),
        valides=models.Count('id', filter=models.Q(statut_validation='valide')),
        en_attente=models.Count('id', filter=models.Q(statut_validation='en_attente')),
        rejetes=models.Count('id', filter=models.Q(statut_validation='rejete'))
    )
    
    # Calculer les valeurs en attente (évite le problème de template)
    calculs_attente = stats_adequation['en_attente'] or 0
    
    # Répartition par type de profil
    repartition_profil = Utilisateur.objects.values('profil_type').annotate(
        count=models.Count('id')
    )
    
    # Top 5 des meilleures adéquations
    meilleures_adequations = CalculAdequation.objects.filter(
        statut_validation='valide'
    ).order_by('-score_adequation')[:5]
    
    context = {
        'titre': 'Statistiques détaillées',
        'total_personnel': total_personnel,
        'total_postes': total_postes,
        'postes_actifs': postes_actifs,
        'moyenne_adequation': stats_adequation['moyenne'] or 0,
        'total_calculs': stats_adequation['total'] or 0,
        'calculs_valides': stats_adequation['valides'] or 0,
        'calculs_attente': calculs_attente,
        'calculs_rejetes': stats_adequation['rejetes'] or 0,
        'repartition_profil': repartition_profil,
        'meilleures_adequations': meilleures_adequations
    }
    return render(request, 'tableau_bord/superviseur/statistiques.html', context)

@login_required
@user_passes_test(est_superviseur)
def rapports_view(request):
    context = {
        'titre': 'Génération de rapports'
    }
    return render(request, 'tableau_bord/superviseur/rapports.html', context)

# Fonctions de génération de rapports
@login_required
@user_passes_test(est_superviseur)
def generer_rapport_personnel(request, format_type):
    """Générer un rapport du personnel"""
    personnels = Utilisateur.objects.filter(profil_type='personnel').order_by('nom', 'prenom')
    
    if format_type == 'excel':
        return generer_rapport_personnel_excel(personnels)
    elif format_type == 'pdf':
        return generer_rapport_personnel_pdf(personnels)
    elif format_type == 'csv':
        return generer_rapport_personnel_csv(personnels)
    else:
        messages.error(request, "Format de rapport non supporté")
        return redirect('rapports')

@login_required
@user_passes_test(est_superviseur)
def generer_rapport_postes(request, format_type):
    """Générer un rapport des postes"""
    postes = Poste.objects.all().order_by('intitule_poste')
    
    if format_type == 'pdf':
        return generer_rapport_postes_pdf(postes)
    elif format_type == 'csv':
        return generer_rapport_postes_csv(postes)
    else:
        messages.error(request, "Format de rapport non supporté")
        return redirect('rapports')

@login_required
@user_passes_test(est_superviseur)
def generer_rapport_adequation(request, format_type):
    """Générer un rapport d'adéquation"""
    date_debut = request.GET.get('date_debut')
    date_fin = request.GET.get('date_fin')
    
    calculs = CalculAdequation.objects.all().order_by('-date_calcul')
    
    if date_debut and date_fin:
        try:
            date_debut = timezone.datetime.strptime(date_debut, '%Y-%m-%d')
            date_fin = timezone.datetime.strptime(date_fin, '%Y-%m-%d')
            calculs = calculs.filter(date_calcul__date__range=[date_debut, date_fin])
        except ValueError:
            messages.error(request, "Format de date invalide")
    
    if format_type == 'graphique':
        return generer_rapport_adequation_graphique(calculs)
    elif format_type == 'csv':
        return generer_rapport_adequation_csv(calculs)
    else:
        messages.error(request, "Format de rapport non supporté")
        return redirect('rapports')

@login_required
@user_passes_test(est_superviseur)
def generer_rapport_complet(request, format_type):
    """Générer un rapport complet"""
    if format_type == 'csv':
        return generer_rapport_complet_csv()
    else:
        messages.error(request, "Format de rapport non supporté")
        return redirect('rapports')

# Implémentations des fonctions de génération
def generer_rapport_personnel_excel(personnels):
    response = HttpResponse(content_type='application/vnd.ms-excel')
    response['Content-Disposition'] = 'attachment; filename="rapport_personnel.xls"'
    
    response.write('<html><body><table border="1">')
    response.write('<tr><th>Matricule</th><th>Nom</th><th>Prénom</th><th>Email</th><th>Poste</th><th>Date embauche</th></tr>')
    
    for personnel in personnels:
        response.write(f'<tr><td>{personnel.matricule}</td><td>{personnel.nom}</td><td>{personnel.prenom}</td>')
        response.write(f'<td>{personnel.email}</td><td>{personnel.poste_actuel}</td><td>{personnel.annee_entree}</td></tr>')
    
    response.write('</table></body></html>')
    return response

def generer_rapport_personnel_pdf(personnels):
    html_string = render_to_string('tableau_bord/rapports/rapport_personnel_pdf.html', {
        'personnels': personnels,
        'date_generation': timezone.now()
    })
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="rapport_personnel.pdf"'
    
    if HAS_WEASYPRINT:
        HTML(string=html_string).write_pdf(response)
    elif HAS_XHTML2PDF:
        pdf = BytesIO()
        pisa_status = pisa.CreatePDF(html_string, dest=pdf, encoding='utf-8')
        if pisa_status.err:
            return HttpResponse('Erreur lors de la génération du PDF', status=500)
        response.write(pdf.getvalue())
    else:
        # Fallback: retourner du HTML
        response = HttpResponse(content_type='text/html')
        response['Content-Disposition'] = 'attachment; filename="rapport_personnel.html"'
        response.write(html_string)
    
    return response

def generer_rapport_personnel_csv(personnels):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="rapport_personnel.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Matricule', 'Nom', 'Prénom', 'Email', 'Poste actuel', 'Année entrée', 'Compétences'])
    
    for personnel in personnels:
        writer.writerow([
            personnel.matricule,
            personnel.nom,
            personnel.prenom,
            personnel.email,
            personnel.poste_actuel,
            personnel.annee_entree,
            personnel.competences[:100]
        ])
    
    return response

def generer_rapport_postes_pdf(postes):
    html_string = render_to_string('tableau_bord/rapports/rapport_postes_pdf.html', {
        'postes': postes,
        'date_generation': timezone.now()
    })
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="rapport_postes.pdf"'
    
    if HAS_WEASYPRINT:
        HTML(string=html_string).write_pdf(response)
    elif HAS_XHTML2PDF:
        pdf = BytesIO()
        pisa_status = pisa.CreatePDF(html_string, dest=pdf, encoding='utf-8')
        if pisa_status.err:
            return HttpResponse('Erreur lors de la génération du PDF', status=500)
        response.write(pdf.getvalue())
    else:
        # Fallback: retourner du HTML
        response = HttpResponse(content_type='text/html')
        response['Content-Disposition'] = 'attachment; filename="rapport_postes.html"'
        response.write(html_string)
    
    return response

def generer_rapport_postes_csv(postes):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="rapport_postes.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Intitulé', 'Unité travail', 'Domaine formation', 'Diplôme minimum', 'Effectif demandé', 'Statut'])
    
    for poste in postes:
        writer.writerow([
            poste.intitule_poste,
            poste.unite_travail,
            poste.domaine_formation,
            poste.diplome_minimum,
            poste.effectif_demande,
            'Actif' if poste.est_actif else 'Inactif'
        ])
    
    return response

def generer_rapport_adequation_graphique(calculs):
    data = {
        'labels': [f"{calc.personnel.prenom} {calc.personnel.nom} - {calc.poste.intitule_poste}" 
                  for calc in calculs[:10]],
        'scores': [float(calc.score_adequation) for calc in calculs[:10]],
        'statuts': [calc.statut_validation for calc in calculs[:10]]
    }
    
    response = HttpResponse(content_type='application/json')
    response['Content-Disposition'] = 'attachment; filename="donnees_adequation_graphique.json"'
    json.dump(data, response, ensure_ascii=False)
    return response

def generer_rapport_adequation_csv(calculs):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="rapport_adequation.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Personnel', 'Poste', 'Score', 'Statut', 'Date calcul', 'Validé par'])
    
    for calcul in calculs:
        writer.writerow([
            f"{calcul.personnel.prenom} {calcul.personnel.nom}",
            calcul.poste.intitule_poste,
            calcul.score_adequation,
            calcul.get_statut_validation_display(),
            calcul.date_calcul.strftime('%d/%m/%Y %H:%M'),
            calcul.valide_par.get_full_name() if calcul.valide_par else 'Non validé'
        ])
    
    return response

def generer_rapport_complet_csv():
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="rapport_complet.csv"'
    
    writer = csv.writer(response)
    
    # Section Personnel
    writer.writerow(['=== PERSONNEL ==='])
    writer.writerow(['Matricule', 'Nom', 'Prénom', 'Email', 'Poste'])
    personnels = Utilisateur.objects.filter(profil_type='personnel')
    for p in personnels:
        writer.writerow([p.matricule, p.nom, p.prenom, p.email, p.poste_actuel])
    
    writer.writerow([])
    
    # Section Postes
    writer.writerow(['=== POSTES ==='])
    writer.writerow(['Intitulé', 'Unité', 'Effectif demandé', 'Statut'])
    postes = Poste.objects.all()
    for p in postes:
        writer.writerow([p.intitule_poste, p.unite_travail, p.effectif_demande, 'Actif' if p.est_actif else 'Inactif'])
    
    writer.writerow([])
    
    # Section Adéquation
    writer.writerow(['=== ADÉQUATION ==='])
    writer.writerow(['Personnel', 'Poste', 'Score', 'Statut'])
    calculs = CalculAdequation.objects.all()[:50]
    for c in calculs:
        writer.writerow([
            f"{c.personnel.prenom} {c.personnel.nom}",
            c.poste.intitule_poste,
            c.score_adequation,
            c.get_statut_validation_display()
        ])
    
    return response

@login_required
@user_passes_test(est_superviseur)
def gestion_equipes_view(request):
    """Vue pour la gestion des équipes"""
    context = {
        'titre': 'Gestion des Équipes'
    }
    return render(request, 'tableau_bord/superviseur/gestion_equipes.html', context)





@login_required
@user_passes_test(est_superviseur)
def parametres_superviseur(request):
    """Vue principale des paramètres"""
    profile = request.user.profile
    
    if request.method == 'POST':
        section = request.POST.get('section')
        
        if section == 'profil':
            return update_profile(request)
        elif section == 'securite':
            return update_security(request)
        elif section == 'notifications':
            return update_notifications(request)
        elif section == 'apparence':
            return update_appearance(request)
        elif section == 'langue':
            return update_language(request)
    
    context = {
        'titre': 'Paramètres du Superviseur',
        'profile': profile,
        'activites_recentes': get_recent_activities(request.user)
    }
    return render(request, 'tableau_bord/superviseur/parametres.html', context)

def update_profile(request):
    """Mettre à jour les informations du profil"""
    try:
        user = request.user
        user.nom = request.POST.get('nom', user.nom)
        user.prenom = request.POST.get('prenom', user.prenom)
        user.email = request.POST.get('email', user.email)
        user.telephone = request.POST.get('telephone', user.telephone)
        user.save()
        
        messages.success(request, "Profil mis à jour avec succès")
    except Exception as e:
        messages.error(request, f"Erreur lors de la mise à jour: {str(e)}")
    
    return redirect('parametres_superviseur')

def update_security(request):
    """Mettre à jour les paramètres de sécurité"""
    try:
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        if new_password:
            if not request.user.check_password(current_password):
                messages.error(request, "Mot de passe actuel incorrect")
            elif new_password != confirm_password:
                messages.error(request, "Les nouveaux mots de passe ne correspondent pas")
            elif len(new_password) < 8:
                messages.error(request, "Le mot de passe doit contenir au moins 8 caractères")
            else:
                request.user.set_password(new_password)
                request.user.save()
                messages.success(request, "Mot de passe modifié avec succès")
        
        # Mettre à jour la double authentification
        two_factor = request.POST.get('two_factor') == 'on'
        request.user.profile.two_factor_enabled = two_factor
        request.user.profile.save()
        
    except Exception as e:
        messages.error(request, f"Erreur lors de la mise à jour: {str(e)}")
    
    return redirect('parametres_superviseur')

def update_notifications(request):
    """Mettre à jour les préférences de notification"""
    try:
        profile = request.user.profile
        profile.email_notifications = request.POST.get('email_notifications') == 'on'
        profile.notify_new_assignments = request.POST.get('notify_new_assignments') == 'on'
        profile.notify_validation_required = request.POST.get('notify_validation_required') == 'on'
        profile.notify_system_updates = request.POST.get('notify_system_updates') == 'on'
        profile.save()
        
        messages.success(request, "Préférences de notification mises à jour")
    except Exception as e:
        messages.error(request, f"Erreur lors de la mise à jour: {str(e)}")
    
    return redirect('parametres_superviseur')

def update_appearance(request):
    """Mettre à jour les préférences d'apparence"""
    try:
        profile = request.user.profile
        profile.theme_preference = request.POST.get('theme', 'light')
        profile.date_format = request.POST.get('date_format', 'd/m/Y')
        profile.save()
        
        messages.success(request, "Préférences d'apparence mises à jour")
    except Exception as e:
        messages.error(request, f"Erreur lors de la mise à jour: {str(e)}")
    
    return redirect('parametres_superviseur')

def update_language(request):
    """Mettre à jour la langue"""
    try:
        profile = request.user.profile
        profile.language = request.POST.get('language', 'fr')
        profile.save()
        
        messages.success(request, "Préférence de langue mise à jour")
    except Exception as e:
        messages.error(request, f"Erreur lors de la mise à jour: {str(e)}")
    
    return redirect('parametres_superviseur')

@require_POST
@login_required
@user_passes_test(est_superviseur)
def toggle_notifications_api(request):
    """API pour activer/désactiver les notifications"""
    try:
        enabled = request.POST.get('enabled') == 'true'
        request.user.profile.email_notifications = enabled
        request.user.profile.save()
        
        return JsonResponse({'success': True, 'enabled': enabled})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})

def get_recent_activities(user):
    """Récupérer les activités récentes de l'utilisateur"""
    actions = [
        'Connexion au système',
        'Validation d\'affectation',
        'Génération de rapport',
        'Modification d\'utilisateur',
        'Création de poste',
        'Calcul d\'adéquation',
        'Export de données',
        'Modification de paramètres'
    ]
    
    details = [
        'Connexion réussie au tableau de bord',
        'Affectation #{} validée'.format(random.randint(100, 999)),
        'Rapport mensuel généré et exporté',
        'Profil utilisateur modifié avec succès',
        'Nouveau poste créé dans le système',
        'Calcul d\'adéquation effectué pour un utilisateur',
        'Export des données utilisateur au format CSV',
        'Paramètres de notification mis à jour'
    ]
    
    activites = []
    for i in range(20):  # 20 activités de test
        activites.append({
            'action': random.choice(actions),
            'details': random.choice(details),
            'date': datetime.now() - timedelta(hours=random.randint(0, 72)),
            # SOLUTION: Utilisez le bon identifiant selon votre modèle
            'utilisateur': f"{user.prenom} {user.nom}" if hasattr(user, 'prenom') and hasattr(user, 'nom') else str(user)
        })
    
    # Trier par date décroissante
    activites.sort(key=lambda x: x['date'], reverse=True)
    
    return activites

@login_required
@user_passes_test(est_superviseur)
def delete_account(request):
    """Supprimer le compte utilisateur (désactivation)"""
    if request.method == 'POST':
        try:
            user = request.user
            user.is_active = False
            user.save()
            # Ici vous pourriez ajouter une déconnexion automatique
            messages.success(request, "Votre compte a été désactivé avec succès")
            return redirect('connexion')
        except Exception as e:
            messages.error(request, f"Erreur lors de la désactivation: {str(e)}")
    
    return redirect('parametres_superviseur')


def calculer_adequation_superviseur(request, utilisateur_id, poste_id):
    """Version IA du calcul d'adéquation pour le superviseur"""
    
    
    utilisateur = get_object_or_404(Utilisateur, id=utilisateur_id)
    poste = get_object_or_404(Poste, id=poste_id)
    
    # Utilisez le système IA
    ia = SystemeRecommandationIA()
    score = ia.calculer_adequation_ia(utilisateur, poste)
    explication = ia.expliquer_decision(utilisateur, poste, score)
    
    # Sauvegardez le score dans la candidature (si existe)
    from gestion_postes.models import Candidature
    candidature, created = Candidature.objects.get_or_create(
        utilisateur=utilisateur,
        poste=poste,
        defaults={'score_adequation': score}
    )
    
    if not created:
        candidature.score_adequation = score
        candidature.save()
    
    context = {
        'utilisateur': utilisateur,
        'poste': poste,
        'score': score,
        'explication': explication,
        'candidature': candidature,
    }
    
    return render(request, 'tableau_bord/resultat_adequation_ia.html', context)

# tableau_bord/views_superviseur.py
@login_required
@user_passes_test(est_superviseur)
def recommandations_poste(request, poste_id):
    """Affiche les recommandations d'utilisateurs pour un poste"""
    service_ia = ServiceMatchingIA()
    poste = get_object_or_404(Poste, id=poste_id)
    
    recommendations = service_ia.recommander_utilisateurs_pour_poste(poste_id)
    
    context = {
        'poste': poste,
        'recommendations': recommendations,
        'total_recommandations': len(recommendations)
    }
    
    return render(request, 'tableau_bord/superviseur/recommandations_poste.html', context)

@login_required
@user_passes_test(est_superviseur)
def recommandations_utilisateur(request, utilisateur_id):
    # Récupérer l'utilisateur
    utilisateur = get_object_or_404(Utilisateur, id=utilisateur_id)
    
    # Calculer les recommandations (votre code existant)
    recommendations = calculer_adequation_utilisateur_poste(utilisateur)
    
    # Trier les recommandations par score décroissant
    recommendations = sorted(recommendations, key=lambda x: x['score'], reverse=True)
    
    # Calculer l'expérience
    if utilisateur.annee_entree:
        annee_courante = date.today().year
        utilisateur.experience = annee_courante - utilisateur.annee_entree
    else:
        utilisateur.experience = None
    
    context = {
        'utilisateur': utilisateur,
        'recommendations': recommendations
    }
    
    return render(request, 'tableau_bord/superviseur/recommandations_utilisateur.html', context)

@login_required
@user_passes_test(est_superviseur)
def tableau_bord_superviseur(request):
    """Tableau de bord principal du superviseur"""
    # Statistiques de base
    total_personnel = Utilisateur.objects.filter(profil_type='personnel').count()
    total_postes = Poste.objects.count()
    postes_actifs = Poste.objects.filter(est_actif=True).count()
    
    # Récupérer les activités récentes
    activites_recentes = get_recent_activities(request.user)[:5]  # 5 dernières activités
    
    # Récupérer les derniers calculs d'adéquation
    derniers_calculs = CalculAdequation.objects.order_by('-date_calcul')[:5]
    
    # Calcul des statistiques d'adéquation
    stats_adequation = CalculAdequation.objects.aggregate(
        moyenne=models.Avg('score_adequation'),
        total=models.Count('id'),
        valides=models.Count('id', filter=models.Q(statut_validation='valide')),
    )
    
    # Données de démonstration pour l'IA
    utilisateur_demo = Utilisateur.objects.filter(profil_type='personnel').first()
    poste_demo = Poste.objects.filter(est_actif=True).first()
    
    context = {
        'titre': 'Tableau de Bord Superviseur',
        'total_personnel': total_personnel,
        'total_postes': total_postes,
        'postes_actifs': postes_actifs,
        'moyenne_adequation': stats_adequation['moyenne'] or 0,
        'total_calculs': stats_adequation['total'] or 0,
        'calculs_valides': stats_adequation['valides'] or 0,
        'activites_recentes': activites_recentes,
        'derniers_calculs': derniers_calculs,
        'utilisateur_demo': utilisateur_demo,
        'poste_demo': poste_demo,
    }
    
    return render(request, 'tableau_bord/superviseur/accueil.html', context)

@login_required
@user_passes_test(est_superviseur)
def historique_activites(request):
    """Page détaillée de l'historique des activités avec recherche"""
    activites = get_recent_activities(request.user)
    
    # Gestion de la recherche
    query = request.GET.get('q')
    if query:
        activites = [act for act in activites if query.lower() in act['action'].lower() or 
                    query.lower() in act['details'].lower()]
    
    context = {
        'titre': 'Historique des Activités',
        'activites': activites,
        'query': query or '',
        'total_activites': len(activites)
    }
    
    return render(request, 'tableau_bord/superviseur/historique_activites.html', context)

def get_recent_activities(user):
    """Récupérer les activités récentes de l'utilisateur"""
    actions = [
        'Connexion au système',
        'Validation d\'affectation',
        'Génération de rapport',
        'Modification d\'utilisateur',
        'Création de poste',
        'Calcul d\'adéquation',
        'Export de données',
        'Modification de paramètres'
    ]
    
    details = [
        'Connexion réussie au tableau de bord',
        'Affectation #{} validée'.format(random.randint(100, 999)),
        'Rapport mensuel généré et exporté',
        'Profil utilisateur modifié avec succès',
        'Nouveau poste créé dans le système',
        'Calcul d\'adéquation effectué pour un utilisateur',
        'Export des données utilisateur au format CSV',
        'Paramètres de notification mis à jour'
    ]
    
    activites = []
    for i in range(20):  # 20 activités de test
        activites.append({
            'action': random.choice(actions),
            'details': random.choice(details),
            'date': datetime.now() - timedelta(hours=random.randint(0, 72)),
            # SOLUTION: Utilisez le bon identifiant selon votre modèle
            'utilisateur': f"{user.prenom} {user.nom}" if hasattr(user, 'prenom') and hasattr(user, 'nom') else str(user)
        })
    
    # Trier par date décroissante
    activites.sort(key=lambda x: x['date'], reverse=True)
    
    return activites

@login_required
@user_passes_test(est_superviseur)
def export_data(request):
    """Exporter les données utilisateur"""
    user = request.user
    data = {
        'profil': {
            'nom': user.nom,
            'prenom': user.prenom,
            'email': user.email,
            'telephone': user.telephone,
            'role': user.role,
        },
        'preferences': {
            'notifications': user.profile.email_notifications,
            'theme': user.profile.theme_preference,
            'langue': user.profile.language,
        },
        'date_export': timezone.now().isoformat()
    }
    
    response = JsonResponse(data, json_dumps_params={'indent': 2})
    response['Content-Disposition'] = f'attachment; filename="donnees_utilisateur_{user.id}.json"'
    return response

@login_required
@user_passes_test(est_superviseur)
def interface_ia(request):
    """Interface principale de l'IA pour le superviseur"""
    # Récupérer quelques données pour l'interface IA
    total_personnel = Utilisateur.objects.filter(profil_type='personnel').count()
    total_postes = Poste.objects.count()
    
    # Récupérer les dernières analyses IA
    derniers_calculs = CalculAdequation.objects.order_by('-date_calcul')[:5]
    
    context = {
        'titre': 'Interface Intelligence Artificielle',
        'total_personnel': total_personnel,
        'total_postes': total_postes,
        'derniers_calculs': derniers_calculs,
    }
    return render(request, 'tableau_bord/superviseur/interface_ia.html', context)

