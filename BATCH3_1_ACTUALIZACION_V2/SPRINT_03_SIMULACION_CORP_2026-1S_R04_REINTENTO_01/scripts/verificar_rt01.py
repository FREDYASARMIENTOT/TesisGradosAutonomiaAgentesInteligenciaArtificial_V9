# -*- coding: utf-8 -*-
"""
verificar_rt01.py — Verificación de integridad de SOLO LECTURA.

Corrige R3-R04-01: este verificador NO escribe NINGÚN archivo dentro del árbol.
Su salida se imprime por consola y, opcionalmente, se redirige FUERA del árbol
desde el runner. No modifica el manifiesto ni ningún artefacto sellado.

Distingue dos verificaciones:
  * sha256 CRUDO     — debe coincidir si nada cambió en el archivo.
  * sha256 CANÓNICO  — debe coincidir aunque cambie el reloj (campos volátiles
                       neutralizados). Es el sello estable frente a reejecución.

Veredicto PASA si TODOS los hashes canónicos coinciden (el sello es estable) y
no falta ningún archivo. Los archivos cuyo hash crudo cambió solo por el reloj
se reportan aparte como `volatiles`, que NO es un fallo de custodia.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rutas_rt01 import REG, RT  # noqa: E402

MAN = REG / "MANIFIESTOS" / "MANIFIESTO_INTEGRIDAD_RT01.json"
CAMPOS_VOLATILES = re.compile(
    r'"(ts_utc|timestamp|fecha_generacion|generado_utc|creada_utc|resellado_utc|'
    r'ts_utc_ultima_actualizacion|fecha_simulada)"\s*:\s*"[^"]*"')
ISO_SUELTO = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(\+\d{2}:\d{2})?")


def canonico(p: Path) -> str:
    b = p.read_bytes()
    if p.suffix.lower() not in {".json", ".jsonl", ".md", ".txt", ".csv"}:
        return hashlib.sha256(b).hexdigest()
    try:
        t = b.decode("utf-8")
    except Exception:
        return hashlib.sha256(b).hexdigest()
    t = CAMPOS_VOLATILES.sub(lambda m: f'"{m.group(1)}": "<VOLATIL>"', t)
    t = ISO_SUELTO.sub("<TS>", t)
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def main() -> int:
    if not MAN.exists():
        print(json.dumps({"veredicto": "FALLA",
                          "motivo": "No existe el manifiesto de integridad."},
                         ensure_ascii=False, indent=2))
        return 1

    man = json.loads(MAN.read_text(encoding="utf-8"))
    archivos = man["archivos"]

    ok_canon, volatiles, rotos, ausentes = [], [], [], []
    for nombre, meta in archivos.items():
        p = RT / nombre
        if not p.exists():
            ausentes.append(nombre)
            continue
        c = canonico(p)
        if c == meta.get("sha256_canonico"):
            ok_canon.append(nombre)
        else:
            rotos.append({"archivo": nombre,
                          "esperado_canonico": meta.get("sha256_canonico", "")[:16],
                          "real_canonico": c[:16]})
            continue
        # Verificación cruda informativa
        crudo = hashlib.sha256(p.read_bytes()).hexdigest()
        if crudo != meta.get("sha256"):
            volatiles.append(nombre)

    res = {
        "documento": "RESULTADO_VERIFICACION_INTEGRIDAD_RT01",
        "corrige": "R3-R04-01 (el verificador escribía en el árbol)",
        "escribe_en_el_arbol": False,
        "n_archivos": len(archivos),
        "canonicos_ok": len(ok_canon),
        "canonicos_rotos": len(rotos),
        "volatiles_solo_por_reloj": len(volatiles),
        "ausentes": ausentes,
        "detalle_rotos": rotos[:20],
        "detalle_volatiles": volatiles[:20],
        "nota": ("El veredicto se basa en el hash CANÓNICO, que neutraliza los campos "
                 "de tiempo. Un archivo que solo cambió de reloj NO es un fallo de "
                 "custodia: es el comportamiento esperado de un artefacto regenerado."),
        "veredicto": "PASA" if (not rotos and not ausentes) else "FALLA",
    }
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["veredicto"] == "PASA" else 1


if __name__ == "__main__":
    raise SystemExit(main())
