import re

import pytest
from allauth.account.models import EmailAddress
from django import forms
from django.contrib.auth import get_user_model
from django.template import Context, Origin, Template

PASSWORD = 'a-Long-test-passw0rd'
CHOICES = [('a', 'Alpha'), ('b', 'Beta')]


class SampleForm(forms.Form):
    box = forms.BooleanField()
    note = forms.CharField(widget=forms.Textarea)
    pick = forms.ChoiceField(choices=CHOICES)
    radio = forms.ChoiceField(choices=CHOICES, widget=forms.RadioSelect)
    boxes = forms.MultipleChoiceField(choices=CHOICES, widget=forms.CheckboxSelectMultiple)
    secret = forms.CharField(widget=forms.PasswordInput)


def render(form):
    # allauth's {% element %} tag needs a template with a name
    template = Template(
        '{% load allauth %}{% element fields form=form %}{% endelement %}',
        origin=Origin('test', template_name='test.html'),
    )
    return template.render(Context({'form': form}))


def tags(html, name):
    """Every opening tag of the field called ``name``, on one line each."""
    return [' '.join(tag.split()) for tag in re.findall(rf'<\w+[^>]*name="{name}"[^>]*>', html)]


def test_fields_keep_what_was_entered():
    data = {'box': 'on', 'note': 'Hello', 'pick': 'b', 'radio': 'b', 'boxes': ['b'], 'secret': 'typed-secret'}
    html = render(SampleForm(data))

    assert 'checked' in tags(html, 'box')[0]
    assert re.search(r'<textarea[^>]*name="note"[^>]*>Hello</textarea>', html)
    assert tags(html, 'pick')[0].startswith('<select')
    assert re.search(r'<option value="b" selected>Beta</option>', html)
    for name in ('radio', 'boxes'):
        first, second = tags(html, name)
        assert 'checked' not in first
        assert 'checked' in second
    assert 'typed-secret' not in html


def test_empty_fields_show_errors():
    html = render(SampleForm({}))

    assert html.count('This field is required.') == len(SampleForm.base_fields)
    assert 'value="False"' not in html
    assert 'checked' not in html


@pytest.fixture
def user(db):
    user = get_user_model().objects.create_user('ada@example.com', password=PASSWORD)
    EmailAddress.objects.create(user=user, email=user.email, primary=True, verified=True)
    return user


def test_failed_sign_in_does_not_repeat_the_password(client, user):
    response = client.post('/accounts/login/', {'login': user.email, 'password': 'typed-secret'})

    assert 'typed-secret' not in response.content.decode()


def test_remember_me_works_after_a_failed_sign_in(client, user):
    response = client.post('/accounts/login/', {'login': user.email, 'password': 'wrong'})
    box = tags(response.content.decode(), 'remember')[0]
    # A browser sends "on" for a ticked box that has no value
    value = re.search(r'value="([^"]*)"', box)

    client.post('/accounts/login/', {
        'login': user.email, 'password': PASSWORD, 'remember': value.group(1) if value else 'on',
    })

    assert not client.session.get_expire_at_browser_close()
