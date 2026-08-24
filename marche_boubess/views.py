from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from entreprises.models import MembreEntreprise, Entreprise
from stocks.models import Produit
from .models import ProduitPublie, CategorieMarche


def get_entreprise(request):
    if request.user.is_superuser:
        return Entreprise.objects.order_by('id').first()
    try:
        membre = MembreEntreprise.objects.get(user=request.user)
        if not membre.actif:
            return None
        return membre.entreprise
    except MembreEntreprise.DoesNotExist:
        return None


def get_role(request):
    if request.user.is_superuser:
        return 'AD'
    try:
        membre = MembreEntreprise.objects.get(user=request.user)
        return membre.role
    except MembreEntreprise.DoesNotExist:
        return None


# ============================================
# PAGES PUBLIQUES (accessibles sans connexion)
# ============================================

def catalogue(request):
    """Catalogue public — tous les produits publiés, toutes entreprises confondues"""
    recherche = request.GET.get('q', '')
    categorie_id = request.GET.get('categorie', '')

    produits = ProduitPublie.objects.filter(actif=True)

    if recherche:
        produits = produits.filter(titre__icontains=recherche) | produits.filter(description__icontains=recherche)

    if categorie_id:
        produits = produits.filter(categorie_marche_id=categorie_id)

    categories = CategorieMarche.objects.all()

    return render(request, 'marche_boubess/catalogue.html', {
        'produits': produits,
        'categories': categories,
        'recherche': recherche,
        'categorie_id': categorie_id,
    })


def fiche_produit(request, produit_publie_id):
    """Fiche détail d'un produit publié — avec contact WhatsApp et badges paiement"""
    produit_publie = get_object_or_404(ProduitPublie, id=produit_publie_id, actif=True)

    return render(request, 'marche_boubess/fiche_produit.html', {
        'produit_publie': produit_publie,
    })


# ============================================
# GESTION CÔTÉ ENTREPRISE (connecté)
# ============================================

@login_required
def ma_boutique(request):
    """Liste des produits publiés par l'entreprise connectée"""
    entreprise = get_entreprise(request)
    if not entreprise:
        return redirect('/')

    role = get_role(request)
    if role not in ['AD', 'CM']:
        messages.error(request, 'Accès refusé.')
        return redirect('/dashboard/')

    produits_publies = ProduitPublie.objects.filter(entreprise=entreprise)

    return render(request, 'marche_boubess/ma_boutique.html', {
        'produits_publies': produits_publies,
        'entreprise': entreprise,
    })


@login_required
def publier_produit(request):
    """Publier un nouveau produit sur le marketplace, depuis les Stocks"""
    entreprise = get_entreprise(request)
    if not entreprise:
        return redirect('/')

    role = get_role(request)
    if role not in ['AD', 'CM']:
        messages.error(request, 'Accès refusé.')
        return redirect('/dashboard/')

    produits_stock = Produit.objects.filter(entreprise=entreprise)
    categories = CategorieMarche.objects.all()

    if request.method == 'POST':
        produit_id = request.POST.get('produit')
        produit = get_object_or_404(Produit, id=produit_id, entreprise=entreprise)

        ProduitPublie.objects.create(
            entreprise=entreprise,
            produit=produit,
            categorie_marche_id=request.POST.get('categorie_marche') or None,
            titre=request.POST.get('titre', '').strip(),
            description=request.POST.get('description', '').strip(),
            prix_affiche=request.POST.get('prix_affiche'),
            photo=request.FILES.get('photo'),
        )

        messages.success(request, 'Produit publié sur le marketplace !')
        return redirect('/marche-boubess/ma-boutique/')

    return render(request, 'marche_boubess/publier_produit.html', {
        'produits_stock': produits_stock,
        'categories': categories,
        'entreprise': entreprise,
    })


@login_required
def retirer_produit(request, produit_publie_id):
    """Retirer (désactiver) un produit du marketplace"""
    entreprise = get_entreprise(request)
    if not entreprise:
        return redirect('/')

    produit_publie = get_object_or_404(ProduitPublie, id=produit_publie_id, entreprise=entreprise)

    if request.method == 'POST':
        produit_publie.actif = False
        produit_publie.save()
        messages.success(request, 'Produit retiré du marketplace.')
        return redirect('/marche-boubess/ma-boutique/')

    return render(request, 'marche_boubess/retirer_produit.html', {
        'produit_publie': produit_publie,
        'entreprise': entreprise,
    })


@login_required
def parametres_boutique(request):
    """Configurer WhatsApp, Wave, Orange Money pour l'entreprise"""
    entreprise = get_entreprise(request)
    if not entreprise:
        return redirect('/')

    role = get_role(request)
    if role != 'AD':
        messages.error(request, 'Accès refusé — Administrateur uniquement.')
        return redirect('/dashboard/')

    if request.method == 'POST':
        entreprise.whatsapp = request.POST.get('whatsapp', '').strip()
        entreprise.accepte_wave = request.POST.get('accepte_wave') == 'on'
        entreprise.numero_wave = request.POST.get('numero_wave', '').strip()
        entreprise.accepte_orange_money = request.POST.get('accepte_orange_money') == 'on'
        entreprise.numero_orange_money = request.POST.get('numero_orange_money', '').strip()
        entreprise.save()

        messages.success(request, 'Paramètres de la boutique mis à jour !')
        return redirect('/marche-boubess/parametres/')

    return render(request, 'marche_boubess/parametres_boutique.html', {
        'entreprise': entreprise,
    })