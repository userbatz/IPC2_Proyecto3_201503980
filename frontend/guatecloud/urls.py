
from django.contrib import admin
from django.urls import path
from guatecloud.webapp import views
urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('configurar/', views.configurar, name='configurar'),
    path('consumos/', views.consumos, name='consumos'),
    path('operaciones/', views.operaciones, name='operaciones'),
    path('consultar/', views.consultar, name='consultar'),
    path('facturar/', views.facturar, name='facturar'),
    path('reportes/', views.reportes, name='reportes'),
    path('ayuda/', views.ayuda, name='ayuda'),
]
