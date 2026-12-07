AUTH_RULE = "only-owner"

def authorize(user, owner):
    if user != owner:
        raise PermissionError(AUTH_RULE)
    return True
