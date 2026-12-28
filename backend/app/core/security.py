import hmac
from datetime import timedelta
from uuid import UUID

import jwt
from pwdlib import PasswordHash

from app.core.errors import Problem

hasher = PasswordHash.recommended()
dummy = hasher.hash("dummy")


class Security:
    def __init__(self, settings):
        self.key = settings.jwt_secret.get_secret_value()
        self.attempts = settings.login_key_secret.get_secret_value().encode()
        self.issuer = settings.jwt_issuer
        self.audience = settings.jwt_audience

    def hash(self, password):
        return hasher.hash(password)

    def verify(self, password, user):
        return hasher.verify(
            password, user["password_hash"] if user else dummy
        ) and bool(user)

    def fingerprint(self, email):
        return hmac.digest(self.attempts, email.encode(), "sha256").hex()

    def issue(self, uid, now):
        return jwt.encode(
            dict(
                sub=str(uid),
                iat=now,
                exp=now + timedelta(hours=1),
                iss=self.issuer,
                aud=self.audience,
            ),
            self.key,
            algorithm="HS256",
        )

    def subject(self, token):
        try:
            data = jwt.decode(
                token,
                self.key,
                algorithms=["HS256"],
                audience=self.audience,
                issuer=self.issuer,
                options={"require": ["exp", "iat", "sub", "iss", "aud"]},
            )
            return UUID(data["sub"])
        except (jwt.InvalidTokenError, ValueError, TypeError):
            raise Problem(
                401,
                "UNAUTHORIZED",
                "Inicia sesión de nuevo",
                {"WWW-Authenticate": "Bearer"},
            )
