from django.conf import settings
from django.contrib import admin
from django.utils.functional import lazy

_title = lazy(lambda: f"{settings.BRAND_NAME} admin", str)()


class CustomAdminSite(admin.AdminSite):
    # Text to put at the end of each page's <title>.
    site_title = _title

    # Text to put in each page's <h1>.
    site_header = _title

    # Text to put at the top of the admin index page.
    index_title = _title
