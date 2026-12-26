# Users and admin

## User model

`apps.users.User` has no username: users are identified by email. Add fields to it in `apps/users/models.py`, then make and apply migrations.

Every user needs an email, and two users cannot have addresses that differ only in case.

A project that already has users must fix empty and duplicate addresses before applying `users.0002`, or the migration fails. This finds them in `make shell`:

```python
from django.db.models import Count, Q
from django.db.models.functions import Lower
from apps.users.models import User

User.objects.filter(Q(email=None) | Q(email=""))
User.objects.values(address=Lower("email")).annotate(total=Count("id")).filter(total__gt=1)
```

## Account pages

django-allauth provides them under `/accounts/`:

| Path | Page |
| --- | --- |
| `/accounts/signup/` | Sign up |
| `/accounts/login/` | Sign in |
| `/accounts/logout/` | Sign out |
| `/accounts/password/reset/` | Reset a forgotten password |
| `/accounts/password/change/` | Change password |
| `/accounts/email/` | Change email |
| `/accounts/sessions/` | Review and end sessions |

Behaviour is set with the [account variables](configuration.md#accounts-django-allauth). Social login and two-factor authentication are not enabled.

## Email verification

By default users must confirm their address before they can sign in. With the local settings, the message is printed in the server output instead of being sent: copy the link from there.

## Admin

The admin is at `/admin/`. Create an administrator with `make createsuperuser`. The site titles are in `conf/admin.py`.

With `ADMIN_LOGIN_USING_ALLAUTH=on`, the admin uses the allauth login, so the same email verification applies.

Changing a user's email in the admin replaces the address they sign in with. The new one is unverified, so with mandatory verification they must confirm it at their next sign in. If you change your own, check first that the site can send email.

## Groups and permissions

Groups appear under the users section of the admin. Use them as roles: create a group, give it permissions and add users. The template defines no groups of its own.

The side menu (`templates/partials/sidebar.html`) shows staff an Administration section, with Users and Groups only for those with permission to see them. Guard new entries the same way, with `perms.<app>.<codename>`. Hiding a link does not protect the page, so the view must check the permission too. The user menu in the top bar (`templates/partials/user_menu.html`) has the account and sign-out links, and the admin for staff.

In code:

```python
from django.contrib.auth.decorators import permission_required


@permission_required('users.view_user', raise_exception=True)
def user_report(request):
    ...
```
