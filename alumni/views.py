from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Count
from django.utils.crypto import get_random_string
from django.utils import timezone
from django.http import HttpResponse
import csv
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO
from .models import Ancien, Filiere, Diplome, Evenement
from .forms import AncienForm, ExperienceForm, ConnexionForm, PhotoProfilForm, EvenementForm

def is_admin(user):
    return user.is_staff

def accueil(request):
    total_anciens = Ancien.objects.count()
    total_filieres = Filiere.objects.count()
    
    # Statistiques par statut
    stats_statut = Ancien.objects.values('statut_actuel').annotate(
        total=Count('id')
    ).order_by('-total')
    
    # Statistiques par année
    stats_annee = Ancien.objects.values('annee_obtention').annotate(
        total=Count('id')
    ).order_by('-annee_obtention')[:5]
    
    # Récupérer les événements récents
    evenements = Evenement.objects.all().order_by('-date')[:3]
    
    context = {
        'total_anciens': total_anciens,
        'total_filieres': total_filieres,
        'stats_statut': stats_statut,
        'stats_annee': stats_annee,
        'evenements': evenements,
    }
    return render(request, 'alumni/accueil.html', context)

def liste_anciens(request):
    anciens = Ancien.objects.all().order_by('nom', 'prenom')
    
    # Filtres
    filiere_id = request.GET.get('filiere')
    annee = request.GET.get('annee')
    statut = request.GET.get('statut')
    
    if filiere_id:
        anciens = anciens.filter(diplome__filiere_id=filiere_id)
    
    if annee:
        anciens = anciens.filter(annee_obtention=annee)
    
    if statut:
        anciens = anciens.filter(statut_actuel=statut)
    
    # Listes pour les filtres
    filieres = Filiere.objects.all()
    annees = Ancien.objects.values_list('annee_obtention', flat=True).distinct().order_by('-annee_obtention')
    statuts = dict(Ancien.STATUT_CHOICES)
    
    context = {
        'anciens': anciens,
        'filieres': filieres,
        'annees': annees,
        'statuts': statuts,
        'filiere_selected': int(filiere_id) if filiere_id else None,
        'annee_selected': int(annee) if annee else None,
        'statut_selected': statut,
    }
    return render(request, 'alumni/liste_anciens.html', context)

def detail_ancien(request, ancien_id):
    ancien = get_object_or_404(Ancien, id=ancien_id)
    experiences = ancien.experiences.all().order_by('-date_debut')
    
    context = {
        'ancien': ancien,
        'experiences': experiences,
    }
    return render(request, 'alumni/detail_ancien.html', context)

@login_required
@user_passes_test(is_admin)
def ajouter_ancien(request):
    if request.method == 'POST':
        form = AncienForm(request.POST, request.FILES)
        if form.is_valid():
            # Créer un compte utilisateur pour l'étudiant
            # Utiliser le nom et prénom pour le nom d'utilisateur
            nom = form.cleaned_data['nom'].lower().replace(' ', '')
            prenom = form.cleaned_data['prenom'].lower().replace(' ', '')
            username = f"{prenom}.{nom}"
            
            # Vérifier si le nom d'utilisateur existe déjà
            if User.objects.filter(username=username).exists():
                username = f"{username}{get_random_string(3)}"
                
            password = get_random_string(8)  # Générer un mot de passe aléatoire
            
            user = User.objects.create_user(
                username=username,
                email=form.cleaned_data['email'],
                password=password,
                first_name=form.cleaned_data['prenom'],
                last_name=form.cleaned_data['nom']
            )
            
            # Créer le profil de l'ancien étudiant
            ancien = form.save(commit=False)
            ancien.user = user
            ancien.save()
            
            # Rediriger vers la page des identifiants générés
            context = {
                'ancien': ancien,
                'username': username,
                'password': password,
            }
            return render(request, 'alumni/identifiants_generes.html', context)
    else:
        form = AncienForm()
    
    context = {
        'form': form,
        'titre': 'Ajouter un étudiant',
    }
    return render(request, 'alumni/form_ancien.html', context)

