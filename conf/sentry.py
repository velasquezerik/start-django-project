"""Sentry setup, used by the settings when USE_SENTRY is on."""
import re

import sentry_sdk
from sentry_sdk.integrations.celery import CeleryIntegration
from sentry_sdk.integrations.django import DjangoIntegration

# allauth puts these one-time keys in the path. They give access to an account
SECRET_PATHS = re.compile(r'(/accounts/(?:password/reset/key|confirm-email)/)[^/\s?#\'"]+')

# Never sent: local variables hold the bare account keys, which SECRET_PATHS cannot find
ALWAYS = {'stack_frame_variables': False}

# What to collect when personal data is off. Anything not listed keeps the SDK's default
WITHOUT_PERSONAL_DATA = {
    **ALWAYS,
    'user_info': False,
    'cookies': {'mode': 'off'},
    'http_headers': {'request': {'mode': 'allowlist', 'terms': ['accept', 'content-type', 'host', 'user-agent']}},
    'http_bodies': [],
    'url_query_params': {'mode': 'off'},
    # The values in queries and tasks often hold emails and names
    'database_query_data': False,
    'queues': False,
}


def hide_secrets(value):
    """Replace account keys in every string of an event."""
    if isinstance(value, str):
        return SECRET_PATHS.sub(r'\1[Filtered]', value)
    if isinstance(value, dict):
        return {key: hide_secrets(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [hide_secrets(item) for item in value]
    return value


def before_send(event, hint):
    return hide_secrets(event)


def init(*, send_pii, **options):
    sentry_sdk.init(
        integrations=[DjangoIntegration(), CeleryIntegration()],
        # What is not listed is collected, personal data included
        data_collection=ALWAYS if send_pii else WITHOUT_PERSONAL_DATA,
        before_send=before_send,
        before_send_span=before_send,
        **options,
    )
