from datetime import datetime, timedelta, timezone
from math import ceil

from app.core.errors import Problem
from app.core.security import Security
from app.services.auth_ports import AuthPort


class Auth:
    def __init__(
        self,
        repo: AuthPort,
        security: Security,
        clock=lambda: datetime.now(timezone.utc),
    ):
        self.repo, self.security, self.clock = repo, security, clock

    def register(self, name, email, password):
        user = self.repo.insert(name, email, self.security.hash(password))
        if not user:
            raise Problem(409, "EMAIL_IN_USE", "El correo ya está registrado")
        return user

    def login(self, email, password):
        key = self.security.fingerprint(email)
        with self.repo.transaction():
            state = self.repo.lock(key)
            now = self.clock()
            end = state["locked_until"]
            if not end or end <= now:
                user = self.repo.find(email)
                if self.security.verify(password, user):
                    self.repo.save(key, 0, None)
                    return dict(
                        access_token=self.security.issue(user["id"], now),
                        expires_in=3600,
                        token_type="Bearer",
                    )
                n = 1 if end else state["failures"] + 1
                end = now + timedelta(minutes=15) if n == 5 else None
                self.repo.save(key, n, end)
        if end:
            seconds = ceil((end - now).total_seconds())
            minutes = ceil(seconds / 60)
            wait = "1 minuto" if minutes == 1 else f"{minutes} minutos"
            raise Problem(
                429,
                "LOGIN_LOCKED",
                f"Demasiados intentos. Inténtalo de nuevo en {wait}",
                {"Retry-After": str(seconds)},
            )
        raise Problem(401, "INVALID_CREDENTIALS", "Correo o contraseña incorrectos")
