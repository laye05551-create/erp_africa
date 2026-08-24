from auditlog.registry import auditlog
from django.db import models
from entreprises.models import Entreprise
from stocks.models import Produit


class CategorieMarche(models.Model):
    """Catégories du marketplace (indépendantes des catégories de stock)"""
    nom = models.CharField(max_length=100, unique=True)
    icone = models.CharField(max_length=50, blank=True, help_text="Nom d'icône Bootstrap, ex: bi-headphones")

    class Meta:
        verbose_name = "Catégorie Marché"
        verbose_name_plural = "Catégories Marché"
        ordering = ['nom']

    def __str__(self):
        return self.nom


class ProduitPublie(models.Model):
    """Un produit du module Stocks publié sur le marketplace public"""

    entreprise = models.ForeignKey(Entreprise, on_delete=models.CASCADE)
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE)
    categorie_marche = models.ForeignKey(CategorieMarche, on_delete=models.SET_NULL, null=True, blank=True)

    titre = models.CharField(max_length=200, help_text="Titre affiché sur le marketplace")
    description = models.TextField(blank=True)
    prix_affiche = models.DecimalField(max_digits=15, decimal_places=2)
    photo = models.ImageField(upload_to='marche_boubess/produits/', blank=True, null=True)

    actif = models.BooleanField(default=True, help_text="Décoche pour retirer temporairement de la vente")

    date_publication = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Produit Publié"
        verbose_name_plural = "Produits Publiés"
        ordering = ['-date_publication']

    def __str__(self):
        return f"{self.titre} — {self.entreprise.nom}"

    @property
    def lien_whatsapp(self):
        """Génère le lien wa.me avec message pré-rempli"""
        if not self.entreprise.whatsapp:
            return None
        numero = self.entreprise.whatsapp.replace(' ', '').replace('+', '')
        message = f"Bonjour, je suis intéressé(e) par : {self.titre}"
        import urllib.parse
        message_encode = urllib.parse.quote(message)
        return f"https://wa.me/{numero}?text={message_encode}"


auditlog.register(ProduitPublie)