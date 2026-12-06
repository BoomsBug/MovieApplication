from django.test import TestCase

# Create your tests here.

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class SignupTests(TestCase):
    def post_signup(self, password2='Sup3r-secret-pw'):
        return self.client.post(reverse('signup'), {
            'username': 'newuser',
            'email': 'new@example.com',
            'password1': 'Sup3r-secret-pw',
            'password2': password2,
        })

    def test_signup_creates_user_and_logs_them_in(self):
        response = self.post_signup()
        self.assertRedirects(response, reverse('home'), fetch_redirect_response=False)
        self.assertTrue(User.objects.filter(username='newuser').exists())
        self.assertIn('_auth_user_id', self.client.session)

    def test_mismatched_passwords_create_no_user(self):
        response = self.post_signup(password2='something-else')
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='newuser').exists())


class ProfileTests(TestCase):
    def test_display_name_falls_back_to_username(self):
        user = User(username='alice')
        self.assertEqual(user.get_display_name(), 'alice')
        user.display_name = 'Alice W.'
        self.assertEqual(user.get_display_name(), 'Alice W.')

    def test_edit_profile_requires_login(self):
        response = self.client.get(reverse('edit_profile'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)