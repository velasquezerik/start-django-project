import pytest
from allauth.account.models import EmailAddress
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.urls import reverse

PASSWORD = 'a-Long-test-passw0rd'
OLD_EMAIL = 'old@example.com'
NEW_EMAIL = 'new@example.com'


@pytest.fixture
def user(db):
    user = get_user_model().objects.create_user(OLD_EMAIL, password=PASSWORD)
    EmailAddress.objects.create(user=user, email=OLD_EMAIL, primary=True, verified=True)
    return user


def change_user(admin_client, user, **changes):
    url = reverse('admin:users_user_change', args=[user.pk])
    form = admin_client.get(url).context['adminform'].form
    data = {name: form[name].value() for name in form.fields if form[name].value() not in (None, False)}
    # The admin renders a date and time as two inputs
    for name in ('date_joined', 'last_login'):
        value = data.pop(name, None)
        if value:
            data[f'{name}_0'] = value.strftime('%Y-%m-%d')
            data[f'{name}_1'] = value.strftime('%H:%M:%S')
    data.update(changes)

    response = admin_client.post(url, data)
    assert response.status_code == 302, response.context['adminform'].form.errors
    user.refresh_from_db()


def test_assign_groups_and_permissions(admin_client, user):
    group = Group.objects.create(name='editors')
    permission = Permission.objects.get(codename='view_user', content_type__app_label='users')

    change_user(admin_client, user, groups=[group.pk], user_permissions=[permission.pk])

    assert list(user.groups.all()) == [group]
    assert list(user.user_permissions.all()) == [permission]


def test_change_email(admin_client, client, user):
    change_user(admin_client, user, email=NEW_EMAIL)

    assert user.email == NEW_EMAIL
    address = EmailAddress.objects.get(user=user)
    assert (address.email, address.primary, address.verified) == (NEW_EMAIL, True, False)

    client.post('/accounts/login/', {'login': OLD_EMAIL, 'password': PASSWORD})
    assert '_auth_user_id' not in client.session


def test_saving_without_email_change_keeps_verification(admin_client, user):
    change_user(admin_client, user, first_name='Ada')

    assert user.first_name == 'Ada'
    assert EmailAddress.objects.get(user=user).verified


def test_create_user(admin_client, db):
    data = {'email': NEW_EMAIL, 'password1': PASSWORD, 'password2': PASSWORD}

    response = admin_client.post(reverse('admin:users_user_add'), data)

    assert response.status_code == 302
    assert get_user_model().objects.get(email=NEW_EMAIL).check_password(PASSWORD)
