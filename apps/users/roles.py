"""
The default roles, as groups and their permissions. `create_roles` creates them.

Change them to suit the project. A permission is written as <app>.<codename>.
Do not give a role permission to add or change groups: whoever has it can give their own group any permission.
"""

ROLES = {
    # Look up users and their roles, without changing anything
    "Support": [
        "users.view_user",
        "users.view_group",
    ],
    # Also create, edit and deactivate accounts. Staff accounts and roles stay with superusers
    "User managers": [
        "users.view_user",
        "users.add_user",
        "users.change_user",
        "users.view_group",
    ],
}
