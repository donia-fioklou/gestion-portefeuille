from rest_framework import serializers
from .models import Client, Compte, Transaction
from decimal import Decimal
from django.db import transaction as db_transaction


class ClientSerializer(serializers.ModelSerializer):
    """Serializer pour le modèle Client"""
    nombre_comptes = serializers.SerializerMethodField()
    
    class Meta:
        model = Client
        fields = [
            'id', 'nom', 'prenom', 'email', 'telephone', 
            'sexe', 'type_piece_identite', 'numero_piece_identite',
            'adresse', 'date_naissance', 'date_creation', 
            'date_modification', 'nombre_comptes'
        ]
        read_only_fields = ['date_creation', 'date_modification']
    
    def get_nombre_comptes(self, obj):
        return obj.comptes.count()
    
    def validate_email(self, value):
        """Vérifier que l'email n'existe pas déjà lors de la mise à jour"""
        if self.instance:
            # Mise à jour - exclure l'instance actuelle
            if Client.objects.filter(email=value).exclude(pk=self.instance.pk).exists():
                raise serializers.ValidationError("Un client avec cet email existe déjà.")
        else:
            # Création
            if Client.objects.filter(email=value).exists():
                raise serializers.ValidationError("Un client avec cet email existe déjà.")
        return value
    
    def validate_telephone(self, value):
        """Vérifier que le téléphone n'existe pas déjà lors de la mise à jour"""
        if self.instance:
            # Mise à jour - exclure l'instance actuelle
            if Client.objects.filter(telephone=value).exclude(pk=self.instance.pk).exists():
                raise serializers.ValidationError("Un client avec ce numéro de téléphone existe déjà.")
        else:
            # Création
            if Client.objects.filter(telephone=value).exists():
                raise serializers.ValidationError("Un client avec ce numéro de téléphone existe déjà.")
        return value
    
    def validate_numero_piece_identite(self, value):
        """Vérifier que le numéro de pièce d'identité n'existe pas déjà lors de la mise à jour"""
        if self.instance:
            # Mise à jour - exclure l'instance actuelle
            if Client.objects.filter(numero_piece_identite=value).exclude(pk=self.instance.pk).exists():
                raise serializers.ValidationError("Un client avec ce numéro de pièce d'identité existe déjà.")
        else:
            # Création
            if Client.objects.filter(numero_piece_identite=value).exists():
                raise serializers.ValidationError("Un client avec ce numéro de pièce d'identité existe déjà.")
        return value


class CompteSerializer(serializers.ModelSerializer):
    """Serializer pour le modèle Compte"""
    client_nom = serializers.CharField(source='client.nom', read_only=True)
    client_prenom = serializers.CharField(source='client.prenom', read_only=True)
    client_email = serializers.CharField(source='client.email', read_only=True)
    
    class Meta:
        model = Compte
        fields = [
            'id', 'numero_compte', 'client', 'client_nom', 
            'client_prenom', 'client_email', 'solde', 'est_actif', 
            'date_creation', 'date_modification'
        ]
        read_only_fields = ['numero_compte', 'solde', 'date_creation', 'date_modification']


class CompteDetailSerializer(serializers.ModelSerializer):
    """Serializer détaillé pour le compte avec les dernières transactions"""
    client = ClientSerializer(read_only=True)
    dernieres_transactions = serializers.SerializerMethodField()
    
    class Meta:
        model = Compte
        fields = [
            'id', 'numero_compte', 'client', 'solde', 'est_actif', 
            'date_creation', 'date_modification', 'dernieres_transactions'
        ]
        read_only_fields = ['numero_compte', 'solde', 'date_creation', 'date_modification']
    
    def get_dernieres_transactions(self, obj):
        transactions = obj.transactions.all()[:10]
        return TransactionSerializer(transactions, many=True).data


class TransactionSerializer(serializers.ModelSerializer):
    """Serializer pour le modèle Transaction"""
    compte_numero = serializers.CharField(source='compte.numero_compte', read_only=True)
    
    class Meta:
        model = Transaction
        fields = [
            'id', 'compte', 'compte_numero', 'type_transaction', 
            'montant', 'solde_avant', 'solde_apres', 
            'description', 'date_transaction'
        ]
        read_only_fields = ['solde_avant', 'solde_apres', 'date_transaction']


