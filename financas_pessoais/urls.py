from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),  # Interface de administração do Django
    path('', include('controle_financeiro.urls')),  # Inclui as URLs da aplicação de controle financeiro
]