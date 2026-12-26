import pytest

URL = '/accounts/profile/'


@pytest.fixture
def user(client, django_user_model):
    user = django_user_model.objects.create_user('ada@example.com', first_name='Ada')
    client.force_login(user)
    return user


def test_profile_needs_a_sign_in(client, db):
    response = client.get(URL)

    assert response.status_code == 302 and response.url.startswith('/accounts/login/')


def test_profile_shows_the_user_and_is_linked_from_the_menus(client, user):
    page = client.get(URL).content.decode()

    assert 'ada@example.com' in page and 'value="Ada"' in page
    assert page.count(f'href="{URL}"') == 2


def test_names_are_saved(client, user):
    response = client.post(URL, {'first_name': 'Augusta', 'last_name': 'King'}, follow=True)

    user.refresh_from_db()
    assert user.get_full_name() == 'Augusta King'
    assert response.redirect_chain == [(URL, 302)]
    assert 'Your profile has been updated.' in response.content.decode()


def test_only_names_can_be_changed(client, user, django_user_model):
    other = django_user_model.objects.create_user('grace@example.com', first_name='Grace')

    client.post(URL, {'id': other.pk, 'first_name': 'Eve', 'email': 'eve@example.com', 'is_staff': 'on'})

    user.refresh_from_db()
    other.refresh_from_db()
    assert (user.first_name, user.email, user.is_staff) == ('Eve', 'ada@example.com', False)
    assert other.first_name == 'Grace'


def test_invalid_names_are_rejected(client, user):
    response = client.post(URL, {'first_name': 'x' * 101})

    user.refresh_from_db()
    assert user.first_name == 'Ada'
    assert response.context['form'].errors['first_name']
    assert response.context['user'].first_name == 'Ada'
