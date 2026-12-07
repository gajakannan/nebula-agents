from auth import AUTH_RULE, authorize
from service import save

def handle(user, owner):
    authorize(user, owner)
    return save()
