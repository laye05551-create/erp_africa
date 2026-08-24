from django.urls import path
from . import views

urlpatterns = [
    # Pages publiques
    path('', views.catalogue, name='catalogue_marche'),
    path('produit/<int:produit_publie_id>/', views.fiche_produit, name='fiche_produit'),

    # Gestion côté entreprise
    path('ma-boutique/', views.ma_boutique, name='ma_boutique'),
    path('publier/', views.publier_produit, name='publier_produit'),
    path('retirer/<int:produit_publie_id>/', views.retirer_produit, name='retirer_produit'),
    path('parametres/', views.parametres_boutique, name='parametres_boutique'),
]