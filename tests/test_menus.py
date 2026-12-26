import pytest
from django.contrib.auth.models import Group, Permission

ADMIN = 'href="/admin/"'
USERS = 'href="/admin/users/user/"'
GROUPS = 'href="/admin/users/group/"'


@pytest.fixture
def user(django_user_model):
    return django_user_model.objects.create_user(
        'ada@example.com', password='secret-pass-1', first_name='Ada', last_name='Lovelace',
    )


def home(client, user):
    client.force_login(user)
    return client.get('/').content.decode()


def test_user_menu_shows_who_is_signed_in(client, user):
    page = home(client, user)

    assert 'aria-label="User menu"' in page
    assert 'Ada Lovelace' in page and 'ada@example.com' in page
    assert 'href="/accounts/email/"' in page and 'href="/accounts/logout/"' in page


def test_no_user_menu_when_signed_out(client, db):
    page = client.get('/').content.decode()

    assert 'aria-label="User menu"' not in page and ADMIN not in page


def test_regular_users_see_no_administration(client, user):
    # A permission alone does not open the admin, so it must not show the link
    user.user_permissions.add(Permission.objects.get(codename='view_user', content_type__app_label='users'))
    page = home(client, user)

    assert ADMIN not in page and USERS not in page and GROUPS not in page


@pytest.mark.parametrize('codename', ['view_user', 'change_user'])
def test_staff_see_what_their_role_allows(client, user, codename):
    user.is_staff = True
    user.save()
    role = Group.objects.create(name='support')
    role.permissions.add(Permission.objects.get(codename=codename, content_type__app_label='users'))
    user.groups.add(role)

    page = home(client, user)

    assert ADMIN in page and USERS in page and GROUPS not in page


def test_superusers_see_everything(client, admin_user):
    page = home(client, admin_user)

    assert ADMIN in page and USERS in page and GROUPS in page
