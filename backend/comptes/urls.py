from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ClientViewSet, CompteViewSet, TransactionViewSet

# Créer un router pour les viewsets
router = DefaultRouter()
router.register(r'clients', ClientViewSet, basename='client')
router.register(r'comptes', CompteViewSet, basename='compte')
router.register(r'transactions', TransactionViewSet, basename='transaction')

urlpatterns = [
    path('', include(router.urls)),
]
