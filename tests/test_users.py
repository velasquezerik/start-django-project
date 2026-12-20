import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.urls import reverse

PASSWORD = 'a-Long-test-passw0rd'

User = get_user_model()


def test_create_user(db):
    user = User.objects.create_user('Ada@Example.COM', password=PASSWORD)

    assert user.email == 'Ada@example.com'
    assert user.check_password(PASSWORD)
    assert not user.is_staff and not user.is_superuser


def test_create_superuser(db):
    user = User.objects.create_superuser('ada@example.com', password=PASSWORD)

    assert user.is_staff and user.is_superuser


@pytest.mark.parametrize('flag', ['is_staff', 'is_superuser'])
def test_superuser_needs_both_flags(db, flag):
    with pytest.raises(ValueError, match=flag):
        User.objects.create_superuser('ada@example.com', password=PASSWORD, **{flag: False})


@pytest.mark.parametrize('email', [None, ''])
def test_manager_needs_an_email(db, email):
    with pytest.raises(ValueError):
        User.objects.create_user(email)


@pytest.mark.parametrize('fields', [{}, {'email': ''}, {'email': None}])
def test_database_needs_an_email(db, fields):
    with pytest.raises(IntegrityError):
        User.objects.create(**fields)


def test_email_is_unique_in_any_case(db):
    User.objects.create_user('ada@example.com')

    with pytest.raises(ValidationError, match='already exists'):
        User(email='ADA@example.com', password='x').full_clean()
    with pytest.raises(IntegrityError):
        User.objects.create_user('Ada@example.com')


def test_lookup_ignores_case(db):
    user = User.objects.create_user('Ada@example.com')

    assert User.objects.get_by_natural_key('ADA@EXAMPLE.COM') == user


def test_admin_rejects_the_same_email_in_another_case(admin_client):
    User.objects.create_user('ada@example.com')

    response = admin_client.post(reverse('admin:users_user_add'), {
        'email': 'ADA@example.com', 'password1': PASSWORD, 'password2': PASSWORD, 'usable_password': 'true',
    })

    assert response.status_code == 200
    assert 'already exists' in response.content.decode()
    assert User.objects.filter(email__iexact='ada@example.com').count() == 1
