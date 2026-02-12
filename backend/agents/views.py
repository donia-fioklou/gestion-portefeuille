from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .models import Agent
from .serializers import (
    AgentSerializer,
    AgentRegistrationSerializer,
    LoginSerializer
)


class AgentViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet pour gérer les agents (lecture seule)
    """
    queryset = Agent.objects.all()
    serializer_class = AgentSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Obtenir le profil de l'agent connecté"""
        try:
            agent = request.user.agent_profile
            serializer = AgentSerializer(agent)
            return Response(serializer.data)
        except Agent.DoesNotExist:
            return Response({
                'error': 'Profil agent non trouvé'
            }, status=status.HTTP_404_NOT_FOUND)


@swagger_auto_schema(
    method='post',
    operation_description="Créer un nouveau compte agent (réservé aux super-agents)",
    request_body=AgentRegistrationSerializer,
    responses={
        201: openapi.Response(
            description="Agent créé avec succès",
            examples={
                "application/json": {
                    "message": "Agent créé avec succès",
                    "agent": {
                        "id": 1,
                        "username": "agent001",
                        "email": "agent@example.com",
                        "matricule": "MAT001"
                    },
                    "tokens": {
                        "refresh": "...",
                        "access": "..."
                    }
                }
            }
        ),
        400: "Données invalides",
        403: "Accès refusé - Super-agent requis"
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def register_agent(request):
    """Créer un nouvel agent (réservé aux super-agents)"""
    # Vérifier que l'utilisateur est un super-agent
    try:
        agent = request.user.agent_profile
        if not agent.is_superagent:
            return Response({
                'error': 'Seuls les super-agents peuvent créer des agents'
            }, status=status.HTTP_403_FORBIDDEN)
    except Agent.DoesNotExist:
        return Response({
            'error': 'Vous devez être un super-agent pour créer des agents'
        }, status=status.HTTP_403_FORBIDDEN)
    
    serializer = AgentRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        agent = serializer.save()
        
        # Générer les tokens JWT
        refresh = RefreshToken.for_user(agent.user)
        
        return Response({
            'message': 'Agent créé avec succès',
            'agent': AgentSerializer(agent).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@swagger_auto_schema(
    method='post',
    operation_description="Connexion d'un agent",
    request_body=LoginSerializer,
    responses={
        200: openapi.Response(
            description="Connexion réussie",
            examples={
                "application/json": {
                    "message": "Connexion réussie",
                    "agent": {
                        "id": 1,
                        "username": "agent001",
                        "email": "agent@example.com",
                        "matricule": "MAT001"
                    },
                    "tokens": {
                        "refresh": "...",
                        "access": "..."
                    }
                }
            }
        ),
        401: "Identifiants invalides"
    }
)
@api_view(['POST'])
@permission_classes([AllowAny])
def login_agent(request):
    """Connexion d'un agent"""
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        
        user = authenticate(username=username, password=password)
        
        if user is not None:
            try:
                agent = user.agent_profile
                
                if not agent.est_actif:
                    return Response({
                        'error': 'Ce compte agent est désactivé'
                    }, status=status.HTTP_403_FORBIDDEN)
                
                # Générer les tokens JWT
                refresh = RefreshToken.for_user(user)
                
                return Response({
                    'message': 'Connexion réussie',
                    'agent': AgentSerializer(agent).data,
                    'tokens': {
                        'refresh': str(refresh),
                        'access': str(refresh.access_token),
                    }
                })
            except Agent.DoesNotExist:
                return Response({
                    'error': 'Cet utilisateur n\'est pas un agent'
                }, status=status.HTTP_403_FORBIDDEN)
        else:
            return Response({
                'error': 'Nom d\'utilisateur ou mot de passe incorrect'
            }, status=status.HTTP_401_UNAUTHORIZED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
