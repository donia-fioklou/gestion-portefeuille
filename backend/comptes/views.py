from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.exceptions import PermissionDenied
from django.db.models import Q
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .models import Client, Compte, Transaction
from .serializers import (
    ClientSerializer, 
    CompteSerializer, 
    CompteDetailSerializer,
    TransactionSerializer,
    DepotSerializer,
    RetraitSerializer,
    CreerClientAvecCompteSerializer
)


class ClientViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour gérer les clients
    
    Un agent ne peut voir que ses propres clients
    
    list: Lister tous les clients de l'agent connecté
    retrieve: Obtenir les détails d'un client
    create: Créer un nouveau client
    update: Mettre à jour un client
    partial_update: Mettre à jour partiellement un client
    destroy: Supprimer un client
    """
    queryset = Client.objects.all()
    serializer_class = ClientSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # Filtrer les clients par agent connecté
        user = self.request.user
        try:
            agent = user.agent_profile
            queryset = Client.objects.filter(agent=agent)
        except:
            queryset = Client.objects.none()
        
        # Recherche par nom, prénom ou email
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(nom__icontains=search) |
                Q(prenom__icontains=search) |
                Q(email__icontains=search) |
                Q(telephone__icontains=search)
            )
        
        return queryset
    
    def perform_create(self, serializer):
        # Assigner automatiquement l'agent connecté au client
        try:
            agent = self.request.user.agent_profile
            serializer.save(agent=agent)
        except:
            raise PermissionDenied("Vous devez être un agent pour créer un client")
    
    @swagger_auto_schema(
        operation_description="Obtenir tous les comptes d'un client spécifique",
        responses={200: CompteSerializer(many=True)}
    )
    @action(detail=True, methods=['get'])
    def comptes(self, request, pk=None):
        """Obtenir tous les comptes d'un client"""
        client = self.get_object()
        comptes = client.comptes.all()
        serializer = CompteSerializer(comptes, many=True)
        return Response(serializer.data)
    
    @swagger_auto_schema(
        operation_description="Créer un client avec un compte automatique (solde initial à 0)",
        request_body=CreerClientAvecCompteSerializer,
        responses={
            201: openapi.Response(
                description="Client et compte créés avec succès",
                examples={
                    "application/json": {
                        "message": "Client et compte créés avec succès",
                        "client": {"id": 1, "nom": "Doe", "prenom": "John"},
                        "compte": {"numero_compte": "CPT123456789", "solde": "0.00"}
                    }
                }
            ),
            400: "Données invalides"
        }
    )
    @action(detail=False, methods=['post'])
    def creer_avec_compte(self, request):
        """Créer un client avec un compte automatiquement"""
        try:
            agent = request.user.agent_profile
        except:
            return Response({
                'error': 'Vous devez être un agent pour créer un client'
            }, status=status.HTTP_403_FORBIDDEN)
        
        serializer = CreerClientAvecCompteSerializer(data=request.data)
        if serializer.is_valid():
            result = serializer.save(agent=agent)
            client = result['client']
            compte = result['compte']
            
            return Response({
                'message': 'Client et compte créés avec succès',
                'client': ClientSerializer(client).data,
                'compte': CompteSerializer(compte).data
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CompteViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour gérer les comptes
    
    Un agent ne peut voir que les comptes de ses clients
    
    list: Lister tous les comptes des clients de l'agent
    retrieve: Obtenir les détails d'un compte avec ses transactions
    create: Créer un nouveau compte pour un client
    update: Mettre à jour un compte
    partial_update: Mettre à jour partiellement un compte
    destroy: Supprimer un compte
    """
    queryset = Compte.objects.all()
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return CompteDetailSerializer
        return CompteSerializer
    
    def get_queryset(self):
        # Filtrer les comptes par agent connecté
        user = self.request.user
        try:
            agent = user.agent_profile
            queryset = Compte.objects.filter(client__agent=agent).select_related('client')
        except:
            queryset = Compte.objects.none()
        
        # Filtrer par client
        client_id = self.request.query_params.get('client', None)
        if client_id:
            queryset = queryset.filter(client_id=client_id)
        
        # Filtrer par statut
        est_actif = self.request.query_params.get('est_actif', None)
        if est_actif is not None:
            queryset = queryset.filter(est_actif=est_actif.lower() == 'true')
        
        # Recherche par numéro de compte
        numero = self.request.query_params.get('numero', None)
        if numero:
            queryset = queryset.filter(numero_compte__icontains=numero)
        
        return queryset
    
    @swagger_auto_schema(
        operation_description="Obtenir l'historique complet des transactions d'un compte",
        manual_parameters=[
            openapi.Parameter('limit', openapi.IN_QUERY, description="Limiter le nombre de transactions", type=openapi.TYPE_INTEGER)
        ]
    )
    @action(detail=True, methods=['get'])
    def transactions(self, request, pk=None):
        """Obtenir l'historique des transactions d'un compte"""
        compte = self.get_object()
        
        # Pagination optionnelle
        limit = request.query_params.get('limit', None)
        transactions = compte.transactions.all()
        
        if limit:
            try:
                limit = int(limit)
                transactions = transactions[:limit]
            except ValueError:
                pass
        
        serializer = TransactionSerializer(transactions, many=True)
        return Response({
            'compte': CompteSerializer(compte).data,
            'transactions': serializer.data,
            'total_transactions': compte.transactions.count()
        })
    
    @action(detail=True, methods=['post'])
    def activer(self, request, pk=None):
        """Activer un compte"""
        compte = self.get_object()
        compte.est_actif = True
        compte.save()
        return Response({
            'message': 'Compte activé avec succès',
            'compte': CompteSerializer(compte).data
        })
    
    @action(detail=True, methods=['post'])
    def desactiver(self, request, pk=None):
        """Désactiver un compte"""
        compte = self.get_object()
        compte.est_actif = False
        compte.save()
        return Response({
            'message': 'Compte désactivé avec succès',
            'compte': CompteSerializer(compte).data
        })


class TransactionViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet pour consulter les transactions (lecture seule)
    
    Un agent ne peut voir que les transactions de ses clients
    
    list: Lister toutes les transactions des clients de l'agent
    retrieve: Obtenir les détails d'une transaction
    """
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # Filtrer les transactions par agent connecté
        user = self.request.user
        try:
            agent = user.agent_profile
            queryset = Transaction.objects.filter(
                compte__client__agent=agent
            ).select_related('compte', 'compte__client')
        except:
            queryset = Transaction.objects.none()
        
        # Filtrer par compte
        compte_id = self.request.query_params.get('compte', None)
        if compte_id:
            queryset = queryset.filter(compte_id=compte_id)
        
        # Filtrer par type de transaction
        type_transaction = self.request.query_params.get('type', None)
        if type_transaction:
            queryset = queryset.filter(type_transaction=type_transaction.upper())
        
        # Filtrer par date
        date_debut = self.request.query_params.get('date_debut', None)
        date_fin = self.request.query_params.get('date_fin', None)
        
        if date_debut:
            queryset = queryset.filter(date_transaction__gte=date_debut)
        if date_fin:
            queryset = queryset.filter(date_transaction__lte=date_fin)
        
        return queryset
    
    @swagger_auto_schema(
        operation_description="Effectuer un dépôt sur un compte bancaire",
        request_body=DepotSerializer,
        responses={
            201: openapi.Response(
                description="Dépôt effectué avec succès",
                examples={
                    "application/json": {
                        "message": "Dépôt effectué avec succès",
                        "transaction": {"id": 1, "montant": "1000.00", "type_transaction": "DEPOT"},
                        "nouveau_solde": "1000.00"
                    }
                }
            ),
            400: "Données invalides"
        }
    )
    @action(detail=False, methods=['post'])
    def depot(self, request):
        """Effectuer un dépôt sur un compte"""
        serializer = DepotSerializer(data=request.data)
        if serializer.is_valid():
            transaction = serializer.save()
            return Response({
                'message': 'Dépôt effectué avec succès',
                'transaction': TransactionSerializer(transaction).data,
                'nouveau_solde': transaction.solde_apres
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @swagger_auto_schema(
        operation_description="Effectuer un retrait sur un compte bancaire (vérifie le solde disponible)",
        request_body=RetraitSerializer,
        responses={
            201: openapi.Response(
                description="Retrait effectué avec succès",
                examples={
                    "application/json": {
                        "message": "Retrait effectué avec succès",
                        "transaction": {"id": 2, "montant": "500.00", "type_transaction": "RETRAIT"},
                        "nouveau_solde": "500.00"
                    }
                }
            ),
            400: "Solde insuffisant ou données invalides"
        }
    )
    @action(detail=False, methods=['post'])
    def retrait(self, request):
        """Effectuer un retrait sur un compte"""
        serializer = RetraitSerializer(data=request.data)
        if serializer.is_valid():
            transaction = serializer.save()
            return Response({
                'message': 'Retrait effectué avec succès',
                'transaction': TransactionSerializer(transaction).data,
                'nouveau_solde': transaction.solde_apres
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
