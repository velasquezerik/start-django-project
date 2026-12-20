# Users and admin

## User model

`apps.users.User` has no username: users are identified by email. Add fields to it in `apps/users/models.py`, then make and apply migrations.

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

By default users must confirm their address before they can sign in. With the console email backend, the message is printed in the server output instead of being sent. Long lines there are wrapped: a `=` at the end of a line means the link continues on the next one. Remove that `=`, join the two lines and open the result.

## Admin

The admin is at `/admin/`. Create an administrator with `make createsuperuser`. The site titles are in `conf/admin.py`.

With `ADMIN_LOGIN_USING_ALLAUTH=on`, the admin uses the allauth login, so the same email verification applies.

## Groups and permissions

Groups appear under the users section of the admin. Use them as roles: create a group, give it permissions and add users. The template defines no groups of its own. In code:

```python
from django.contrib.auth.decorators import permission_required


@permission_required('users.view_user', raise_exception=True)
def user_report(request):
    ...
```
