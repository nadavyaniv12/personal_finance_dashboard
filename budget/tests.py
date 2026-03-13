from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from account.models import Account
from budget.models import Budget
from budget.serializers import BudgetSerializer


class BudgetModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='bud_user', password='test123')
        self.account = Account.objects.create(
            name_account='Budget Account', balance=Decimal('5000.00'), user=self.user
        )

    def _make_budget(self, **kwargs):
        defaults = dict(
            name='Test Budget',
            total_amount=Decimal('500.00'),
            spent_amount=Decimal('0.00'),
            account=self.account,
            start_date=date.today(),
            end_date=date.today() + timedelta(days=30),
            user=self.user,
        )
        defaults.update(kwargs)
        return Budget.objects.create(**defaults)

    def test_budget_creation(self):
        budget = self._make_budget(name='Monthly Groceries', total_amount=Decimal('500.00'), spent_amount=Decimal('150.00'))
        self.assertEqual(budget.name, 'Monthly Groceries')
        self.assertEqual(budget.total_amount, Decimal('500.00'))
        self.assertEqual(budget.spent_amount, Decimal('150.00'))

    def test_budget_percentage_calculation(self):
        budget = self._make_budget(total_amount=Decimal('200.00'), spent_amount=Decimal('150.00'))
        pct = (float(budget.spent_amount) / float(budget.total_amount)) * 100
        self.assertEqual(pct, 75.0)

    def test_over_budget_detection(self):
        budget = self._make_budget(total_amount=Decimal('100.00'), spent_amount=Decimal('120.00'))
        self.assertTrue(budget.spent_amount > budget.total_amount)

    def test_same_start_end_date(self):
        today = date.today()
        budget = self._make_budget(start_date=today, end_date=today)
        self.assertEqual(budget.start_date, budget.end_date)

    def test_minimum_nonzero_budget(self):
        budget = self._make_budget(total_amount=Decimal('0.01'), spent_amount=Decimal('0.00'))
        self.assertEqual(budget.total_amount, Decimal('0.01'))


class BudgetSerializerTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='ser_bud_user', password='test123')
        self.account = Account.objects.create(
            name_account='Ser Account', balance=Decimal('3000.00'), user=self.user
        )

    def test_serializer_valid(self):
        data = {
            'name': 'Monthly Budget',
            'total_amount': '500.00',
            'spent_amount': '0.00',
            'account': self.account.id,
            'start_date': str(date.today()),
            'end_date': str(date.today() + timedelta(days=30)),
            'user': self.user.id,
        }
        serializer = BudgetSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)


class BudgetAPITest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='api_bud_user', password='test123')
        self.account = Account.objects.create(
            name_account='API Budget Account', balance=Decimal('5000.00'), user=self.user
        )
        tokens = RefreshToken.for_user(self.user)
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {tokens.access_token}')

    def test_list_budgets(self):
        response = self.client.get('/api/budgets/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_budget(self):
        data = {
            'name': 'API Test Budget',
            'total_amount': '300.00',
            'spent_amount': '0.00',
            'account': self.account.id,
            'start_date': str(date.today()),
            'end_date': str(date.today() + timedelta(days=30)),
        }
        response = self.client.post('/api/budgets/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
