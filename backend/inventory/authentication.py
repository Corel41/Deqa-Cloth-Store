from hashlib import sha256
from functools import lru_cache
from urllib.parse import urlsplit

import jwt
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed

from .models import UserProfile


@lru_cache(maxsize=8)
def _jwks_client(jwks_url):
    return jwt.PyJWKClient(jwks_url, cache_jwk_set=True)


class NeonJWTAuthentication(BaseAuthentication):
    """Verify Managed Better Auth JWTs and map the allowed admin to Django."""

    keyword = b"bearer"

    def authenticate(self, request):
        parts = get_authorization_header(request).split()
        if not parts or parts[0].lower() != self.keyword:
            return None
        if len(parts) != 2:
            raise AuthenticationFailed("Invalid authorization header.")

        auth_url = getattr(settings, "NEON_AUTH_BASE_URL", "")
        jwks_url = getattr(settings, "NEON_AUTH_JWKS_URL", "")
        admin_email = getattr(settings, "DEQA_ADMIN_EMAIL", "").strip().lower()
        if not auth_url or not jwks_url or not admin_email:
            raise AuthenticationFailed("Neon Auth is not configured on the backend.")

        parsed = urlsplit(auth_url)
        issuer = f"{parsed.scheme}://{parsed.netloc}"
        try:
            signing_key = _jwks_client(jwks_url).get_signing_key_from_jwt(
                parts[1].decode("utf-8")
            )
            claims = jwt.decode(
                parts[1],
                signing_key.key,
                algorithms=["EdDSA"],
                issuer=issuer,
                audience=issuer,
            )
        except Exception as exc:
            raise AuthenticationFailed("Invalid or expired Neon Auth token.") from exc

        email = str(claims.get("email", "")).strip().lower()
        if (
            email != admin_email
            or claims.get("emailVerified") is not True
            or claims.get("banned") is True
        ):
            raise AuthenticationFailed("This account is not authorized for Deqa Shop administration.")

        user_model = get_user_model()
        user = user_model.objects.filter(email__iexact=admin_email).first()
        if user is None:
            suffix = sha256(admin_email.encode("utf-8")).hexdigest()[:10]
            username = f"deqa-admin-{suffix}"
            user = user_model(username=username, email=admin_email)
            user.set_unusable_password()
            user.save()

        profile, _ = UserProfile.objects.get_or_create(user=user)
        if profile.role != UserProfile.Role.ADMINISTRATOR:
            profile.role = UserProfile.Role.ADMINISTRATOR
            profile.save(update_fields=["role"])
        return user, claims

    def authenticate_header(self, request):
        return "Bearer"
