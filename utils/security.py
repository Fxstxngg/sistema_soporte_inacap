import hashlib
import hmac
import os
from config.settings import HASH_ITERATIONS


def hashear_password(password_plano: str) -> str:
    """Genera un hash seguro PBKDF2-HMAC-SHA256 con salt aleatorio."""
    if not password_plano or not password_plano.strip() or len(password_plano) < 6:
        raise ValueError("La contraseña debe tener al menos 6 caracteres.")
    salt = os.urandom(16)
    clave_derivada = hashlib.pbkdf2_hmac(
        "sha256",
        password_plano.encode("utf-8"),
        salt,
        HASH_ITERATIONS,
    )
    return f"{salt.hex()}:{clave_derivada.hex()}"


def verificar_password(password_plano: str, password_almacenada: str) -> bool:
    """Verifica en tiempo constante si la contraseña coincide con el hash guardado."""
    try:
        salt_hex, hash_hex = password_almacenada.split(":")
        salt = bytes.fromhex(salt_hex)
        hash_esperado = bytes.fromhex(hash_hex)
    except ValueError:
        return False

    hash_calculado = hashlib.pbkdf2_hmac(
        "sha256",
        password_plano.encode("utf-8"),
        salt,
        HASH_ITERATIONS,
    )
    return hmac.compare_digest(hash_calculado, hash_esperado)
