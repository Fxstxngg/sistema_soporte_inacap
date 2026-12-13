class SoporteError(Exception):
    """Excepción base para errores de negocio del sistema de soporte."""


class AuthError(SoporteError):
    """Error de autenticación o credenciales inválidas."""


class PermisoError(SoporteError):
    """El usuario no posee permisos suficientes para la operación."""


class ValidacionError(SoporteError):
    """Datos de entrada inválidos o incompletos."""


class TransicionEstadoError(SoporteError):
    """Intento de cambiar una solicitud a un estado no permitido por el flujo."""


class RegistroNoEncontradoError(SoporteError):
    """El registro solicitado no existe o está desactivado."""
