from django.test import TestCase
from django.contrib.auth.models import User

# Create your tests here.
class HomePageTestCase(TestCase):
    def test_home_page_status_code(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)

class AnglerPostsPageTestCase(TestCase):
    def test_angler_posts_page_status_code(self):
        response = self.client.get('/angler_posts/')
        self.assertEqual(response.status_code, 200)

class ConservationInfoPageTestCase(TestCase):
    def test_conservation_info_page_status_code(self):
        response = self.client.get('/conservation_efforts/')
        self.assertEqual(response.status_code, 200)

class signupPageTestCase(TestCase):
    def test_signup_page_password_mismatch(self):
        response = self.client.post('/signup/', {
            'username': 'testuser',
            'email': 'testuser@example.com',
            'password': 'Fishing123!',
            'confirm password': 'Fishing456!'
        })
        self.assertContains(response, "Please correct the errors below")
        self.assertFalse(User.objects.filter(username='testuser').exists())
