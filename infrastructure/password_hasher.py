
from pwdlib import PasswordHash

from domain.ports import PasswordHasherPort


class Argon2PasswordHasher(PasswordHasherPort):
    """Adaptador de seguridad para generar y verificar hashes."""

    def __init__(self):
        self.password_hash = PasswordHash.recommended()

    def hash_password(self, password: str) -> str:
        return self.password_hash.hash(password)

    def verify_password(
        self,
        password: str,
        password_hash: str
    ) -> bool:
        try:
            return self.password_hash.verify(
                password,
                password_hash
            )
        except (ValueError, TypeError):
            return False