from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.shortcuts import render, redirect

def custom_logout(request):
    logout(request)
    return redirect('/login/')

def home(request):
    if request.user.is_authenticated:
        return redirect('/dashboard/')
    return render(request, 'tableau_bord/accueil.html')

urlpatterns = [
    path('', home, name='login'),
    path('logout/', custom_logout, name='logout'),
    path('dashboard/', include('tableau_bord.urls')),
    path('facturation/', include('facturation.urls')),
    path('entreprises/', include('entreprises.urls')),
    path('erp-admin-secret/', admin.site.urls),
    path('stocks/', include('stocks.urls')),
    path('clients/', include('facturation.urls_clients')),
    path('factures/', include('facturation.urls_factures')),
    path('crm/', include('crm.urls')),
     path('marche-boubess/', include('marche_boubess.urls')),
    path('login/', auth_views.LoginView.as_view(
    template_name='registration/login.html'
), name='login_page'),
    path('comptabilite/', include('comptabilite.urls')),
]

from django.conf import settings
from django.conf.urls.static import static

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
 
handler404 = 'django.views.defaults.page_not_found'