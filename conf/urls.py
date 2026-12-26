from allauth.account.decorators import secure_admin_login
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

from apps.misc.views import greeting
from apps.users.views import ProfileView

if settings.ADMIN_LOGIN_USING_ALLAUTH:
    admin.autodiscover()
    admin.site.login = secure_admin_login(admin.site.login)

urlpatterns = [
    path("", TemplateView.as_view(template_name="index.html")),
    path("examples/greeting/", greeting, name="greeting"),
    path('accounts/profile/', ProfileView.as_view(), name="profile"),
    path('accounts/', include('allauth.urls')),
    path("admin/", admin.site.urls),
    # set_language, for the language selector
    path("i18n/", include("django.conf.urls.i18n")),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

if settings.ERROR_PAGE_PREVIEWS:
    urlpatterns += [
        path("error/400/", TemplateView.as_view(template_name="400.html")),
        path("error/403/", TemplateView.as_view(template_name="403.html")),
        path("error/403-csrf/", TemplateView.as_view(template_name="403_csrf.html")),
        path("error/404/", TemplateView.as_view(template_name="404.html")),
        path("error/429/", TemplateView.as_view(template_name="429.html")),
        path("error/500/", TemplateView.as_view(template_name="500.html")),
    ]
