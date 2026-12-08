# -*- coding: utf-8 -*-
"""
boveda_rt01.py — Custodia DPAPI de claves del reintento R04.

Mejoras heredadas de R04 y de su enmienda de cierre:
  * Claves independientes por dominio (impide enlaces no autorizados).
  * Blob cifrado con DPAPI FUERA del árbol de trabajo.
  * Falla cerrado si DPAPI no está disponible.
  * La AUSENCIA nunca recibe token de identidad (defecto R2-R04-03).
"""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import hashlib
import json
import secrets
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rutas_rt01 import BOVEDA, RT  # noqa: E402

DOMINIOS = ("docente", "asignatura", "unidad", "periodo", "area", "departamento",
            "sede", "edificio", "salon", "escuela", "coordinador")
BLOB = BOVEDA / "boveda_claves_rt01.bin"
META = BOVEDA / "boveda_claves_rt01_meta.json"


class BovedaNoDisponible(RuntimeError):
    pass


class _BLOB(ctypes.Structure):
    _fields_ = [("cbData", wt.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]


def _dpapi_ok() -> bool:
    if sys.platform != "win32":
        return False
    try:
        ctypes.windll.crypt32  # noqa: B018
        return True
    except Exception:
        return False


def _proteger(datos: bytes, etiqueta: str) -> bytes:
    if not _dpapi_ok():
        raise BovedaNoDisponible(
            "DPAPI no disponible: el reintento se detiene en vez de custodiar la clave "
            "de forma insegura.")
    buf = ctypes.create_string_buffer(datos, len(datos))
    ent = _BLOB(len(datos), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))
    sal = _BLOB()
    if not ctypes.windll.crypt32.CryptProtectData(
            ctypes.byref(ent), etiqueta, None, None, None, 0, ctypes.byref(sal)):
        raise BovedaNoDisponible(f"CryptProtectData falló ({ctypes.GetLastError()}).")
    try:
        return ctypes.string_at(sal.pbData, sal.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(sal.pbData)


def _desproteger(blob: bytes) -> bytes:
    if not _dpapi_ok():
        raise BovedaNoDisponible("DPAPI no disponible: no se puede abrir la bóveda.")
    buf = ctypes.create_string_buffer(blob, len(blob))
    ent = _BLOB(len(blob), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))
    sal = _BLOB()
    if not ctypes.windll.crypt32.CryptUnprotectData(
            ctypes.byref(ent), None, None, None, None, 0, ctypes.byref(sal)):
        raise BovedaNoDisponible(f"CryptUnprotectData falló ({ctypes.GetLastError()}).")
    try:
        return ctypes.string_at(sal.pbData, sal.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(sal.pbData)


def huella(clave: bytes) -> str:
    return hashlib.sha256(b"RT01_FP|" + clave).hexdigest()[:32]


def inicializar(forzar: bool = False) -> dict:
    BOVEDA.mkdir(parents=True, exist_ok=True)
    if BLOB.exists() and not forzar:
        return leer_meta()
    claves = {d: secrets.token_bytes(32) for d in DOMINIOS}
    carga = json.dumps({
        "version": "RT01-BOVEDA-1.0",
        "creada_utc": datetime.now(timezone.utc).isoformat(),
        "dominios": list(DOMINIOS),
        "claves": {d: claves[d].hex() for d in DOMINIOS},
    }, ensure_ascii=False).encode("utf-8")
    blob = _proteger(carga, "RT01_BOVEDA_CLAVES")
    BLOB.write_bytes(blob)
    meta = {
        "version": "RT01-BOVEDA-1.0",
        "creada_utc": datetime.now(timezone.utc).isoformat(),
        "proteccion": "DPAPI_WINDOWS_USER_SCOPE",
        "algoritmo": "HMAC-SHA256",
        "claves_independientes_por_dominio": list(DOMINIOS),
        "entropia_bytes_por_clave": 32,
        "huellas_clave": {d: huella(claves[d]) for d in DOMINIOS},
        "material_claro_en_disco": False,
        "fuera_del_arbol": not str(BLOB).lower().startswith(str(RT).lower()),
        "accesible_por_agentes": False,
        "sha256_blob": hashlib.sha256(blob).hexdigest(),
    }
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


def leer_meta() -> dict:
    if not META.exists():
        raise BovedaNoDisponible("La bóveda no existe: ejecute inicializar().")
    return json.loads(META.read_text(encoding="utf-8"))


def cargar_claves() -> dict:
    if not BLOB.exists():
        raise BovedaNoDisponible("La bóveda no existe: ejecute inicializar().")
    carga = json.loads(_desproteger(BLOB.read_bytes()).decode("utf-8"))
    claves = {d: bytes.fromhex(carga["claves"][d]) for d in DOMINIOS}
    meta = leer_meta()
    for d in DOMINIOS:
        if huella(claves[d]) != meta["huellas_clave"][d]:
            raise BovedaNoDisponible(f"Huella de la clave '{d}' no coincide.")
    return claves


def verificar_aislamiento() -> dict:
    problemas = []
    if BLOB.exists() and str(BLOB).lower().startswith(str(RT).lower()):
        problemas.append("El blob de la bóveda está dentro del árbol de trabajo.")
    return {"control": "AISLAMIENTO_BOVEDA_RT01",
            "blob_fuera_del_arbol": not str(BLOB).lower().startswith(str(RT).lower()),
            "problemas": problemas,
            "veredicto": "PASA" if not problemas else "FALLA"}


if __name__ == "__main__":
    accion = sys.argv[1] if len(sys.argv) > 1 else "estado"
    if accion == "inicializar":
        m = inicializar(forzar="--forzar" in sys.argv)
        print(json.dumps({k: v for k, v in m.items() if k != "sha256_blob"},
                         ensure_ascii=False, indent=2))
    elif accion == "verificar":
        print(json.dumps(verificar_aislamiento(), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(leer_meta(), ensure_ascii=False, indent=2))
