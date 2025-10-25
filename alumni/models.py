from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

class Evenement(models.Model):
    titre = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateTimeField()
    lieu = models.CharField(max_length=200)
    image = models.ImageField(upload_to='evenements/', blank=True, null=True)
    date_publication = models.DateTimeField(default=timezone.now)
    publie_par = models.ForeignKey(User, on_delete=models.CASCADE, related_name='evenements')
    
    def __str__(self):
        return self.titre
        
    class Meta:
        ordering = ['-date']
        verbose_name = "Événement"
        verbose_name_plural = "Événements"

class Filiere(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return self.nom

class Diplome(models.Model):
    NIVEAU_CHOICES = [
        ('licence', 'Licence'),
        ('master', 'Master'),
        ('doctorat', 'Doctorat'),
        ('autre', 'Autre'),
    ]
    
    nom = models.CharField(max_length=100)
    niveau = models.CharField(max_length=20, choices=NIVEAU_CHOICES)
    filiere = models.ForeignKey(Filiere, on_delete=models.CASCADE, related_name='diplomes')
    
    def __str__(self):
        return f"{self.nom} ({self.get_niveau_display()})"

class Ancien(models.Model):
    SEXE_CHOICES = [
        ('M', 'Masculin'),
        ('F', 'Féminin'),
    ]
    
    STATUT_CHOICES = [
        ('emploi', 'En emploi'),
        ('recherche', 'En recherche d\'emploi'),
        ('etudes', 'En poursuite d\'études'),
        ('autre', 'Autre'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True, related_name='profil_ancien')
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    sexe = models.CharField(max_length=1, choices=SEXE_CHOICES)
    date_naissance = models.DateField()
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20, blank=True, null=True)
    adresse = models.TextField(blank=True, null=True)
    photo = models.ImageField(upload_to='photos_anciens/', blank=True, null=True)
    
    diplome = models.ForeignKey(Diplome, on_delete=models.CASCADE, related_name='anciens')
    annee_obtention = models.IntegerField()
    
    statut_actuel = models.CharField(max_length=20, choices=STATUT_CHOICES)
    entreprise_actuelle = models.CharField(max_length=100, blank=True, null=True)
    poste_actuel = models.CharField(max_length=100, blank=True, null=True)
    
    date_inscription = models.DateTimeField(default=timezone.now)
    derniere_mise_a_jour = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.prenom} {self.nom} ({self.diplome}, {self.annee_obtention})"

class Experience(models.Model):
    ancien = models.ForeignKey(Ancien, on_delete=models.CASCADE, related_name='experiences')
    entreprise = models.CharField(max_length=100)
    poste = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    date_debut = models.DateField()
    date_fin = models.DateField(blank=True, null=True)
    est_actuel = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.poste} chez {self.entreprise}"