from io import StringIO

from django.core.mail import EmailMessage

from apps.misc.email import EmailBackend


def test_long_links_are_printed_unbroken():
    link = 'http://testserver/accounts/confirm-email/' + 'x' * 120 + '/'
    stream = StringIO()
    message = EmailMessage('Confirm', f'Open {link}', 'from@example.com', ['to@example.com'])

    EmailBackend(alias='default', stream=stream).send_messages([message])

    output = stream.getvalue()
    for expected in ('From: from@example.com', 'To: to@example.com', 'Subject: Confirm', link):
        assert expected in output
