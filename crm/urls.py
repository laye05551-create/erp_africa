from django.urls import path
from . import views

urlpatterns = [
    path('prospects/', views.liste_prospects, name='liste_prospects'),
    path('prospects/ajouter/', views.ajouter_prospect, name='ajouter_prospect'),
    path('prospects/detail/<int:prospect_id>/', views.detail_prospect, name='detail_prospect'),
    path('prospects/convertir/<int:prospect_id>/', views.convertir_prospect, name='convertir_prospect'),
    path('prospects/supprimer/<int:prospect_id>/', views.supprimer_prospect, name='supprimer_prospect'),
]