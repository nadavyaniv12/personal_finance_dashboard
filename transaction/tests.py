from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from account.models import Account
from category.models import Category
from transaction.models import Transaction
from transaction.serializers import TransactionSerializer


class TransactionModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='trans_user', password='test123')
        self.account = Account.objects.create(
            name_account='Trans Account', balance=Decimal('1000.00'), user=self.user
        )

    def test_deposit_creation(self):
        t = Transaction.objects.create(
            user=self.user, amount=Decimal('250.00'), description='Salary deposit',
            account=self.account, type='deposit'
        )
        self.assertEqual(t.amount, Decimal('250.00'))
        self.assertEqual(t.type, 'deposit')
        self.assertEqual(t.description, 'Salary deposit')

    def test_withdrawal_creation(self):
        t = Transaction.objects.create(
            user=self.user, amount=Decimal('50.00'), description='Coffee shop',
            account=self.account, type='withdrawal'
        )
        self.assertEqual(t.amount, Decimal('50.00'))
        self.assertEqual(t.type, 'withdrawal')

    def test_transaction_with_category(self):
        category = Category.objects.create(name='Food', user=self.user)
        t = Transaction.objects.create(
            user=self.user, amount=Decimal('30.00'), description='Lunch',
            account=self.account, type='withdrawal', budget_category=category
        )
        self.assertEqual(t.budget_category, category)
        self.assertEqual(t.budget_category.name, 'Food')

    def test_empty_description_allowed(self):
        t = Transaction.objects.create(
            user=self.user, amount=Decimal('10.00'), description='',
            account=self.account, type='deposit'
        )
        self.assertEqual(t.description, '')

    def test_transaction_type_choices(self):
        for t_type in ['deposit', 'withdrawal']:
            t = Transaction.objects.create(
                user=self.user, amount=Decimal('10.00'), description=f'Test {t_type}',
                account=self.account, type=t_type
            )
            self.assertEqual(t.type, t_type)

    def test_sum_by_type(self):
        from django.db.models import Sum
        Transaction.objects.create(user=self.user, amount=Decimal('100.00'), description='D1', account=self.account, type='deposit')
        Transaction.objects.create(user=self.user, amount=Decimal('200.00'), description='D2', account=self.account, type='deposit')
        Transaction.objects.create(user=self.user, amount=Decimal('50.00'), description='W1', account=self.account, type='withdrawal')
        deposits = Transaction.objects.filter(user=self.user, type='deposit').aggregate(Sum('amount'))['amount__sum']
        withdrawals = Transaction.objects.filter(user=self.user, type='withdrawal').aggregate(Sum('amount'))['amount__sum']
        self.assertEqual(deposits, Decimal('300.00'))
        self.assertEqual(withdrawals, Decimal('50.00'))

    def test_category_spending_calculation(self):
        from django.db.models import Sum
        category = Category.objects.create(name='Test Cat', user=self.user)
        Transaction.objects.create(user=self.user, amount=Decimal('25.00'), description='T1', account=self.account, type='withdrawal', budget_category=category)
        Transaction.objects.create(user=self.user, amount=Decimal('35.00'), description='T2', account=self.account, type='withdrawal', budget_category=category)
        total = category.transactions.filter(type='withdrawal').aggregate(Sum('amount'))['amount__sum']
        self.assertEqual(total, Decimal('60.00'))


class TransactionSerializerTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='ser_trans_user', password='test123')
        self.account = Account.objects.create(
            name_account='Ser Account', balance=Decimal('1000.00'), user=self.user
        )

    def test_serializer_valid(self):
        data = {
            'amount': '75.50',
            'description': 'Grocery shopping',
            'account': self.account.id,
            'type': 'withdrawal',
            'user': self.user.id,
        }
        serializer = TransactionSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_serializer_includes_readonly_fields(self):
        t = Transaction.objects.create(
            user=self.user, amount=Decimal('100.00'), description='Test',
            account=self.account, type='deposit'
        )
        data = TransactionSerializer(t).data
        self.assertIn('id', data)
        self.assertIn('date', data)


class TransactionAPITest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='api_trans_user', password='test123')
        self.account = Account.objects.create(
            name_account='API Trans Account', balance=Decimal('5000.00'), user=self.user
        )
        tokens = RefreshToken.for_user(self.user)
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {tokens.access_token}')

    def test_list_transactions(self):
        response = self.client.get('/api/transactions/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_transaction(self):
        data = {
            'amount': '50.00',
            'description': 'API Test Transaction',
            'account': self.account.id,
            'type': 'withdrawal',
        }
        response = self.client.post('/api/transactions/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
