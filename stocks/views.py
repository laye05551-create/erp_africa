from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.db.models import Q
from entreprises.models import MembreEntreprise, Entreprise
from .models import Produit, Categorie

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
        return None  # <--- C'était ici que manquait l'instruction !

@login_required
def liste_produits(request):
    entreprise = get_entreprise(request)
    if not entreprise:
        return redirect('/')
    role = get_role(request)
    if role not in ['AD', 'MA']:
        messages.error(request, 'Accès refusé.')
        return redirect('/dashboard/')
    
    recherche = request.GET.get('q', '')
    produits = Produit.objects.filter(entreprise=entreprise)
    
    if recherche:
        produits = produits.filter(
            Q(nom__icontains=recherche) | Q(code__icontains=recherche)
        )
    
    return render(request, 'stocks/produits.html', {
        'produits': produits,
        'entreprise': entreprise,
        'role': role,
        'recherche': recherche
    })

@login_required
def ajouter_produit(request):
    entreprise = get_entreprise(request)
    if not entreprise:
        return redirect('/')
    categories = Categorie.objects.filter(entreprise=entreprise)
    if request.method == 'POST':
        code = request.POST.get('code')
        nom = request.POST.get('nom')
        categorie_id = request.POST.get('categorie')
        prix_achat = request.POST.get('prix_achat')
        prix_vente = request.POST.get('prix_vente')
        stock_actuel = request.POST.get('stock_actuel')
        stock_minimum = request.POST.get('stock_minimum')
        unite = request.POST.get('unite')
        
        categorie = get_object_or_404(Categorie, id=categorie_id, entreprise=entreprise)
        
        Produit.objects.create(
            entreprise=entreprise,
            code=code,
            nom=nom,
            categorie=categorie,
            prix_achat=prix_achat,
            prix_vente=prix_vente,
            stock_actuel=stock_actuel,
            stock_minimum=stock_minimum,
            unite=unite,
        )
        messages.success(request, 'Produit ajouté avec succès !')
        return redirect('/stocks/')
    return render(request, 'stocks/ajouter_produit.html', {
        'categories': categories,
        'entreprise': entreprise
    })

@login_required
def liste_categories(request):
    entreprise = get_entreprise(request)
    if not entreprise:
        return redirect('/')
    categories = Categorie.objects.filter(entreprise=entreprise)
    return render(request, 'stocks/categories.html', {
        'categories': categories,
        'entreprise': entreprise
    })

@login_required
def ajouter_categorie(request):
    entreprise = get_entreprise(request)
    if not entreprise:
        return redirect('/')
    if request.method == 'POST':
        nom = request.POST.get('nom')
        description = request.POST.get('description')
        Categorie.objects.create(
            entreprise=entreprise,
            nom=nom,
            description=description,
        )
        messages.success(request, 'Catégorie ajoutée avec succès !')
        return redirect('/stocks/categories/')
    return render(request, 'stocks/ajouter_categorie.html', {
        'entreprise': entreprise
    })

@login_required
def modifier_produit(request, produit_id):
    entreprise = get_entreprise(request)
    if not entreprise:
        return redirect('/')
    produit = get_object_or_404(Produit, id=produit_id, entreprise=entreprise)
    categories = Categorie.objects.filter(entreprise=entreprise)
    
    if request.method == 'POST':
        produit.code = request.POST.get('code')
        produit.nom = request.POST.get('nom')
        produit.categorie = get_object_or_404(Categorie, id=request.POST.get('categorie'), entreprise=entreprise)
        produit.prix_achat = request.POST.get('prix_achat')
        produit.prix_vente = request.POST.get('prix_vente')
        produit.stock_actuel = request.POST.get('stock_actuel')
        produit.stock_minimum = request.POST.get('stock_minimum')
        produit.unite = request.POST.get('unite')
        produit.save()
        messages.success(request, 'Produit modifié avec succès !')
        return redirect('/stocks/')
    
    return render(request, 'stocks/modifier_produit.html', {
        'produit': produit,
        'categories': categories,
        'entreprise': entreprise
    })

@login_required
def supprimer_produit(request, produit_id):
    entreprise = get_entreprise(request)
    if not entreprise:
        return redirect('/')
    produit = get_object_or_404(Produit, id=produit_id, entreprise=entreprise)
    if request.method == 'POST':
        produit.delete()
        messages.success(request, 'Produit supprimé !')
        return redirect('/stocks/')
    return render(request, 'stocks/supprimer_produit.html', {
        'produit': produit,
        'entreprise': entreprise
    })

@login_required
def exporter_stocks_excel(request):
    entreprise = get_entreprise(request)
    if not entreprise:
        return redirect('/')

    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Stocks"

    header_font = Font(bold=True, color="FFFFFF", size=12)
    header_fill = PatternFill(start_color="1a1a2e", end_color="1a1a2e", fill_type="solid")
    headers = ['Code', 'Nom', 'Catégorie', 'Prix Achat', 'Prix Vente', 'Stock Actuel', 'Stock Minimum', 'Unité']

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')

    ws.column_dimensions['A'].width = 15
    ws.column_dimensions['B'].width = 25
    ws.column_dimensions['C'].width = 20
    ws.column_dimensions['D'].width = 15
    ws.column_dimensions['E'].width = 15
    ws.column_dimensions['F'].width = 15
    ws.column_dimensions['G'].width = 15
    ws.column_dimensions['H'].width = 12

    produits = Produit.objects.filter(entreprise=entreprise)

    for row, produit in enumerate(produits, 2):
        ws.cell(row=row, column=1, value=produit.code)
        ws.cell(row=row, column=2, value=produit.nom)
        ws.cell(row=row, column=3, value=produit.categorie.nom if produit.categorie else '')
        ws.cell(row=row, column=4, value=float(produit.prix_achat))
        ws.cell(row=row, column=5, value=float(produit.prix_vente))
        ws.cell(row=row, column=6, value=produit.stock_actuel)
        ws.cell(row=row, column=7, value=produit.stock_minimum)
        ws.cell(row=row, column=8, value=produit.unite)

        # Colorier en rouge clair les produits en rupture
        if produit.stock_actuel <= produit.stock_minimum:
            fill = PatternFill(start_color="F8D7DA", end_color="F8D7DA", fill_type="solid")
            for col in range(1, 9):
                ws.cell(row=row, column=col).fill = fill

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="Stocks_{entreprise.nom}.xlsx"'
    wb.save(response)
    return response