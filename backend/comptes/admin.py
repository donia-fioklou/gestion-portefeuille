from django.contrib import admin
from .models import Client, Compte, Transaction


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['id', 'nom', 'prenom', 'email', 'telephone', 'sexe', 'type_piece_identite', 'numero_piece_identite', 'date_creation']
    search_fields = ['nom', 'prenom', 'email', 'telephone', 'numero_piece_identite']
    list_filter = ['sexe', 'type_piece_identite', 'date_creation']


@admin.register(Compte)
class CompteAdmin(admin.ModelAdmin):
    list_display = ['numero_compte', 'client', 'solde', 'est_actif', 'date_creation']
    search_fields = ['numero_compte', 'client__nom', 'client__prenom']
    list_filter = ['est_actif', 'date_creation']
    readonly_fields = ['numero_compte', 'date_creation']


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['id', 'compte', 'type_transaction', 'montant', 'date_transaction']
    search_fields = ['compte__numero_compte', 'description']
    list_filter = ['type_transaction', 'date_transaction']
    readonly_fields = ['date_transaction']
