from django.test import TestCase
from rest_framework.test import APITestCase
from rest_framework import status
from decimal import Decimal
from .models import Client, Compte, Transaction


class ClientModelTest(TestCase):
    """Tests pour le modèle Client"""
    
    def setUp(self):
        self.client_data = {
            'nom': 'Doe',
            'prenom': 'John',
            'email': 'john@example.com',
            'telephone': '+228 90 00 00 00'
        }
    
    def test_create_client(self):
        """Test de création d'un client"""
        client = Client.objects.create(**self.client_data)
        self.assertEqual(client.nom, 'Doe')
        self.assertEqual(client.email, 'john@example.com')
    
    def test_client_str(self):
        """Test de la représentation string du client"""
        client = Client.objects.create(**self.client_data)
        self.assertEqual(str(client), 'John Doe')


class CompteModelTest(TestCase):
    """Tests pour le modèle Compte"""
    
    def setUp(self):
        self.client = Client.objects.create(
            nom='Doe',
            prenom='John',
            email='john@example.com',
            telephone='+228 90 00 00 00',
            sexe='M',
            type_piece_identite='CNI',
            numero_piece_identite='CNI123456789'
        )
    
    def test_create_compte(self):
        """Test de création d'un compte"""
        compte = Compte.objects.create(client=self.client)
        self.assertEqual(compte.solde, Decimal('0.00'))
        self.assertTrue(compte.est_actif)
        self.assertIsNotNone(compte.numero_compte)
    
    def test_numero_compte_generation(self):
        """Test de la génération automatique du numéro de compte"""
        compte = Compte.objects.create(client=self.client)
        self.assertTrue(compte.numero_compte.startswith('CPT'))
        self.assertEqual(len(compte.numero_compte), 15)


class ClientAPITest(APITestCase):
    """Tests pour l'API Client"""
    
    def setUp(self):
        self.client_data = {
            'nom': 'Doe',
            'prenom': 'John',
            'email': 'john@example.com',
            'telephone': '+228 90 00 00 00',
            'sexe': 'M',
            'type_piece_identite': 'CNI',
            'numero_piece_identite': 'CNI123456789'
        }
    
    def test_create_client_avec_compte(self):
        """Test de création d'un client avec compte automatique"""
        response = self.client.post('/api/clients/creer_avec_compte/', self.client_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('client', response.data)
        self.assertIn('compte', response.data)
        self.assertEqual(response.data['compte']['solde'], '0.00')
    
    def test_list_clients(self):
        """Test de listage des clients"""
        Client.objects.create(**self.client_data)
        response = self.client.get('/api/clients/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_search_client(self):
        """Test de recherche de client"""
        Client.objects.create(**self.client_data)
        response = self.client.get('/api/clients/?search=john')
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class TransactionAPITest(APITestCase):
    """Tests pour les opérations financières"""
    
    def setUp(self):
        client = Client.objects.create(
            nom='Doe',
            sexe='M',
            type_piece_identite='CNI',
            numero_piece_identite='CNI123456789',
            prenom='John',
            email='john@example.com',
            telephone='+228 90 00 00 00'
        )
        self.compte = Compte.objects.create(client=client, solde=Decimal('1000.00'))
    
    def test_depot(self):
        """Test de dépôt"""
        data = {
            'compte': self.compte.id,
            'montant': '500.00',
            'description': 'Test dépôt'
        }
        response = self.client.post('/api/transactions/depot/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['nouveau_solde'], '1500.00')
    
    def test_retrait_valide(self):
        """Test de retrait avec solde suffisant"""
        data = {
            'compte': self.compte.id,
            'montant': '500.00',
            'description': 'Test retrait'
        }
        response = self.client.post('/api/transactions/retrait/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['nouveau_solde'], '500.00')
    
    def test_retrait_solde_insuffisant(self):
        """Test de retrait avec solde insuffisant"""
        data = {
            'compte': self.compte.id,
            'montant': '2000.00',
            'description': 'Test retrait impossible'
        }
        response = self.client.post('/api/transactions/retrait/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_list_transactions(self):
        """Test de listage des transactions"""
        response = self.client.get('/api/transactions/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