class DepotSerializer(serializers.Serializer):
    """Serializer pour effectuer un dépôt"""
    compte = serializers.PrimaryKeyRelatedField(queryset=Compte.objects.filter(est_actif=True))
    montant = serializers.DecimalField(max_digits=15, decimal_places=2, min_value=Decimal('0.01'))
    description = serializers.CharField(required=False, allow_blank=True)
    
    def validate_montant(self, value):
        if value <= 0:
            raise serializers.ValidationError("Le montant doit être supérieur à 0.")
        return value
    
    def create(self, validated_data):
        compte = validated_data['compte']
        montant = validated_data['montant']
        description = validated_data.get('description', '')
        
        with db_transaction.atomic():
            # Verrouiller le compte pour éviter les problèmes de concurrence
            compte = Compte.objects.select_for_update().get(pk=compte.pk)
            
            solde_avant = compte.solde
            compte.solde += montant
            compte.save()
            
            # Créer la transaction
            transaction = Transaction.objects.create(
                compte=compte,
                type_transaction='DEPOT',
                montant=montant,
                solde_avant=solde_avant,
                solde_apres=compte.solde,
                description=description
            )
        
        return transaction


class RetraitSerializer(serializers.Serializer):
    """Serializer pour effectuer un retrait"""
    compte = serializers.PrimaryKeyRelatedField(queryset=Compte.objects.filter(est_actif=True))
    montant = serializers.DecimalField(max_digits=15, decimal_places=2, min_value=Decimal('0.01'))
    description = serializers.CharField(required=False, allow_blank=True)
    
    def validate(self, data):
        compte = data['compte']
        montant = data['montant']
        
        if montant <= 0:
            raise serializers.ValidationError({"montant": "Le montant doit être supérieur à 0."})
        
        if compte.solde < montant:
            raise serializers.ValidationError({
                "montant": f"Solde insuffisant. Solde actuel: {compte.solde}"
            })
        
        return data
    
    def create(self, validated_data):
        compte = validated_data['compte']
        montant = validated_data['montant']
        description = validated_data.get('description', '')
        
        with db_transaction.atomic():
            # Verrouiller le compte pour éviter les problèmes de concurrence
            compte = Compte.objects.select_for_update().get(pk=compte.pk)
            
            # Vérifier à nouveau le solde après le verrouillage
            if compte.solde < montant:
                raise serializers.ValidationError({
                    "montant": f"Solde insuffisant. Solde actuel: {compte.solde}"
                })
            
            solde_avant = compte.solde
            compte.solde -= montant
            compte.save()
            
            # Créer la transaction
            transaction = Transaction.objects.create(
                compte=compte,
                type_transaction='RETRAIT',
                montant=montant,
                solde_avant=solde_avant,
                solde_apres=compte.solde,
                description=description
            )
        
        return transaction


class CreerClientAvecCompteSerializer(serializers.Serializer):
    """Serializer pour créer un client avec son compte automatiquement"""
    nom = serializers.CharField(max_length=100)
    prenom = serializers.CharField(max_length=100)
    email = serializers.EmailField()
    telephone = serializers.CharField(max_length=20)
    sexe = serializers.ChoiceField(choices=[('M', 'Masculin'), ('F', 'Féminin'), ('A', 'Autre')])
    type_piece_identite = serializers.ChoiceField(choices=[('CNI', 'Carte Nationale d\'Identité'), ('PASSPORT', 'Passeport')])
    numero_piece_identite = serializers.CharField(max_length=50)
    adresse = serializers.CharField(required=False, allow_blank=True)
    date_naissance = serializers.DateField(required=False, allow_null=True)
    
    def validate_email(self, value):
        """Vérifier que l'email n'existe pas déjà"""
        if Client.objects.filter(email=value).exists():
            raise serializers.ValidationError("Un client avec cet email existe déjà.")
        return value
    
    def validate_telephone(self, value):
        """Vérifier que le téléphone n'existe pas déjà"""
        if Client.objects.filter(telephone=value).exists():
            raise serializers.ValidationError("Un client avec ce numéro de téléphone existe déjà.")
        return value
    
    def validate_numero_piece_identite(self, value):
        """Vérifier que le numéro de pièce d'identité n'existe pas déjà"""
        if Client.objects.filter(numero_piece_identite=value).exists():
            raise serializers.ValidationError("Un client avec ce numéro de pièce d'identité existe déjà.")
        return value
    
    def create(self, validated_data):
        # Récupérer l'agent depuis le contexte
        agent = validated_data.pop('agent', None)
        
        with db_transaction.atomic():
            # Créer le client
            client = Client.objects.create(agent=agent, **validated_data)
            
            # Créer automatiquement un compte avec solde initial à 0
            compte = Compte.objects.create(
                client=client,
                solde=Decimal('0.00')
            )
        
        return {
            'client': client,
            'compte': compte
        }
