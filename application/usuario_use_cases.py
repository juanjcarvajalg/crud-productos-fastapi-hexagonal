

from domain.entities import Usuario, RolUsuario
from domain.ports import (
    UsuarioRepositoryPort,
    PasswordHasherPort,
    JwtTokenPort
)


class UsuarioUseCases:
    def __init__(
        self,
        repo: UsuarioRepositoryPort,
        password_hasher: PasswordHasherPort,
        jwt_token: JwtTokenPort | None = None
    ):
        self.repo = repo
        self.password_hasher = password_hasher
        self.jwt_token = jwt_token

    def registrar(
        self,
        nombre: str,
        email: str,
        password: str
    ) -> Usuario:
        nombre = nombre.strip()
        email = email.strip().lower()

        if not password or len(password) < 12:
            raise ValueError(
                "La contraseña debe tener al menos 12 caracteres."
            )

        password_hash = self.password_hasher.hash_password(password)

        usuario = Usuario(
            id=None,
            nombre=nombre,
            email=email,
            password_hash=password_hash,
            rol=RolUsuario.CONSULTA,
            activo=True
        )

        usuario.validar()
        return self.repo.guardar(usuario)

    def autenticar(
        self,
        email: str,
        password: str
    ) -> Usuario | None:
        if not email or not password:
            return None

        usuario = self.repo.obtener_por_email(
            email.strip().lower()
        )

        if usuario is None or not usuario.activo:
            return None

        password_correcta = self.password_hasher.verify_password(
            password,
            usuario.password_hash
        )

        if not password_correcta:
            return None

        return usuario

    def iniciar_sesion(
        self,
        email: str,
        password: str
    ) -> str | None:
        """Autentica al usuario y genera su token de acceso."""

        if self.jwt_token is None:
            raise RuntimeError(
                "El servicio de tokens JWT no está configurado."
            )

        usuario = self.autenticar(email, password)

        if usuario is None or usuario.id is None:
            return None

        return self.jwt_token.crear_token_acceso(
            usuario_id=usuario.id,
            rol=usuario.rol.value
        )

    def obtener_por_id(self, usuario_id: int) -> Usuario | None:
        return self.repo.obtener_por_id(usuario_id)