@login_required
def modifier_ancien(request, ancien_id):
    ancien = get_object_or_404(Ancien, id=ancien_id)
    
    # Vérifier si l'utilisateur a le droit de modifier ce profil
    if not request.user.is_staff and (not hasattr(request.user, 'profil_ancien') or request.user.profil_ancien != ancien):
        messages.error(request, "Vous n'avez pas l'autorisation de modifier ce profil.")
        return redirect('detail_ancien', ancien_id=ancien.id)
    
    if request.method == 'POST':
        form = AncienForm(request.POST, request.FILES, instance=ancien)
        if form.is_valid():
            ancien = form.save()
            messages.success(request, f"Les informations de {ancien.prenom} {ancien.nom} ont été mises à jour.")
            return redirect('detail_ancien', ancien_id=ancien.id)
    else:
        form = AncienForm(instance=ancien)
    
    context = {
        'form': form,
        'ancien': ancien,
        'titre': 'Modifier les informations',
    }
    return render(request, 'alumni/form_ancien.html', context)

@login_required
def modifier_photo(request):
    try:
        ancien = request.user.profil_ancien
    except:
        messages.error(request, "Vous n'avez pas encore de profil.")
        return redirect('mon_profil')
    
    if request.method == 'POST':
        form = PhotoProfilForm(request.POST, request.FILES, instance=ancien)
        if form.is_valid():
            ancien = form.save()
            messages.success(request, "Votre photo de profil a été mise à jour avec succès.")
            return redirect('detail_ancien', ancien_id=ancien.id)
    else:
        form = PhotoProfilForm(instance=ancien)
    
    context = {
        'form': form,
        'ancien': ancien,
        'titre': 'Modifier votre photo de profil',
    }
    return render(request, 'alumni/form_photo.html', context)

@login_required
def ajouter_experience(request, ancien_id):
    ancien = get_object_or_404(Ancien, id=ancien_id)
    
    # Vérifier si l'utilisateur a le droit d'ajouter une expérience à ce profil
    if not request.user.is_staff and (not hasattr(request.user, 'profil_ancien') or request.user.profil_ancien != ancien):
        messages.error(request, "Vous n'avez pas l'autorisation d'ajouter une expérience à ce profil.")
        return redirect('detail_ancien', ancien_id=ancien.id)
    
    if request.method == 'POST':
        form = ExperienceForm(request.POST)
        if form.is_valid():
            experience = form.save(commit=False)
            experience.ancien = ancien
            experience.save()
            messages.success(request, "L'expérience professionnelle a été ajoutée avec succès.")
            return redirect('detail_ancien', ancien_id=ancien.id)
    else:
        form = ExperienceForm()
    
    context = {
        'form': form,
        'ancien': ancien,
        'titre': 'Ajouter une expérience professionnelle',
    }
    return render(request, 'alumni/form_experience.html', context)

def connexion(request):
    if request.method == 'POST':
        form = ConnexionForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Bienvenue, {user.username} !")
                return redirect('accueil')
            else:
                messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")
    else:
        form = ConnexionForm()
    
    return render(request, 'alumni/connexion.html', {'form': form})

def deconnexion(request):
    logout(request)
    messages.success(request, "Vous avez été déconnecté avec succès.")
    return redirect('accueil')

def mon_profil(request):
    if not request.user.is_authenticated:
        return redirect('connexion')
    
    try:
        ancien = request.user.profil_ancien
        return redirect('detail_ancien', ancien_id=ancien.id)
    except:
        # Si l'utilisateur n'a pas encore de profil
        messages.info(request, "Vous n'avez pas encore complété votre profil. Veuillez le faire maintenant.")
        return redirect('completer_profil')

