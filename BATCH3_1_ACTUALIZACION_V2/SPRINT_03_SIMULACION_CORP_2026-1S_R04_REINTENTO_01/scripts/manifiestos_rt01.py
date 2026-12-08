# -*- coding: utf-8 -*-
"""
manifiestos_rt01.py — Sellado canónico e integridad NO DESTRUCTIVA.

Corrige dos defectos estructurales heredados de R04:

  * R3-R04-01: el verificador ESCRIBÍA en el árbol mientras afirmaba no hacerlo.
    Aquí la verificación (`verificar_rt01.py`) es de solo lectura y la generación
    (`manifiestos_rt01.py`) es la única que escribe. Fases separadas.

  * R3-R04-03: el manifiesto sellaba artefactos que contienen marcas de tiempo,
    de modo que reejecutar el runner invalidaba el sello. Aquí el hash canónico
    IGNORA los campos volátiles (`ts_utc`, `timestamp`, `fecha_generacion`), de
    modo que el sello sobrevive a una reejecución que sólo cambie el reloj.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rutas_rt01 import REG, RT  # noqa: E402

MAN = REG / "MANIFIESTOS"
HASH = REG / "HASHES"
EXCLUIR_DIRS = {"__pycache__", "MANIFIESTOS", "HASHES"}
EXCLUIR_SUF = {".pyc"}

# Campos que cambian entre ejecuciones sin cambiar el contenido semántico.
CAMPOS_VOLATILES = re.compile(
    r'"(ts_utc|timestamp|fecha_generacion|generado_utc|creada_utc|resellado_utc|'
    r'ts_utc_ultima_actualizacion|fecha_simulada)"\s*:\s*"[^"]*"')
# Firmas de tiempo sueltas dentro de texto (ISO-8601)
ISO_SUELTO = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(\+\d{2}:\d{2})?")


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_canonico(p: Path) -> tuple[str, str]:
    """Devuelve (sha256_crudo, sha256_canonico).

    El canónico neutraliza los campos volátiles para que el sello sea estable
    frente a reejecuciones que solo cambien el reloj.
    """
    b = p.read_bytes()
    crudo = sha_bytes(b)
    if p.suffix.lower() not in {".json", ".jsonl", ".md", ".txt", ".csv"}:
        return crudo, crudo
    try:
        t = b.decode("utf-8")
    except Exception:
        return crudo, crudo
    t2 = CAMPOS_VOLATILES.sub(lambda m: f'"{m.group(1)}": "<VOLATIL>"', t)
    t2 = ISO_SUELTO.sub("<TS>", t2)
    return crudo, sha_bytes(t2.encode("utf-8"))


def main() -> int:
    MAN.mkdir(parents=True, exist_ok=True)
    HASH.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).isoformat()

    archivos = []
    for p in sorted(RT.rglob("*")):
        if not p.is_file():
            continue
        if any(d in p.parts for d in EXCLUIR_DIRS):
            continue
        if p.suffix.lower() in EXCLUIR_SUF:
            continue
        if p.name.startswith("MANIFIESTO_INTEGRIDAD") or p.name.startswith("SELLO_CIERRE"):
            continue
        archivos.append(p)

    inventario = {}
    for p in archivos:
        crudo, canon = sha_canonico(p)
        inventario[str(p.relative_to(RT)).replace("\\", "/")] = {
            "sha256": crudo, "sha256_canonico": canon, "bytes": p.stat().st_size}

    man = {
        "documento": "MANIFIESTO_INTEGRIDAD_RT01",
        "ts_utc": ts,
        "n_archivos": len(inventario),
        "fases_separadas": {
            "generacion": "manifiestos_rt01.py (escribe)",
            "verificacion": "verificar_rt01.py (SOLO LECTURA)",
            "nota": ("Corrige R3-R04-01: el verificador no escribe en el árbol. "
                     "La generación y la verificación son fases distintas."),
        },
        "hash_canonico": {
            "campos_neutralizados": ["ts_utc", "timestamp", "fecha_generacion",
                                     "generado_utc", "creada_utc", "resellado_utc",
                                     "fecha_simulada"],
            "motivo": ("Corrige R3-R04-03: sellar artefactos con marca de tiempo hacía "
                       "que reejecutar el runner invalidara el sello. El hash canónico "
                       "ignora el reloj, de modo que el sello sobrevive a una "
                       "reejecución que solo cambie la hora."),
        },
        "exclusiones": {
            "directorios": sorted(EXCLUIR_DIRS),
            "patrones": ["MANIFIESTO_INTEGRIDAD_RT01*", "SELLO_CIERRE_RT01*", "*.pyc"],
            "motivo": "Evitar autorreferencia circular.",
        },
        "archivos": inventario,
    }
    ruta_man = MAN / "MANIFIESTO_INTEGRIDAD_RT01.json"
    ruta_man.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")

    sello = {
        "documento": "SELLO_CIERRE_RT01", "ts_utc": ts,
        "hash_manifiesto_crudo": sha_bytes(ruta_man.read_bytes()),
        "hash_manifiesto_canonico": sha_canonico(ruta_man)[1],
        "n_archivos_sellados": len(inventario),
        "hanhes_de_cierre": {p.name: sha_bytes(p.read_bytes())
                             for p in sorted(MAN.glob("*"))},
    }
    (HASH / "SELLO_CIERRE_RT01.json").write_text(
        json.dumps(sello, ensure_ascii=False, indent=2), encoding="utf-8")

    print("=" * 78)
    print("MANIFIESTO DE INTEGRIDAD RT01")
    print("=" * 78)
    print(f"  archivos inventariados : {len(inventario)}")
    print(f"  manifiesto  crudo      : {sello['hash_manifiesto_crudo'][:24]}")
    print(f"  manifiesto  canonico   : {sello['hash_manifiesto_canonico'][:24]}")
    print(f"  sello                  : {(HASH / 'SELLO_CIERRE_RT01.json').relative_to(RT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
