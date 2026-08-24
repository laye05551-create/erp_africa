from auditlog.registry import auditlog
from django.db import models
from django.contrib.auth.models import User
from entreprises.models import Entreprise


class Prospect(models.Model):
    STATUT_CHOICES = [
        ('NO', 'Nouveau'),
        ('CO', 'Contacté'),
        ('NE', 'En négociation'),
        ('GA', 'Converti (Gagné)'),
        ('PE', 'Perdu'),
    ]

    SOURCE_CHOICES = [
        ('BA', 'Bouche-à-oreille'),
        ('RS', 'Réseaux sociaux'),
        ('SA', 'Salon / Événement'),
        ('SI', 'Site web'),
        ('AU', 'Autre'),
    ]

    entreprise = models.ForeignKey(Entreprise, on_delete=models.CASCADE)

    nom = models.CharField(max_length=200)
    societe = models.CharField(max_length=200, blank=True)
    telephone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    adresse = models.TextField(blank=True)

    statut = models.CharField(max_length=2, choices=STATUT_CHOICES, default='NO')
    source = models.CharField(max_length=2, choices=SOURCE_CHOICES, blank=True)

    assigne_a = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='prospects_assignes')

    # Rempli automatiquement si le prospect est converti en client
    client_converti = models.ForeignKey('facturation.Client', on_delete=models.SET_NULL, null=True, blank=True)

    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Prospect"
        verbose_name_plural = "Prospects"
        ordering = ['-date_creation']

    def __str__(self):
        return f"{self.nom} ({self.get_statut_display()})"

    @property
    def prochaine_interaction(self):
        """Retourne la prochaine interaction prévue (rappel le plus proche à venir)"""
        return self.interactions.filter(
            date_prochain_contact__isnull=False
        ).order_by('date_prochain_contact').first()


class InteractionProspect(models.Model):
    TYPE_CHOICES = [
        ('AP', 'Appel'),
        ('EM', 'Email'),
        ('RV', 'Rendez-vous'),
        ('AU', 'Autre'),
    ]

    prospect = models.ForeignKey(Prospect, on_delete=models.CASCADE, related_name='interactions')
    utilisateur = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    type_interaction = models.CharField(max_length=2, choices=TYPE_CHOICES, default='AP')
    note = models.TextField()

    date_interaction = models.DateTimeField(auto_now_add=True)
    date_prochain_contact = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = "Interaction"
        verbose_name_plural = "Interactions"
        ordering = ['-date_interaction']

    def __str__(self):
        return f"{self.get_type_interaction_display()} - {self.prospect.nom} - {self.date_interaction.strftime('%d/%m/%Y')}"


auditlog.register(Prospect)
auditlog.register(InteractionProspect)