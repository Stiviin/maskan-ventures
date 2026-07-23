def is_admin_user(u):
    return u.is_active and u.is_staff and not hasattr(u, "agent_profile")


def is_agent_user(u):
    return u.is_active and u.is_staff and hasattr(u, "agent_profile")


def role_context(request):
    if not request.user.is_authenticated:
        return {}
    return {
        "is_admin_role": is_admin_user(request.user),
        "is_agent_role": is_agent_user(request.user),
    }
