from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from account.models import Account
from account.serializers import AccountSerializer


class AccountModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='acc_user', password='test123')

    def test_account_creation(self):
        account = Account.objects.create(
            name_account='Test Checking', balance=Decimal('1000.00'), user=self.user
        )
        self.assertEqual(account.name_account, 'Test Checking')
        self.assertEqual(account.balance, Decimal('1000.00'))
        self.assertEqual(account.user, self.user)
        self.assertEqual(str(account), 'Test Checking - balance: 1000.00')

    def test_balance_decimal_precision(self):
        account = Account.objects.create(
            name_account='Precision', balance=Decimal('12345.67'), user=self.user
        )
        self.assertEqual(account.balance, Decimal('12345.67'))

    def test_zero_balance(self):
        account = Account.objects.create(
            name_account='Zero Balance', balance=Decimal('0.00'), user=self.user
        )
        self.assertEqual(account.balance, Decimal('0.00'))

    def test_large_balance(self):
        account = Account.objects.create(
            name_account='Large Balance', balance=Decimal('9999999999999.99'), user=self.user
        )
        self.assertEqual(account.balance, Decimal('9999999999999.99'))

    def test_user_accounts_relationship(self):
        acc1 = Account.objects.create(name_account='Checking', balance=Decimal('1000.00'), user=self.user)
        acc2 = Account.objects.create(name_account='Savings', balance=Decimal('5000.00'), user=self.user)
        self.assertEqual(self.user.accounts.count(), 2)
        self.assertIn(acc1, self.user.accounts.all())
        self.assertIn(acc2, self.user.accounts.all())

    def test_total_balance_across_accounts(self):
        from django.db.models import Sum
        Account.objects.create(name_account='Acc 1', balance=Decimal('1000.00'), user=self.user)
        Account.objects.create(name_account='Acc 2', balance=Decimal('2500.00'), user=self.user)
        Account.objects.create(name_account='Acc 3', balance=Decimal('500.00'), user=self.user)
        total = Account.objects.filter(user=self.user).aggregate(Sum('balance'))['balance__sum']
        self.assertEqual(total, Decimal('4000.00'))


class AccountSerializerTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='ser_acc_user', password='test123')

    def test_serializer_valid(self):
        data = {'name_account': 'Test Account', 'balance': '1500.00', 'user': self.user.id}
        serializer = AccountSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_serializer_output(self):
        account = Account.objects.create(
            name_account='Output Test', balance=Decimal('2000.00'), user=self.user
        )
        data = AccountSerializer(account).data
        self.assertEqual(data['name_account'], 'Output Test')
        self.assertEqual(Decimal(data['balance']), Decimal('2000.00'))


class AccountAPITest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='api_acc_user', password='test123')
        self.account = Account.objects.create(
            name_account='API Test Account', balance=Decimal('5000.00'), user=self.user
        )
        tokens = RefreshToken.for_user(self.user)
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {tokens.access_token}')

    def test_list_accounts(self):
        response = self.client.get('/api/accounts/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_account(self):
        response = self.client.post('/api/accounts/', {'name_account': 'New Account', 'balance': '1000.00'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_retrieve_account(self):
        response = self.client.get(f'/api/accounts/{self.account.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name_account'], 'API Test Account')

    def test_multiple_users_isolation(self):
        other_user = User.objects.create_user(username='other_user', password='test123')
        other_account = Account.objects.create(
            name_account='Other Account', balance=Decimal('999.00'), user=other_user
        )
        response = self.client.get('/api/accounts/')
        names = [a['name_account'] for a in response.data['results']]
        self.assertNotIn('Other Account', names)
