"""
Django looks for models in <app>/models.py. CivSync keeps them in the data layer
(accounts/data/models.py); this file only makes them visible to Django.
"""
from accounts.data.models import EmailVerificationCode, User, UserManager  # noqa: F401
