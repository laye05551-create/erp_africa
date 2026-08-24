from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from entreprises.models import MembreEntreprise, Entreprise
from facturation.models import Client
from .models import Prospect, InteractionProspect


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


def check_acces_crm(request):
    """Seuls Admin et Commercial peuvent accéder au CRM"""
    role = get_role(request)
    return role in ['AD', 'CM']


@login_required
def liste_prospects(request):
    entreprise = get_entreprise(request)
    if not entreprise:
        return redirect('/')

    if not check_acces_crm(request):
        messages.error(request, 'Accès refusé.')
        return redirect('/dashboard/')

    statut_filtre = request.GET.get('statut', '')
    recherche = request.GET.get('q', '')

    prospects = Prospect.objects.filter(entreprise=entreprise)

    if statut_filtre:
        prospects = prospects.filter(statut=statut_filtre)

    if recherche:
        prospects = prospects.filter(nom__icontains=recherche) | prospects.filter(societe__icontains=recherche)

    return render(request, 'crm/prospects.html', {
        'prospects': prospects,
        'entreprise': entreprise,
        'statut_filtre': statut_filtre,
        'recherche': recherche,
        'statuts': Prospect.STATUT_CHOICES,
    })


@login_required
def ajouter_prospect(request):
    entreprise = get_entreprise(request)
    if not entreprise:
        return redirect('/')

    if not check_acces_crm(request):
        messages.error(request, 'Accès refusé.')
        return redirect('/dashboard/')

    if request.method == 'POST':
        Prospect.objects.create(
            entreprise=entreprise,
            nom=request.POST.get('nom', '').strip(),
            societe=request.POST.get('societe', '').strip(),
            telephone=request.POST.get('telephone', '').strip(),
            email=request.POST.get('email', '').strip(),
            adresse=request.POST.get('adresse', '').strip(),
            source=request.POST.get('source', ''),
            assigne_a=request.user,
        )
        messages.success(request, 'Prospect ajouté avec succès !')
        return redirect('/crm/prospects/')

    return render(request, 'crm/ajouter_prospect.html', {
        'entreprise': entreprise,
        'sources': Prospect.SOURCE_CHOICES,
    })


@login_required
def detail_prospect(request, prospect_id):
    entreprise = get_entreprise(request)
    if not entreprise:
        return redirect('/')

    if not check_acces_crm(request):
        messages.error(request, 'Accès refusé.')
        return redirect('/dashboard/')

    prospect = get_object_or_404(Prospect, id=prospect_id, entreprise=entreprise)
    interactions = prospect.interactions.all()

    if request.method == 'POST':
        # Ajouter une nouvelle interaction
        InteractionProspect.objects.create(
            prospect=prospect,
            utilisateur=request.user,
            type_interaction=request.POST.get('type_interaction'),
            note=request.POST.get('note', '').strip(),
            date_prochain_contact=request.POST.get('date_prochain_contact') or None,
        )

        # Changer le statut si fourni
        nouveau_statut = request.POST.get('statut')
        if nouveau_statut and nouveau_statut != prospect.statut:
            prospect.statut = nouveau_statut
            prospect.save()

        messages.success(request, 'Interaction enregistrée !')
        return redirect('/crm/prospects/detail/' + str(prospect.id) + '/')

    return render(request, 'crm/detail_prospect.html', {
        'prospect': prospect,
        'interactions': interactions,
        'entreprise': entreprise,
        'types_interaction': InteractionProspect.TYPE_CHOICES,
        'statuts': Prospect.STATUT_CHOICES,
    })


@login_required
def convertir_prospect(request, prospect_id):
    entreprise = get_entreprise(request)
    if not entreprise:
        return redirect('/')

    if not check_acces_crm(request):
        messages.error(request, 'Accès refusé.')
        return redirect('/dashboard/')

    prospect = get_object_or_404(Prospect, id=prospect_id, entreprise=entreprise)

    if prospect.statut == 'GA':
        messages.info(request, 'Ce prospect a déjà été converti en client.')
        return redirect('/crm/prospects/detail/' + str(prospect.id) + '/')

    if request.method == 'POST':
        # Créer le client à partir des infos du prospect
        client = Client.objects.create(
            entreprise=entreprise,
            nom=prospect.societe or prospect.nom,
            telephone=prospect.telephone,
            email=prospect.email,
            adresse=prospect.adresse,
        )

        prospect.statut = 'GA'
        prospect.client_converti = client
        prospect.save()

        # Enregistrer l'interaction de conversion
        InteractionProspect.objects.create(
            prospect=prospect,
            utilisateur=request.user,
            type_interaction='AU',
            note=f'Prospect converti en client : {client.nom}',
        )

        messages.success(request, f'🎉 {prospect.nom} a été converti en client avec succès !')
        return redirect('/clients/')

    return render(request, 'crm/confirmer_conversion.html', {
        'prospect': prospect,
        'entreprise': entreprise,
    })


@login_required
def supprimer_prospect(request, prospect_id):
    entreprise = get_entreprise(request)
    if not entreprise:
        return redirect('/')

    if not check_acces_crm(request):
        messages.error(request, 'Accès refusé.')
        return redirect('/dashboard/')

    prospect = get_object_or_404(Prospect, id=prospect_id, entreprise=entreprise)

    if request.method == 'POST':
        prospect.delete()
        messages.success(request, 'Prospect supprimé.')
        return redirect('/crm/prospects/')

    return render(request, 'crm/supprimer_prospect.html', {
        'prospect': prospect,
        'entreprise': entreprise,
    })