@login_required
@login_required
@user_passes_test(is_admin)
def publier_evenement(request):
    if request.method == 'POST':
        form = EvenementForm(request.POST, request.FILES)
        if form.is_valid():
            evenement = form.save(commit=False)
            evenement.publie_par = request.user
            evenement.date_publication = timezone.now()
            evenement.save()
            messages.success(request, f"L'événement '{evenement.titre}' a été publié avec succès.")
            return redirect('accueil')
    else:
        form = EvenementForm()
    
    context = {
        'form': form,
        'titre': 'Publier un événement',
    }
    return render(request, 'alumni/form_evenement.html', context)

@login_required
@user_passes_test(is_admin)
def telecharger_liste_etudiants(request):
    format_type = request.GET.get('format', 'csv')
    
    # Récupérer tous les anciens étudiants
    anciens = Ancien.objects.all().order_by('nom', 'prenom')
    
    if format_type == 'pdf':
        # Créer un buffer pour stocker le PDF
        buffer = BytesIO()
        
        # Créer le document PDF
        doc = SimpleDocTemplate(buffer, pagesize=landscape(letter))
        elements = []
        
        # Styles
        styles = getSampleStyleSheet()
        title_style = styles['Heading1']
        
        # Titre
        elements.append(Paragraph("Liste des Anciens Étudiants", title_style))
        elements.append(Spacer(1, 20))
        
        # Données pour le tableau
        data = [['Nom', 'Prénom', 'Email', 'Téléphone', 'Diplôme', 'Année', 'Statut', 'Entreprise', 'Poste']]
        
        for ancien in anciens:
            data.append([
                ancien.nom,
                ancien.prenom,
                ancien.email,
                ancien.telephone or '',
                ancien.diplome.nom if ancien.diplome else '',
                str(ancien.annee_obtention),
                ancien.get_statut_actuel_display(),
                ancien.entreprise_actuelle or '',
                ancien.poste_actuel or ''
            ])
        
        # Créer le tableau
        table = Table(data)
        
        # Style du tableau
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        elements.append(table)
        
        # Générer le PDF
        doc.build(elements)
        
        # Préparer la réponse
        buffer.seek(0)
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="liste_etudiants.pdf"'
        
    else:  # CSV par défaut
        # Créer une réponse HTTP avec le type de contenu CSV
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="liste_etudiants.csv"'
        
        # Créer un writer CSV
        writer = csv.writer(response)
        
        # Écrire l'en-tête
        writer.writerow(['Nom', 'Prénom', 'Email', 'Téléphone', 'Diplôme', 'Année', 'Statut', 'Entreprise', 'Poste'])
        
        # Écrire les données
        for ancien in anciens:
            writer.writerow([
                ancien.nom,
                ancien.prenom,
                ancien.email,
                ancien.telephone or '',
                ancien.diplome.nom if ancien.diplome else '',
                ancien.annee_obtention,
                ancien.get_statut_actuel_display(),
                ancien.entreprise_actuelle or '',
                ancien.poste_actuel or ''
            ])
    
    return response

def completer_profil(request):
    # Vérifier si l'utilisateur a déjà un profil
    try:
        ancien = request.user.profil_ancien
        messages.info(request, "Vous avez déjà un profil. Vous pouvez le modifier ici.")
        return redirect('modifier_ancien', ancien_id=ancien.id)
    except:
        pass
    
    if request.method == 'POST':
        form = AncienForm(request.POST, request.FILES)
        if form.is_valid():
            ancien = form.save(commit=False)
            ancien.user = request.user
            ancien.save()
            messages.success(request, "Votre profil a été créé avec succès !")
            return redirect('detail_ancien', ancien_id=ancien.id)
    else:
        # Pré-remplir avec les informations de l'utilisateur
        form = AncienForm(initial={
            'nom': request.user.last_name,
            'prenom': request.user.first_name,
            'email': request.user.email,
        })
    
    context = {
        'form': form,
        'titre': 'Compléter votre profil',
    }
    return render(request, 'alumni/form_ancien.html', context)