from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from account.models import Account
from budget.models import Budget
from category.models import Category
from category.serializers import CategorySerializer


class CategoryModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cat_user', password='test123')

    def test_category_creation(self):
        category = Category.objects.create(
            name='Groceries', description='Food and household items', user=self.user
        )
        self.assertEqual(category.name, 'Groceries')
        self.assertEqual(category.description, 'Food and household items')
        self.assertEqual(str(category), 'Groceries')

    def test_category_budget_relationship(self):
        account = Account.objects.create(
            name_account='Rel Account', balance=Decimal('2000.00'), user=self.user
        )
        budget = Budget.objects.create(
            name='Entertainment Budget',
            total_amount=Decimal('200.00'),
            account=account,
            start_date=date.today(),
            end_date=date.today() + timedelta(days=30),
            user=self.user,
        )
        category = Category.objects.create(name='Movies', user=self.user, budget=budget)
        self.assertEqual(category.budget, budget)
        self.assertIn(category, budget.categories.all())

    def test_category_without_budget(self):
        category = Category.objects.create(name='Misc', user=self.user)
        self.assertIsNone(category.budget)


class CategorySerializerTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='ser_cat_user', password='test123')

    def test_serializer_valid(self):
        data = {'name': 'Utilities', 'description': 'Monthly utility bills', 'user': self.user.id}
        serializer = CategorySerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)


class CategoryAPITest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='api_cat_user', password='test123')
        tokens = RefreshToken.for_user(self.user)
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {tokens.access_token}')

    def test_list_categories(self):
        response = self.client.get('/api/categories/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_category(self):
        data = {'name': 'API Test Category', 'description': 'Test description'}
        response = self.client.post('/api/categories/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
