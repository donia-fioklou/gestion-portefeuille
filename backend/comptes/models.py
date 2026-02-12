from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal
import uuid


class Client(models.Model):
    """Modèle représentant un client de la banque"""
    
    SEXE_CHOICES = [
        ('M', 'Masculin'),
        ('F', 'Féminin'),
        ('A', 'Autre'),
    ]
    
    TYPE_PIECE_CHOICES = [
        ('CNI', 'Carte Nationale d\'Identité'),
        ('PASSPORT', 'Passeport'),
    ]
    
    agent = models.ForeignKey('agents.Agent', on_delete=models.PROTECT, related_name='clients', null=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20)
    sexe = models.CharField(max_length=1, choices=SEXE_CHOICES)
    type_piece_identite = models.CharField(max_length=10, choices=TYPE_PIECE_CHOICES)
    numero_piece_identite = models.CharField(max_length=50, unique=True)
    adresse = models.TextField(blank=True, null=True)
    date_naissance = models.DateField(blank=True, null=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Client"
        verbose_name_plural = "Clients"
        ordering = ['-date_creation']

    def __str__(self):
        return f"{self.prenom} {self.nom}"


class Compte(models.Model):
    """Modèle représentant un compte bancaire"""
    numero_compte = models.CharField(max_length=20, unique=True, editable=False)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='comptes')
    solde = models.DecimalField(
        max_digits=15, 
        decimal_places=2, 
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    est_actif = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Compte"
        verbose_name_plural = "Comptes"
        ordering = ['-date_creation']

    def __str__(self):
        return f"Compte {self.numero_compte} - {self.client}"

    def save(self, *args, **kwargs):
        if not self.numero_compte:
            # Générer un numéro de compte unique
            self.numero_compte = self._generer_numero_compte()
        super().save(*args, **kwargs)

    def _generer_numero_compte(self):
        """Génère un numéro de compte unique"""
        return f"CPT{uuid.uuid4().hex[:12].upper()}"


class Transaction(models.Model):
    """Modèle représentant une transaction financière"""
    
    TYPE_CHOICES = [
        ('DEPOT', 'Dépôt'),
        ('RETRAIT', 'Retrait'),
    ]
    
    compte = models.ForeignKey(Compte, on_delete=models.CASCADE, related_name='transactions')
    type_transaction = models.CharField(max_length=10, choices=TYPE_CHOICES)
    montant = models.DecimalField(
        max_digits=15, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    solde_avant = models.DecimalField(max_digits=15, decimal_places=2)
    solde_apres = models.DecimalField(max_digits=15, decimal_places=2)
    description = models.TextField(blank=True, null=True)
    date_transaction = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Transaction"
        verbose_name_plural = "Transactions"
        ordering = ['-date_transaction']

    def __str__(self):
        return f"{self.type_transaction} - {self.montant} - {self.compte.numero_compte}"
