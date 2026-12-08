# -*- coding: utf-8 -*-
"""
fuente_rt01.py — Ingesta de 2026-1S, perfilamiento seguro y seudonimización.

Correcciones heredadas que se aplican en el origen:
  * R2-R04-03: la AUSENCIA de docente NUNCA recibe token de identidad. Se detecta
    por nulo real o por el literal 'nan'/'none' que produce una normalización
    ingenua, y se marca con la constante DOC_SIN_ASIGNAR.
  * ADV-R04-08/R3-R04-02: se declaran los TRES universos de filas (brutas, útiles,
    descartadas) para que ninguna cifra sea ambigua.
  * El perfilador es falla-cerrado y no emite valores de columnas protegidas.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import re
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boveda_rt01 as boveda  # noqa: E402
from rutas_rt01 import D01, FUENTE, SHA256_FUENTE  # noqa: E402

FILA_ENCABEZADO = 2  # 1-indexada, verificada empíricamente

PATRONES_PROTEGIDOS = [
    (r"doc\.?\s*profesor", "identificador_directo"),
    (r"documento|cedula|identificacion", "identificador_directo"),
    (r"nombre\s*(del?\s*)?(profesor|docente)|profesor|docente", "personal"),
    (r"correo|e-?mail|celular|tel[eé]fono|direcci[oó]n", "personal"),
    (r"descripci[oó]n\s*grupo|nombre\s*asignatura|actividad", "cuasi_identificador"),
    (r"sal[oó]n|edificio|sede|espacio", "cuasi_identificador"),
]
NIVELES_PROTEGIDOS = {"identificador_directo", "personal", "cuasi_identificador",
                      "no_clasificado"}


def sha256_archivo(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def norm_texto(v) -> str:
    if v is None:
        return ""
    t = unicodedata.normalize("NFKD", str(v))
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", t).strip().upper()


def norm_id(v) -> str:
    """Normaliza un identificador. Devuelve '' si representa AUSENCIA."""
    if v is None:
        return ""
    s = str(v).strip()
    if s == "" or s.lower() in {"nan", "none", "null", "na", "n/a", "-"}:
        return ""
    if re.fullmatch(r"\d+\.0", s):
        s = s[:-2]
    return s


def clasificar_columna(nombre: str) -> str:
    n = norm_texto(nombre).lower()
    for pat, nivel in PATRONES_PROTEGIDOS:
        if re.search(pat, n):
            return nivel
    return "no_clasificado"


def tok(clave: bytes, dominio: str, valor: str, prefijo: str) -> str:
    m = hmac.new(clave, f"{dominio}|{valor}".encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{prefijo}_{m[:20]}"


# --------------------------------------------------------------------------
def verificar_fuente() -> dict:
    if not FUENTE.exists():
        raise FileNotFoundError(f"No existe la fuente: {FUENTE}")
    real = sha256_archivo(FUENTE)
    return {
        "ruta": str(FUENTE), "nombre": FUENTE.name, "bytes": FUENTE.stat().st_size,
        "sha256_calculado": real, "sha256_esperado": SHA256_FUENTE,
        "sha256_coincide": real == SHA256_FUENTE, "modo_apertura": "SOLO_LECTURA",
    }


def cargar() -> tuple[pd.DataFrame, dict, pd.DataFrame]:
    """Devuelve (df_util, meta_universos, df_bruto)."""
    import openpyxl
    wb = openpyxl.load_workbook(FUENTE, read_only=True, data_only=True)
    hoja = wb.sheetnames[0]
    max_row = wb[hoja].max_row
    wb.close()

    bruto = pd.read_excel(FUENTE, sheet_name=hoja, header=FILA_ENCABEZADO - 1,
                          engine="openpyxl")
    columnas_todas = [str(c) for c in bruto.columns]
    utiles = [c for c in bruto.columns if not str(c).startswith("Unnamed")]
    descartadas = [str(c) for c in bruto.columns if str(c).startswith("Unnamed")]

    util = bruto[utiles].copy()
    n_antes = len(util)
    util = util.dropna(how="all").reset_index(drop=True)
    n_despues = len(util)

    meta = {
        "hoja": hoja,
        "max_row_openpyxl": int(max_row),
        "fila_encabezado_1indexada": FILA_ENCABEZADO,
        "universos_de_filas": {
            "filas_brutas_excel": int(len(bruto)),
            "filas_tras_descartar_columnas_no_informativas": int(n_antes),
            "filas_utiles_finales": int(n_despues),
            "filas_descartadas_por_dropna": int(n_antes - n_despues),
            "nota": ("Tres universos distintos. La fila descartada es un PIE DE "
                     "IMPRESIÓN alojado en una columna 'Unnamed': tiene contenido, "
                     "por eso dropna(how='all') sobre las 28 columnas no la quita; "
                     "el filtro real es el descarte previo de columnas no informativas."),
        },
        "columnas_totales": columnas_todas,
        "columnas_utiles": [str(c) for c in utiles],
        "columnas_no_informativas": descartadas,
    }
    return util, meta, bruto


def perfilar_seguro(df: pd.DataFrame) -> dict:
    columnas, detalle = [], {}
    for c in df.columns:
        nivel = clasificar_columna(str(c))
        s = df[c]
        d = {
            "columna": str(c), "nivel_sensibilidad": nivel,
            "nulos": int(s.isna().sum()), "no_nulos": int(s.notna().sum()),
            "pct_nulos": round(100.0 * s.isna().mean(), 4),
            "valores_distintos": int(s.nunique(dropna=True)),
        }
        if nivel in NIVELES_PROTEGIDOS:
            d["seudonimizado"] = nivel == "cuasi_identificador"
            d["suprimido"] = True
            d["nota"] = ("Columna protegida: solo conteos agregados. "
                         "No se emiten top_valores ni ejemplos.")
        else:
            d["seudonimizado"] = False
            d["suprimido"] = False
            d["top_valores"] = [[str(k), int(v)] for k, v in
                                s.value_counts().head(5).items()]
        columnas.append(d)
        detalle[str(c)] = nivel
    return {"n_filas": int(len(df)), "n_columnas": int(len(df.columns)),
            "columnas": columnas, "clasificacion": detalle,
            "protegidas": [d["columna"] for d in columnas
                           if d["nivel_sensibilidad"] in NIVELES_PROTEGIDOS]}


def seudonimizar(df: pd.DataFrame, claves: dict) -> tuple[pd.DataFrame, dict]:
    kd, ka, ku = claves["docente"], claves["asignatura"], claves["unidad"]
    col_doc, col_asi, col_gru, col_per = "Doc.Profesor", "Id. Asignatura", "Grupo", "Periodo"

    doc = df[col_doc].map(norm_id)
    asi = df[col_asi].map(norm_id)
    gru = df[col_gru].map(norm_id)
    per = df[col_per].map(norm_id)

    out = pd.DataFrame(index=df.index)
    # R2-R04-03: la ausencia se representa con la constante, nunca con un HMAC.
    out["DOCENTE_TOKEN"] = [tok(kd, "docente", v, "DOC") if v else "DOC_SIN_ASIGNAR"
                            for v in doc]
    out["ASIGNATURA_TOKEN"] = [tok(ka, "asignatura", v, "ASI") if v else "ASI_SIN_CODIGO"
                               for v in asi]
    out["UNIDAD_TOKEN"] = [tok(ku, "unidad", f"{p}|{a}|{g}", "UNI")
                           for p, a, g in zip(per, asi, gru)]
    out["PERIODO_TOKEN"] = [tok(ku, "periodo", v, "PER") if v else "PER_SIN_PERIODO"
                            for v in per]
    out["GRUPO_NUM"] = gru
    for col_out, col_in, dom, pre in [
            ("AREA_TOKEN", "Nombre Area", "area", "ARE"),
            ("DEPARTAMENTO_TOKEN", "Nombre Departamento", "departamento", "DEP"),
            ("SEDE_TOKEN", "Sede", "sede", "SED"),
            ("EDIFICIO_TOKEN", "Edificio", "edificio", "EDI"),
            ("SALON_TOKEN", "Salón", "salon", "SAL")]:
        out[col_out] = [tok(ka, dom, norm_texto(v), pre) for v in df[col_in].fillna("")]
    for nombre, col in [("CREDITOS", "Créditos"), ("CAPACIDAD", "Capacidad"),
                        ("INSCRITOS", "Inscritos")]:
        out[nombre] = pd.to_numeric(df[col], errors="coerce")
    for nombre, col in [("TURNO", "Turno"), ("IDIOMA", "Idioma"), ("ACTIVO", "Activo"),
                        ("DIA", "Dia"), ("HORA_INI", "Hora Ini"), ("HORA_FIN", "Hora Fin"),
                        ("FECHA_INI", "Fecha Ini."), ("FECHA_FIN", "Fecha Fin"),
                        ("PRINCIPAL", "Principal")]:
        out[nombre] = df[col].astype("string")
    out["LARGO_DESCRIPCION_GRUPO"] = df["Descripción Grupo"].astype("string").str.len().fillna(0).astype(int)
    out["LARGO_NOMBRE_ASIGNATURA"] = df["Nombre Asignatura"].astype("string").str.len().fillna(0).astype(int)
    out["LARGO_ACTIVIDAD"] = df["Actividad"].astype("string").str.len().fillna(0).astype(int)

    # Control de ausencia (defecto R2-R04-03)
    n_aus = int((out["DOCENTE_TOKEN"] == "DOC_SIN_ASIGNAR").sum())
    n_nulos = int(df[col_doc].isna().sum())
    sospechosos = [t for t in out["DOCENTE_TOKEN"].unique()
                   if t != "DOC_SIN_ASIGNAR" and (out["DOCENTE_TOKEN"] == t).sum() > 0.30 * len(out)]
    control = {
        "control": "AUSENCIA_DE_DOCENTE_NO_ES_IDENTIDAD",
        "filas_ausente": n_aus, "nulos_en_fuente": n_nulos,
        "coincide": n_aus == n_nulos,
        "tokens_hmac_que_parecen_ausencia": sospechosos,
        "docentes_reales_distintos": int(out.loc[out["DOCENTE_TOKEN"] != "DOC_SIN_ASIGNAR",
                                                 "DOCENTE_TOKEN"].nunique()),
        "veredicto": "PASA" if (n_aus == n_nulos and not sospechosos) else "FALLA",
    }
    return out, control


def construir_unidades(df_orig: pd.DataFrame, df_seud: pd.DataFrame) -> pd.DataFrame:
    """Un registro por unidad, con rasgos agregados. Unidad = Periodo+Asig+Grupo."""
    df = pd.concat([df_orig.reset_index(drop=True), df_seud.reset_index(drop=True)], axis=1)
    filas = []
    for utoken, g in df.groupby("UNIDAD_TOKEN", sort=False):
        docs = g.loc[g["DOCENTE_TOKEN"] != "DOC_SIN_ASIGNAR", "DOCENTE_TOKEN"]
        filas.append({
            "UNIDAD_TOKEN": utoken,
            "ASIGNATURA_TOKEN": g["ASIGNATURA_TOKEN"].iloc[0],
            "AREA_TOKEN": g["AREA_TOKEN"].iloc[0],
            "DEPARTAMENTO_TOKEN": g["DEPARTAMENTO_TOKEN"].iloc[0],
            "GRUPO_NUM": g["GRUPO_NUM"].iloc[0],
            "n_actividades": int(len(g)),
            "n_docentes": int(docs.nunique()),
            "n_dias_distintos": int(g["DIA"].nunique()),
            "n_salones_distintos": int(g["SALON_TOKEN"].nunique()),
            "n_sedes_distintas": int(g["SEDE_TOKEN"].nunique()),
            "n_turnos_distintos": int(g["TURNO"].nunique()),
            "n_idiomas": int(g["IDIOMA"].nunique()),
            "creditos": (None if pd.isna(g["CREDITOS"].iloc[0]) else float(g["CREDITOS"].iloc[0])),
            "capacidad_max": (None if g["CAPACIDAD"].isna().all() else float(g["CAPACIDAD"].max())),
            "inscritos_max": (None if g["INSCRITOS"].isna().all() else float(g["INSCRITOS"].max())),
            "pct_activo": round(float((g["ACTIVO"].astype(str).str.upper() == "S").mean()), 6),
            "n_activos": int((g["ACTIVO"].astype(str).str.upper() == "S").sum()),
            "n_inactivos": int((g["ACTIVO"].astype(str).str.upper() != "S").sum()),
            "tiene_capacidad": bool(g["CAPACIDAD"].notna().any()),
            "tiene_inscritos": bool(g["INSCRITOS"].notna().any()),
            "tiene_creditos": bool(g["CREDITOS"].notna().any()),
            "largo_desc_grupo": int(g["LARGO_DESCRIPCION_GRUPO"].max()),
            "largo_nombre_asig": int(g["LARGO_NOMBRE_ASIGNATURA"].max()),
            "hora_min": str(g["HORA_INI"].dropna().min()) if g["HORA_INI"].notna().any() else None,
            "hora_max": str(g["HORA_FIN"].dropna().max()) if g["HORA_FIN"].notna().any() else None,
            "fecha_ini": str(g["FECHA_INI"].dropna().min()) if g["FECHA_INI"].notna().any() else None,
        })
    return pd.DataFrame(filas)


def main() -> int:
    D01.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).isoformat()
    vf = verificar_fuente()
    if not vf["sha256_coincide"]:
        print("SHA-256 NO COINCIDE. Se detiene.")
        return 1

    df, meta, bruto = cargar()
    perfil = perfilar_seguro(df)
    claves = boveda.cargar_claves()
    df_seud, control_aus = seudonimizar(df, claves)

    df_export = df_seud.copy()
    df_export.insert(0, "FILA_FUENTE", range(len(df_export)))
    df_export.to_parquet(D01 / "UNIDADES_2026_1S_ACTIVIDADES.parquet", index=False)

    unidades = construir_unidades(df, df_seud)
    unidades.to_parquet(D01 / "UNIDADES_2026_1S.parquet", index=False)

    # Tabla de correspondencia SOLO a la bóveda
    mapa = {
        "docente": sorted({(t, v) for t, v in zip(df_seud["DOCENTE_TOKEN"],
                                                  df["Doc.Profesor"].map(norm_id)) if v}),
        "asignatura": sorted({(t, v) for t, v in zip(df_seud["ASIGNATURA_TOKEN"],
                                                     df["Id. Asignatura"].map(norm_id)) if v}),
    }
    (boveda.BOVEDA / "TABLA_CORRESPONDENCIA_RT01.json.enc").write_bytes(
        boveda._proteger(json.dumps({k: [[a, b] for a, b in v] for k, v in mapa.items()},
                                    ensure_ascii=False).encode("utf-8"),
                         "RT01_TABLA_CORRESPONDENCIA"))

    inventario = {
        "documento": "INVENTARIO_2026_1S", "ts_utc": ts, "fuente": vf,
        "carga": meta, "perfil_seguro": perfil,
        "control_ausencia_docente": control_aus,
        "resumen": {
            "unidades": int(unidades["UNIDAD_TOKEN"].nunique()),
            "actividades": int(len(df)),
            "asignaturas": int(unidades["ASIGNATURA_TOKEN"].nunique()),
            "docentes_reales": control_aus["docentes_reales_distintos"],
            "areas": int(unidades["AREA_TOKEN"].nunique()),
        },
        "tabla_correspondencia": {"ubicacion": "BOVEDA_FUERA_DEL_ARBOL",
                                  "dentro_del_arbol": False,
                                  "proteccion": "DPAPI_WINDOWS_USER_SCOPE"},
        "control_boveda": boveda.verificar_aislamiento(),
    }
    (D01 / "INVENTARIO_2026_1S.json").write_text(
        json.dumps(inventario, ensure_ascii=False, indent=2), encoding="utf-8")

    manifiesto = {
        "documento": "MANIFIESTO_FUENTE", "ts_utc": ts,
        "sha256_fuente": vf["sha256_calculado"],
        "sha256_salidas": {},
        "supresiones": ["Nombre Profesor", "Doc.Profesor", "Nombre Asignatura",
                        "Descripción Grupo", "Actividad", "Id Actividad", "Id. Asignatura",
                        "Salón", "Edificio", "Sede", "Nombre Area", "Nombre Departamento"],
        "universos_de_filas": meta["universos_de_filas"],
    }
    for n in ["UNIDADES_2026_1S.parquet", "UNIDADES_2026_1S_ACTIVIDADES.parquet",
              "INVENTARIO_2026_1S.json"]:
        p = D01 / n
        if p.exists():
            manifiesto["sha256_salidas"][n] = sha256_archivo(p)
    (D01 / "MANIFIESTO_FUENTE.json").write_text(
        json.dumps(manifiesto, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps({
        "sha256_coincide": vf["sha256_coincide"],
        "universos": meta["universos_de_filas"],
        "unidades": inventario["resumen"]["unidades"],
        "actividades": inventario["resumen"]["actividades"],
        "asignaturas": inventario["resumen"]["asignaturas"],
        "docentes_reales": inventario["resumen"]["docentes_reales"],
        "control_ausencia": control_aus["veredicto"],
        "coincide_ausencia": control_aus["coincide"],
        "boveda": inventario["control_boveda"]["veredicto"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
