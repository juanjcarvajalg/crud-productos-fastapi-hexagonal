
class RepositoryError(Exception):
    """Error controlado producido durante una operación del repositorio."""
    pass


class EmailUsuarioDuplicadoError(Exception):
    """Se intenta registrar un correo electrónico ya existente."""
    pass
