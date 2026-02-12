from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Agent


class UserSerializer(serializers.ModelSerializer):
    """Serializer pour le modèle User"""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']


class AgentSerializer(serializers.ModelSerializer):
    """Serializer pour le modèle Agent"""
    user = UserSerializer(read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.CharField(source='user.email', read_only=True)
    full_name = serializers.SerializerMethodField()
    nombre_clients = serializers.SerializerMethodField()
    
    class Meta:
        model = Agent
        fields = [
            'id', 'user', 'username', 'email', 'full_name',
            'matricule', 'telephone', 'est_actif', 'is_superagent',
            'nombre_clients', 'date_creation', 'date_modification'
        ]
        read_only_fields = ['date_creation', 'date_modification', 'is_superagent']
    
    def get_full_name(self, obj):
        return obj.user.get_full_name() or obj.user.username
    
    def get_nombre_clients(self, obj):
        return obj.clients.count()


class AgentRegistrationSerializer(serializers.Serializer):
    """Serializer pour l'inscription d'un agent"""
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    matricule = serializers.CharField(max_length=20)
    telephone = serializers.CharField(max_length=20)
    
    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({
                "password": "Les mots de passe ne correspondent pas."
            })
        
        if User.objects.filter(username=data['username']).exists():
            raise serializers.ValidationError({
                "username": "Ce nom d'utilisateur existe déjà."
            })
        
        if User.objects.filter(email=data['email']).exists():
            raise serializers.ValidationError({
                "email": "Cet email est déjà utilisé."
            })
        
        if Agent.objects.filter(matricule=data['matricule']).exists():
            raise serializers.ValidationError({
                "matricule": "Ce matricule existe déjà."
            })
        
        return data
    
    def create(self, validated_data):
        # Retirer password_confirm
        validated_data.pop('password_confirm')
        
        # Extraire les données de l'agent
        matricule = validated_data.pop('matricule')
        telephone = validated_data.pop('telephone')
        password = validated_data.pop('password')
        
        # Créer l'utilisateur
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        
        # Créer le profil agent
        agent = Agent.objects.create(
            user=user,
            matricule=matricule,
            telephone=telephone
        )
        
        return agent


class LoginSerializer(serializers.Serializer):
    """Serializer pour la connexion"""
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
