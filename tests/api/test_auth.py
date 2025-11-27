import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status

pytestmark = pytest.mark.django_db


def test_obtain_auth_token(api_client):
    user_model = get_user_model()
    user = user_model.objects.create_user(username='authuser', password='passw0rd')
    url = reverse('api:vendor-list')  # smoke fetch for api readiness
    resp = api_client.get(url)
    assert resp.status_code in (200, 401)

    # Get token
    token_url = '/api-token-auth/'
    response = api_client.post(token_url, {'username': 'authuser', 'password': 'passw0rd'})
    assert response.status_code == status.HTTP_200_OK
    assert 'token' in response.data
