from config.settings import ESTADOS_VALIDOS, PRIORIDADES_VALIDAS, ROLES_VALIDOS
from utils.exceptions import ValidacionError


def validar_texto_no_vacio(valor: str, nombre_campo: str, min_largo: int = 1) -> str:
    if not isinstance(valor, str) or len(valor.strip()) < min_largo:
        raise ValidacionError(
            f"El campo '{nombre_campo}' es obligatorio y debe tener al menos {min_largo} carácter(es)."
        )
    return valor.strip()


def validar_entero_positivo(valor: str, nombre_campo: str) -> int:
    try:
        numero = int(valor)
    except (TypeError, ValueError) as exc:
        raise ValidacionError(f"El campo '{nombre_campo}' debe ser un número entero válido.") from exc
    if numero <= 0:
        raise ValidacionError(f"El campo '{nombre_campo}' debe ser mayor que cero.")
    return numero


def validar_rol(rol: str) -> str:
    if rol not in ROLES_VALIDOS:
        raise ValidacionError(f"Rol no permitido. Use: {', '.join(ROLES_VALIDOS)}.")
    return rol


def validar_prioridad(prioridad: str) -> str:
    if prioridad not in PRIORIDADES_VALIDAS:
        raise ValidacionError(f"Prioridad no permitida. Use: {', '.join(PRIORIDADES_VALIDAS)}.")
    return prioridad


def validar_estado(estado: str) -> str:
    if estado not in ESTADOS_VALIDOS:
        raise ValidacionError(f"Estado no permitido. Use: {', '.join(ESTADOS_VALIDOS)}.")
    return estado
