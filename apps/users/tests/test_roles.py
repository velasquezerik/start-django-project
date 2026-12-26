import pytest
from django.contrib.auth.models import Group, Permission
from django.core.management import CommandError, call_command
from django.urls import reverse

from apps.users.management.commands import create_roles

PASSWORD = 'a-Long-test-passw0rd'


def permissions(role):
    found = Group.objects.get(name=role).permissions.values_list('content_type__app_label', 'codename')
    return sorted(f'{app}.{codename}' for app, codename in found)


@pytest.fixture
def roles(db):
    call_command('create_roles')


@pytest.fixture
def manager(client, django_user_model, roles):
    manager = django_user_model.objects.create_user('manager@example.com', is_staff=True)
    manager.groups.add(Group.objects.get(name='User managers'))
    client.force_login(manager)
    return manager


def url(name, user):
    return reverse(f'admin:{name}', args=[user.pk])


def test_roles_are_created_once(roles):
    call_command('create_roles')

    assert sorted(Group.objects.values_list('name', flat=True)) == ['Support', 'User managers']
    assert permissions('Support') == ['users.view_group', 'users.view_user']


def test_changes_are_kept_until_reset(roles):
    extra = Permission.objects.get(codename='delete_user', content_type__app_label='users')
    Group.objects.get(name='Support').permissions.add(extra)

    call_command('create_roles')
    assert 'users.delete_user' in permissions('Support')

    call_command('create_roles', reset=True)
    assert 'users.delete_user' not in permissions('Support')


def test_unknown_permission_creates_nothing(db, monkeypatch):
    monkeypatch.setattr(create_roles, 'ROLES', {'Good': ['users.view_user'], 'Bad': ['users.fly']})

    with pytest.raises(CommandError, match='users.fly'):
        call_command('create_roles')
    assert not Group.objects.exists()


def test_support_cannot_change_users(client, django_user_model, roles):
    support = django_user_model.objects.create_user('support@example.com', is_staff=True)
    support.groups.add(Group.objects.get(name='Support'))
    client.force_login(support)
    other = django_user_model.objects.create_user('ada@example.com')

    assert client.get(url('users_user_change', other)).status_code == 200
    assert client.post(url('users_user_change', other), {'email': 'eve@example.com'}).status_code == 403


def test_managers_add_and_edit_regular_users(client, manager, django_user_model):
    data = {'email': 'ada@example.com', 'password1': PASSWORD, 'password2': PASSWORD}
    assert client.post(reverse('admin:users_user_add'), data).status_code == 302
    user = django_user_model.objects.get(email='ada@example.com')

    data = {
        'email': user.email, 'first_name': 'Ada', 'date_joined_0': '2026-01-01', 'date_joined_1': '10:00:00',
        'is_staff': 'on', 'is_superuser': 'on', 'groups': [Group.objects.get(name='Support').pk],
    }
    assert client.post(url('users_user_change', user), data).status_code == 302

    user.refresh_from_db()
    assert user.first_name == 'Ada'
    assert not user.is_staff and not user.is_superuser and not user.groups.exists()


def test_managers_cannot_raise_their_own_access(client, manager):
    data = {
        'email': manager.email, 'is_active': 'on', 'is_superuser': 'on',
        'date_joined_0': '2026-01-01', 'date_joined_1': '10:00:00',
    }

    assert client.post(url('users_user_change', manager), data).status_code == 302

    manager.refresh_from_db()
    assert not manager.is_superuser and manager.is_staff
    assert list(manager.groups.values_list('name', flat=True)) == ['User managers']


def test_managers_cannot_touch_superusers(client, manager, django_user_model):
    boss = django_user_model.objects.create_superuser('boss@example.com', PASSWORD)
    new = {'password1': 'Another-passw0rd', 'password2': 'Another-passw0rd', 'usable_password': 'true'}

    assert client.get(url('users_user_change', boss)).status_code == 200
    assert client.post(url('users_user_change', boss), {'email': 'eve@example.com'}).status_code == 403
    assert client.post(url('auth_user_password_change', boss), new).status_code == 403

    boss.refresh_from_db()
    assert boss.email == 'boss@example.com' and boss.check_password(PASSWORD)
