from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken


class UserModelTest(TestCase):
    def test_user_creation(self):
        user = User.objects.create_user(
            username='testuser_model',
            email='testmodel@example.com',
            password='testpass123'
        )
        self.assertEqual(user.username, 'testuser_model')
        self.assertEqual(user.email, 'testmodel@example.com')
        self.assertTrue(user.check_password('testpass123'))


class UserAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='api_test_user', email='api@test.com', password='apitest123'
        )
        tokens = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {tokens.access_token}')

    def test_register(self):
        anon = APIClient()
        data = {
            'username': 'newreguser',
            'email': 'newreg@test.com',
            'password': 'NewPass123!',
            'password2': 'NewPass123!'
        }
        response = anon.post('/api/register/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_token_obtain(self):
        anon = APIClient()
        response = anon.post('/api/token/', {'username': 'api_test_user', 'password': 'apitest123'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_user_detail(self):
        response = self.client.get('/api/user/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'api_test_user')

    def test_unauthorized_access_returns_401(self):
        anon = APIClient()
        response = anon.get('/api/accounts/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
