"""Ejecutor del experimento R06: los diez pasos sobre datos reales.

Este módulo ejecuta el experimento completo y **mide** cada cifra que publica. No
declara ningún valor que no haya calculado.

Los diez pasos, en el orden exigido por el diseño:

    1. Identificar y delimitar la unidad analítica
    2. Reconstruir las evidencias institucionales (con disciplina temporal)
    3. Simular las decisiones humanas (cuatro roles)
    4. Construir la referencia experimental Y_ref_simulada
    5. Ejecutar los cinco jueces artificiales
    6. Construir las particiones experimentales
    7. Calibrar con PAV (ajuste exclusivo en TRAIN)
    8. Evaluar con CORP y métricas complementarias
    9. Bootstrap agrupado e intervalos de confianza
   10. Evaluar, corregir y generar una nueva versión (R06A)

Estados que este ejecutor publica y que **no** se confunden entre sí:

    SIMULACION_EJECUTADA · EVALUACION_ESTADISTICA_EJECUTADA
    VALIDACION_HUMANA_REAL_PENDIENTE · VALIDACION_INSTITUCIONAL_PENDIENTE
"""

from __future__ import annotations

import hashlib
import json
import platform
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

import numpy as np

from app.services.oferta_reader import LectorOferta
from app.services.r06_adaptador_oferta import AdaptadorOfertaR06
from app.services.r06_bootstrap import (
    bootstrap_agrupado,
    bootstrap_comparacion_antes_despues,
)
from app.services.r06_calibracion import (
    ADVERTENCIA_CALIBRACION_VS_DISCRIMINACION,
    ajustar_y_evaluar_pav,
    auc_con_aplicabilidad,
    brier_paso_a_paso,
    descomponer_brier,
    ece_paso_a_paso,
    linea_base_constante,
    log_loss_paso_a_paso,
    pr_auc_con_aplicabilidad,
)
from engines.simulation.contratos import (
    ESTADO_VALIDACION_HUMANA,
    ESTADO_VALIDACION_INSTITUCIONAL,
    NATURALEZA_REFERENCIA,
    ROLES_DECISORES,
    validar_trazabilidad,
)
from engines.simulation.jueces import (
    JUECES,
    PESOS_JUECES,
    combinacion_ponderada,
    ejecutar_jueces,
    verificar_pesos_jueces,
)
from engines.simulation.particiones import (
    construir_particiones,
    clave_estrato,
    estratos_por_defecto,
    muestrear_estratificado,
    verificar_no_fuga,
    verificar_test_reservado,
)
from engines.simulation.simulador import (
    SimuladorDecisionesHumanas,
    sensibilidad_por_semilla,
    verificar_no_circularidad,
)

VERSION_R06 = "R06-1.0.0"
VERSION_R06A = "R06A-1.1.0"

#: Semillas del experimento. Una principal y tres de sensibilidad.
SEMILLA_PRINCIPAL = 20260101
SEMILLAS_SENSIBILIDAD = (20260101, 20260202, 20260303)
SEMILLA_PARTICION = 20260101
SEMILLA_BOOTSTRAP = 20260101

N_REPLICAS_BOOTSTRAP = 1000


def _ahora() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _hash_canonico(valor: Any) -> str:
    canon = json.dumps(valor, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


class _CodificadorJSON(json.JSONEncoder):
    """Codificador que no rompe con tipos de NumPy."""

    def default(self, o: Any) -> Any:
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        return super().default(o)


def json_dumps(obj: Any, **kw: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2, cls=_CodificadorJSON, **kw)


# ---------------------------------------------------------------------------
# Registro de métricas por juez y partición
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class RegistroJuez:
    """Probabilidades y referencia de un juez sobre una partición."""

    juez: str
    unidades: list[str] = field(default_factory=list)
    grupos: list[str] = field(default_factory=list)
    p_inicial: list[float] = field(default_factory=list)
    p_calibrada: list[float] = field(default_factory=list)
    y_ref: list[int] = field(default_factory=list)
    decisiones: list[str] = field(default_factory=list)

    def matriz(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        return (
            np.asarray(self.y_ref, dtype=int),
            np.asarray(self.p_inicial, dtype=float),
            np.asarray(self.p_calibrada, dtype=float),
        )


# ---------------------------------------------------------------------------
# Ejecutor
# ---------------------------------------------------------------------------


class EjecutorR06:
    """Ejecuta el experimento R06 completo sobre una fuente de oferta."""

    def __init__(
        self,
        ruta_fuente: str | Path,
        *,
        periodo: str,
        tamano_muestra: int = 240,
        salida: str | Path | None = None,
        n_replicas_bootstrap: int = N_REPLICAS_BOOTSTRAP,
    ) -> None:
        self.ruta_fuente = Path(ruta_fuente)
        self.periodo = periodo
        self.tamano_muestra = tamano_muestra
        self.salida = Path(salida) if salida else None
        self.n_replicas_bootstrap = n_replicas_bootstrap
        self.t0 = time.perf_counter()
        self.bitacora: list[dict[str, Any]] = []

    # -- utilidades ---------------------------------------------------------

    def _paso(self, numero: int, nombre: str, detalle: dict[str, Any]) -> None:
        self.bitacora.append(
            {
                "paso": numero,
                "nombre": nombre,
                "instante": _ahora(),
                "tiempo_acumulado_segundos": round(
                    time.perf_counter() - self.t0, 3
                ),
                "detalle": detalle,
            }
        )

    # -- PASO 1 -------------------------------------------------------------

    def paso1_unidad_analitica(self, lector: LectorOferta) -> dict[str, Any]:
        """Delimita la unidad analítica y mide sus cifras."""
        inv = lector.inventariar()
        unidades = lector.unidades()

        filas_por_unidad: dict[int, int] = {}
        sin_docente = 0
        incompletas = 0
        for uid in unidades:
            campos = lector.campos_de_unidad(uid)
            n = int(campos.get("n_filas") or 0)
            filas_por_unidad[n] = filas_por_unidad.get(n, 0) + 1
            if not campos.get("n_docentes_distintos"):
                sin_docente += 1
            if any(
                campos.get(c) is None
                for c in ("creditos", "nombre_area", "n_filas")
            ):
                incompletas += 1

        n_unidades = len(unidades)
        n_filas = inv.filas_leidas
        res = {
            "periodo": self.periodo,
            "archivo": inv.archivo,
            "sha256_fuente": inv.sha256,
            "unidad_de_analisis": "(Periodo, Id. Asignatura, Grupo)",
            "total_filas": n_filas,
            "total_unidades": n_unidades,
            "formula_filas_promedio": "filas_promedio = total_filas / total_unidades",
            "sustitucion_filas_promedio": f"{n_filas} / {n_unidades}",
            "filas_promedio_por_unidad": (
                round(n_filas / n_unidades, 4) if n_unidades else None
            ),
            "distribucion_filas_por_unidad": dict(sorted(filas_por_unidad.items())),
            "unidades_sin_docente": sin_docente,
            "formula_pct_sin_docente": "(unidades_sin_docente / total_unidades) * 100",
            "sustitucion_pct_sin_docente": (
                f"({sin_docente} / {n_unidades}) * 100" if n_unidades else None
            ),
            "pct_sin_docente": (
                round(100.0 * sin_docente / n_unidades, 2) if n_unidades else None
            ),
            "unidades_con_informacion_incompleta": incompletas,
            "pct_incompletas": (
                round(100.0 * incompletas / n_unidades, 2) if n_unidades else None
            ),
            "filas_pie_impresion_excluidas": inv.filas_pie_impresion,
            "nota_pie_impresion": (
                "La fila de pie de impresión de la exportación se excluye: no es "
                "un registro de oferta. Esto explica la diferencia entre 31.945 y "
                "31.944 filas documentada entre rondas."
            ),
            "unidades_por_nivel": dict(sorted(inv.unidades_por_nivel.items())),
            "advertencia_unidad": (
                "Las filas NO son decisiones independientes: la unidad de "
                "evaluación es la asignatura-grupo-periodo."
            ),
        }
        self._paso(1, "Identificar y delimitar la unidad analítica", {
            "total_filas": n_filas,
            "total_unidades": n_unidades,
            "filas_promedio": res["filas_promedio_por_unidad"],
            "pct_sin_docente": res["pct_sin_docente"],
        })
        return res

    # -- PASO 2 -------------------------------------------------------------

    def paso2_evidencias(
        self, adaptador: AdaptadorOfertaR06, unidades: Sequence[str]
    ) -> dict[str, Any]:
        """Reconstruye las evidencias con su clasificación temporal."""
        conteo_tipo: dict[str, int] = {}
        conteo_nombre: dict[str, dict[str, int]] = {}
        for uid in unidades:
            ctx = adaptador.contexto_de_unidad(uid)
            for nombre, ev in ctx.evidencias.items():
                conteo_tipo[ev.tipo] = conteo_tipo.get(ev.tipo, 0) + 1
                d = conteo_nombre.setdefault(nombre, {})
                d[ev.tipo] = d.get(ev.tipo, 0) + 1

        res = {
            "periodo": self.periodo,
            "n_unidades": len(unidades),
            "clasificacion_temporal": {
                "PREVIA": "Disponible al construir la oferta.",
                "POSTERIOR": "Posterior a la publicación. NO disponible al decidir.",
                "AUSENTE": "La fuente no informa. No es evidencia negativa.",
                "INFERIDA": "Derivada por regla declarada, no leída de la fuente.",
            },
            "conteo_por_tipo": dict(sorted(conteo_tipo.items())),
            "conteo_por_evidencia": {
                k: dict(sorted(v.items()))
                for k, v in sorted(conteo_nombre.items())
            },
            "evidencia_posterior_declarada": [
                "inscritos (respuesta observable de estudiantes)"
            ],
            "correspondencia_campos": AdaptadorOfertaR06.correspondencia_campos(),
            "disciplina_temporal": (
                "El motor filtra las evidencias por rol: los tres roles técnicos "
                "solo ven evidencia disponible al construir la oferta; la "
                "autoridad competente puede ver el expediente completo. La "
                "información futura no se usa como si hubiera estado disponible."
            ),
        }
        self._paso(2, "Reconstruir las evidencias institucionales", {
            "conteo_por_tipo": res["conteo_por_tipo"],
        })
        return res

    # -- PASOS 3 y 4 --------------------------------------------------------

    def pasos3y4_simulacion(
        self, adaptador: AdaptadorOfertaR06, unidades: Sequence[str]
    ) -> tuple[dict[str, Any], Any]:
        """Simula las decisiones humanas y construye la referencia."""
        contextos = [adaptador.contexto_de_unidad(u) for u in unidades]

        sim = SimuladorDecisionesHumanas(semilla=SEMILLA_PRINCIPAL)
        resultado = sim.simular(contextos)

        todas = [d for t in resultado.trayectorias for d in t.decisiones]
        trazabilidad = validar_trazabilidad(todas)
        no_circular = verificar_no_circularidad(resultado.trayectorias)

        sensibilidad = sensibilidad_por_semilla(
            contextos, semillas=SEMILLAS_SENSIBILIDAD
        )

        # Cifras medidas
        total_decisiones = len(todas)
        p_roles = {
            rol: {
                "n": len(resultado.probabilidades_por_rol.get(rol, [])),
                "media": (
                    round(
                        float(np.mean(resultado.probabilidades_por_rol[rol])), 6
                    )
                    if resultado.probabilidades_por_rol.get(rol) else None
                ),
                "min": (
                    round(float(np.min(resultado.probabilidades_por_rol[rol])), 6)
                    if resultado.probabilidades_por_rol.get(rol) else None
                ),
                "max": (
                    round(float(np.max(resultado.probabilidades_por_rol[rol])), 6)
                    if resultado.probabilidades_por_rol.get(rol) else None
                ),
            }
            for rol in ROLES_DECISORES
        }

        res = {
            "periodo": self.periodo,
            "version_simulador": resultado.version_simulador,
            "semilla_principal": SEMILLA_PRINCIPAL,
            "naturaleza_referencia": NATURALEZA_REFERENCIA,
            "n_unidades_simuladas": resultado.unidades_simuladas,
            "n_decisiones_totales": total_decisiones,
            "formula_decisiones": "n_decisiones = n_unidades * 4 roles",
            "sustitucion_decisiones": (
                f"{resultado.unidades_simuladas} * 4 = {total_decisiones}"
            ),
            "decisiones_por_rol": resultado.como_diccionario()["decisiones_por_rol"],
            "probabilidades_por_rol": p_roles,
            "distribucion_final": resultado.como_diccionario()[
                "distribucion_final"
            ],
            "distribucion_final_pct": resultado.como_diccionario()[
                "distribucion_final_pct"
            ],
            "etapas_institucionalizacion": resultado.como_diccionario()[
                "etapas_institucionalizacion"
            ],
            "desacuerdos_por_par": resultado.desacuerdos_por_par,
            "n_desacuerdos_totales": resultado.n_desacuerdos_totales,
            "tasa_desacuerdo": resultado.como_diccionario()["tasa_desacuerdo"],
            "n_pares_evaluados": resultado.como_diccionario()["n_pares_evaluados"],
            "formula_tasa_desacuerdo": resultado.como_diccionario()[
                "formula_tasa_desacuerdo"
            ],
            "n_indeterminados": resultado.n_indeterminados,
            "reglas_aplicadas": resultado.reglas_aplicadas,
            "trazabilidad": trazabilidad,
            "no_circularidad": no_circular,
            "sensibilidad_semillas": sensibilidad,
            "advertencias": list(resultado.notas),
            "es_simulacion": True,
        }
        self._paso(3, "Simular las decisiones humanas", {
            "n_unidades_simuladas": resultado.unidades_simuladas,
            "n_decisiones": total_decisiones,
            "n_desacuerdos": resultado.n_desacuerdos_totales,
            "trazabilidad": trazabilidad["veredicto"],
        })
        self._paso(4, "Construir la referencia experimental", {
            "distribucion_final": resultado.como_diccionario()[
                "distribucion_final"
            ],
            "no_circularidad": no_circular["veredicto"],
        })
        return res, resultado

    # -- PASO 5 -------------------------------------------------------------

    def paso5_jueces(
        self, adaptador: AdaptadorOfertaR06, unidades: Sequence[str],
        resultado_sim: Any,
    ) -> tuple[dict[str, Any], dict[str, list[dict[str, Any]]],
               list[dict[str, Any]], dict[str, str]]:
        """Ejecuta los cinco jueces ANTES de revelarles la referencia.

        Los jueces se ejecutan sobre las evidencias de cada unidad. La referencia
        se incorpora **después**, en la etapa de evaluación, y nunca se pasa a la
        función de juicio: la firma no la acepta.
        """
        referencia_por_unidad = {
            t.id_unidad: t.decision_final for t in resultado_sim.trayectorias
        }

        juicios: dict[str, list[dict[str, Any]]] = {j: [] for j in JUECES}
        combinadas: list[dict[str, Any]] = []
        probabilidades_por_juez: dict[str, list[float]] = {j: [] for j in JUECES}

        for uid in unidades:
            ctx = adaptador.contexto_de_unidad(uid)
            js = ejecutar_jueces(ctx)  # <- sin acceso a la referencia
            for j in js:
                d = j.como_diccionario()
                d["id_unidad"] = uid
                d["nivel"] = ctx.nivel
                juicios[j.juez].append(d)
                probabilidades_por_juez[j.juez].append(j.probabilidad_inicial)
            comb = combinacion_ponderada(js)
            comb["id_unidad"] = uid
            comb["nivel"] = ctx.nivel
            combinadas.append(comb)

        resumen: dict[str, Any] = {}
        for j in JUECES:
            ps = np.asarray(probabilidades_por_juez[j], dtype=float)
            resumen[j] = {
                "n": len(ps),
                "media": round(float(ps.mean()), 6) if len(ps) else None,
                "desviacion": round(float(ps.std()), 6) if len(ps) else None,
                "min": round(float(ps.min()), 6) if len(ps) else None,
                "max": round(float(ps.max()), 6) if len(ps) else None,
                "n_valores_distintos": int(len(np.unique(ps))) if len(ps) else 0,
                "cuartiles": {
                    "q25": round(float(np.percentile(ps, 25)), 6) if len(ps) else None,
                    "q50": round(float(np.percentile(ps, 50)), 6) if len(ps) else None,
                    "q75": round(float(np.percentile(ps, 75)), 6) if len(ps) else None,
                },
                "distribucion_decisiones": {
                    k: sum(1 for x in juicios[j] if x["decision"] == k)
                    for k in ("FAVORABLE", "INDETERMINADO", "NO_FAVORABLE")
                },
            }

        p_comb = np.asarray(
            [c["probabilidad_combinada"] for c in combinadas], dtype=float
        )
        res = {
            "periodo": self.periodo,
            "n_jueces": len(JUECES),
            "jueces": list(JUECES),
            "pesos_jueces": dict(PESOS_JUECES),
            "verificacion_pesos": verificar_pesos_jueces(),
            "n_unidades_evaluadas": len(unidades),
            "resumen_por_juez": resumen,
            "probabilidad_combinada": {
                "media": round(float(p_comb.mean()), 6) if len(p_comb) else None,
                "desviacion": round(float(p_comb.std()), 6) if len(p_comb) else None,
                "min": round(float(p_comb.min()), 6) if len(p_comb) else None,
                "max": round(float(p_comb.max()), 6) if len(p_comb) else None,
            },
            "garantia_cegamiento": (
                "Los jueces se ejecutaron sin acceso a Y_ref_simulada: la función "
                "de juicio recibe únicamente evidencias. La referencia se incorpora "
                "después, en la etapa de evaluación."
            ),
            "referencia_no_usada_en_juicio": True,
            "conserva_probabilidades_originales": True,
        }
        self._paso(5, "Ejecutar los cinco jueces artificiales", {
            "n_jueces": len(JUECES),
            "n_unidades": len(unidades),
            "medias": {j: resumen[j]["media"] for j in JUECES},
        })
        return res, juicios, combinadas, referencia_por_unidad

    # -- PASO 6 -------------------------------------------------------------

    def paso6_particiones(
        self, adaptador: AdaptadorOfertaR06, universo: Sequence[str]
    ) -> dict[str, Any]:
        """Selecciona la muestra y construye las particiones."""
        contextos_todos = [adaptador.contexto_de_unidad(u) for u in universo]
        ests = estratos_por_defecto()
        muestreo = muestrear_estratificado(
            contextos_todos, tamano_objetivo=self.tamano_muestra,
            semilla=SEMILLA_PARTICION, estratos=ests,
        )
        claves = {
            c.id_unidad: clave_estrato(c, ests) for c in contextos_todos
        }
        seleccion = muestreo.unidades_seleccionadas
        particiones = construir_particiones(
            seleccion, semilla=SEMILLA_PARTICION,
            claves_estrato={u: claves[u] for u in seleccion},
        )
        no_fuga = verificar_no_fuga(particiones)

        # Composición de cada partición por decisión final (se completa tras la
        # simulación, en el ensamblado final).
        res = {
            "periodo": self.periodo,
            "muestreo": muestreo.como_diccionario(),
            "particiones": particiones.como_diccionario(),
            "unidades_train": particiones.train,
            "unidades_validation": particiones.validation,
            "unidades_test": particiones.test,
            "verificacion_no_fuga": no_fuga,
            "sello_particiones": particiones.sello,
            "nota_test": (
                "TEST permanece reservado hasta terminar el ajuste. No se usa para "
                "ajustar parámetros, umbrales ni calibradores."
            ),
        }
        self._paso(6, "Construir las particiones experimentales", {
            "tamano_muestra": muestreo.tamano_muestra,
            "n_train": len(particiones.train),
            "n_validation": len(particiones.validation),
            "n_test": len(particiones.test),
            "no_fuga": no_fuga["veredicto"],
        })
        return res, particiones

    # -- PASOS 7, 8 y 9 -----------------------------------------------------

    def pasos7a9_calibracion_evaluacion(
        self,
        *,
        juicios: dict[str, list[dict[str, Any]]],
        combinadas: list[dict[str, Any]],
        referencia_por_unidad: dict[str, str],
        particiones: Any,
        nivel_por_unidad: dict[str, str | None],
    ) -> dict[str, Any]:
        """Ajusta PAV con TRAIN, evalúa en TEST y ejecuta el bootstrap."""
        from engines.simulation.contratos import referencia_binaria

        def armar(unidades: Sequence[str], juez: str) -> RegistroJuez:
            reg = RegistroJuez(juez=juez)
            idx = {d["id_unidad"]: d for d in juicios[juez]}
            for u in unidades:
                d = idx.get(u)
                if d is None:
                    continue
                reg.unidades.append(u)
                reg.grupos.append(u)  # grupo = unidad analítica
                reg.p_inicial.append(float(d["probabilidad_inicial"]))
                reg.y_ref.append(referencia_binaria(referencia_por_unidad[u]))
                reg.decisiones.append(d["decision"])
            return reg

        def armar_combinado(unidades: Sequence[str]) -> RegistroJuez:
            reg = RegistroJuez(juez="ALGORITMO_COMBINADO")
            idx = {c["id_unidad"]: c for c in combinadas}
            for u in unidades:
                c = idx.get(u)
                if c is None:
                    continue
                reg.unidades.append(u)
                reg.grupos.append(u)
                reg.p_inicial.append(float(c["probabilidad_combinada"]))
                reg.y_ref.append(referencia_binaria(referencia_por_unidad[u]))
                reg.decisiones.append("")
            return reg

        todos = list(JUECES) + ["ALGORITMO_COMBINADO"]
        por_juez: dict[str, Any] = {}
        unidades_ajuste: list[str] = list(particiones.train)

        for juez in todos:
            r_train = (
                armar(particiones.train, juez) if juez in JUECES
                else armar_combinado(particiones.train)
            )
            r_val = (
                armar(particiones.validation, juez) if juez in JUECES
                else armar_combinado(particiones.validation)
            )
            r_test = (
                armar(particiones.test, juez) if juez in JUECES
                else armar_combinado(particiones.test)
            )

            y_tr, p_tr, _ = r_train.matriz()

            entrada: dict[str, Any] = {
                "juez": juez,
                "n_train": len(y_tr),
                "n_validation": len(r_val.y_ref),
                "n_test": len(r_test.y_ref),
                "prevalencia_train": (
                    round(float(np.mean(y_tr)), 6) if len(y_tr) else None
                ),
                "prevalencia_validation": (
                    round(float(np.mean(r_val.y_ref)), 6)
                    if r_val.y_ref else None
                ),
                "prevalencia_test": (
                    round(float(np.mean(r_test.y_ref)), 6)
                    if r_test.y_ref else None
                ),
            }

            if len(y_tr) == 0 or len(set(y_tr.tolist())) < 2:
                entrada["motivo_no_calibrable"] = (
                    "TRAIN no contiene ambas clases: PAV no puede ajustarse."
                )
                entrada["estado"] = "NO_CALIBRABLE"
                por_juez[juez] = entrada
                continue

            # --- Selección de n_min_bloque con TRAIN + VALIDATION ---
            #
            # TEST no participa en esta decisión. El criterio se congela antes de
            # evaluar TEST y se publican todos los candidatos, no solo el ganador.
            from app.services.r06_calibracion import seleccionar_n_min_bloque

            seleccion = seleccionar_n_min_bloque(
                p_train=p_tr, y_train=y_tr,
                p_val=np.asarray(r_val.p_inicial, dtype=float),
                y_val=np.asarray(r_val.y_ref, dtype=int),
            )
            n_min = int(seleccion.get("n_min_bloque_elegido") or 0)

            # --- Ajuste del calibrador con TRAIN ---
            cal = ajustar_y_evaluar_pav(
                juez=juez,
                p_train=p_tr,
                y_train=y_tr,
                p_eval=np.asarray(r_test.p_inicial, dtype=float),
                y_eval=np.asarray(r_test.y_ref, dtype=int),
                particion_eval="TEST",
                n_replicas_estabilidad=100,
                semilla_estabilidad=SEMILLA_PRINCIPAL,
                n_min_bloque=n_min,
            ).como_diccionario()
            cal["seleccion_n_min_bloque"] = seleccion
            # La selección se guarda también en la entrada del juez, que es la
            # estructura que el volcado de resultados publica. Guardarla solo en
            # `cal` la dejaba fuera del JSON: fue un defecto real detectado al
            # verificar que `n_min_bloque_elegido` llegaba como `None`.
            entrada["seleccion_n_min_bloque"] = seleccion
            entrada["n_min_bloque_aplicado"] = n_min

            # Se añade la evaluación en VALIDATION, aplicando el MISMO calibrador
            # congelado (sin reajuste).
            from engines.statistics.calibration import aplicar_calibracion

            from app.services.r06_calibracion import ajustar_pav_regularizado

            reg_modelo = ajustar_pav_regularizado(
                juez=juez, p_train=p_tr, y_train=y_tr,
                n_min_bloque=n_min, particion_ajuste="TRAIN",
            )
            modelo = reg_modelo["modelo"]
            p_val_cal = list(aplicar_calibracion(modelo, np.asarray(r_val.p_inicial, dtype=float)))
            p_test_cal = list(aplicar_calibracion(modelo, np.asarray(r_test.p_inicial, dtype=float)))

            # Se conservan las probabilidades calibradas por unidad para el Excel.
            entrada["calibrador"] = {
                "x": list(modelo.x), "y": list(modelo.y),
                "particion_ajuste": "TRAIN", "n_ajuste": modelo.n_ajuste,
            }
            entrada["p_calibrada_por_unidad"] = {
                u: round(float(v), 8)
                for u, v in zip(r_test.unidades, p_test_cal)
            }
            entrada["p_calibrada_validation_por_unidad"] = {
                u: round(float(v), 8)
                for u, v in zip(r_val.unidades, p_val_cal)
            }
            entrada["evaluacion_test"] = cal
            entrada["estado"] = "EVALUADO"

            # --- Series por unidad, para trazabilidad y para las gráficas ---
            #
            # Se publican las tres series alineadas por unidad: probabilidad
            # inicial (señal cruda), probabilidad calibrada y referencia. Sin
            # ellas no puede reproducirse la curva de confiabilidad ni auditarse
            # qué unidad produjo cada punto.
            entrada["series_por_unidad"] = {
                "train": {
                    "unidades": r_train.unidades,
                    "p_inicial": [round(float(v), 8) for v in r_train.p_inicial],
                    "y_ref": [int(v) for v in r_train.y_ref],
                },
                "validation": {
                    "unidades": r_val.unidades,
                    "p_inicial": [round(float(v), 8) for v in r_val.p_inicial],
                    "p_calibrada": [round(float(v), 8) for v in p_val_cal],
                    "y_ref": [int(v) for v in r_val.y_ref],
                },
                "test": {
                    "unidades": r_test.unidades,
                    "p_inicial": [round(float(v), 8) for v in r_test.p_inicial],
                    "p_calibrada": [round(float(v), 8) for v in p_test_cal],
                    "y_ref": [int(v) for v in r_test.y_ref],
                },
            }
            # Matriz de confusión en TEST, con el umbral declarado.
            from engines.statistics.metrics import (
                matriz_confusion, metricas_clasificacion,
            )

            y_te_full = np.asarray(r_test.y_ref, dtype=int)
            p_te_full = np.asarray(r_test.p_inicial, dtype=float)
            p_te_cal_full = np.asarray(p_test_cal, dtype=float)
            entrada["matriz_confusion"] = {
                "umbral": 0.5,
                "antes": {
                    **matriz_confusion(
                        y_te_full, (p_te_full >= 0.5).astype(int)
                    ),
                    "metricas": metricas_clasificacion(
                        y_te_full, (p_te_full >= 0.5).astype(int)
                    ),
                },
                "despues": {
                    **matriz_confusion(
                        y_te_full, (p_te_cal_full >= 0.5).astype(int)
                    ),
                    "metricas": metricas_clasificacion(
                        y_te_full, (p_te_cal_full >= 0.5).astype(int)
                    ),
                },
            }

            # --- Sustitución paso a paso en TEST (juez combinado y J4) ---
            if juez in ("ALGORITMO_COMBINADO", "J4_CONDICIONES_INSTITUCIONALES"):
                y_te = np.asarray(r_test.y_ref, dtype=int)
                p_te = np.asarray(r_test.p_inicial, dtype=float)
                entrada["paso_a_paso"] = {
                    "brier": brier_paso_a_paso(y_te, p_te),
                    "ece": ece_paso_a_paso(y_te, p_te, n_bins=10),
                    "log_loss": log_loss_paso_a_paso(y_te, p_te),
                    "auc": auc_con_aplicabilidad(y_te, p_te),
                    "pr_auc": pr_auc_con_aplicabilidad(y_te, p_te),
                    "linea_base": linea_base_constante(y_tr, y_te),
                    "descomposicion": descomponer_brier(y_te, p_te, n_bins=10),
                }

            # --- PASO 9: bootstrap agrupado en TEST ---
            y_te = np.asarray(r_test.y_ref, dtype=int)
            p_te = np.asarray(r_test.p_inicial, dtype=float)
            p_te_cal = np.asarray(p_test_cal, dtype=float)
            boot: dict[str, Any] = {}
            for m in ("brier", "ece", "log_loss", "auc"):
                boot[f"{m}_antes"] = bootstrap_agrupado(
                    y=y_te, p=p_te, grupos=r_test.grupos, metrica=m,
                    particion="TEST", n_replicas=self.n_replicas_bootstrap,
                    semilla=SEMILLA_BOOTSTRAP,
                ).como_diccionario()
                boot[f"{m}_despues"] = bootstrap_agrupado(
                    y=y_te, p=p_te_cal, grupos=r_test.grupos, metrica=m,
                    particion="TEST", n_replicas=self.n_replicas_bootstrap,
                    semilla=SEMILLA_BOOTSTRAP,
                ).como_diccionario()
            boot["comparacion_pareada"] = bootstrap_comparacion_antes_despues(
                y=y_te, p_antes=p_te, p_despues=p_te_cal, grupos=r_test.grupos,
                particion="TEST", metricas=("brier", "ece", "log_loss"),
                n_replicas=self.n_replicas_bootstrap, semilla=SEMILLA_BOOTSTRAP,
            )
            entrada["bootstrap"] = boot
            por_juez[juez] = entrada

        test_reservado = verificar_test_reservado(
            particiones, unidades_usadas_en_ajuste=unidades_ajuste
        )

        res = {
            "periodo": self.periodo,
            "version": VERSION_R06,
            "semilla_ajuste": SEMILLA_PRINCIPAL,
            "semilla_bootstrap": SEMILLA_BOOTSTRAP,
            "n_replicas_bootstrap": self.n_replicas_bootstrap,
            "particion_ajuste_pav": "TRAIN",
            "particion_evaluacion": "TEST",
            "verificacion_test_reservado": test_reservado,
            "por_juez": por_juez,
            "advertencia_interpretacion": ADVERTENCIA_CALIBRACION_VS_DISCRIMINACION,
        }
        self._paso(7, "Calibrar con PAV", {
            "particion_ajuste": "TRAIN",
            "jueces_calibrados": sum(
                1 for v in por_juez.values() if v.get("estado") == "EVALUADO"
            ),
        })
        self._paso(8, "Evaluar con CORP y métricas", {
            "particion": "TEST",
            "n_jueces_evaluados": len(por_juez),
        })
        self._paso(9, "Bootstrap agrupado", {
            "n_replicas": self.n_replicas_bootstrap,
            "unidad_remuestreo": "UNIDAD_ANALITICA",
        })
        return res

    # -- PASO 10 ------------------------------------------------------------

    def paso10_mejora(
        self,
        *,
        evaluacion: dict[str, Any],
        juicios: dict[str, list[dict[str, Any]]],
        combinadas: list[dict[str, Any]],
        referencia_por_unidad: dict[str, str],
        particiones: Any,
    ) -> dict[str, Any]:
        """Construye R06A: reajusta la ponderación de jueces con TRAIN+VALIDATION.

        Criterio de aceptación **congelado antes** de examinar TEST:

            R06A se acepta si y solo si, en TEST, el Brier del algoritmo
            combinado **mejora** y su ECE **no empeora** respecto de R06, y la
            mejora del Brier es consistente bajo bootstrap agrupado (el intervalo
            de la diferencia no contiene el cero).

        El ajuste de pesos usa SOLO TRAIN y VALIDATION. TEST se evalúa una vez, al
        final. Los pesos se buscan por búsqueda en rejilla simplex declarada, no
        por optimización libre.
        """
        from engines.simulation.contratos import referencia_binaria

        def serie(unidades: Sequence[str], juez: str) -> tuple[np.ndarray, np.ndarray]:
            idx = {d["id_unidad"]: d for d in juicios[juez]}
            y, p = [], []
            for u in unidades:
                d = idx.get(u)
                if d is None:
                    continue
                y.append(referencia_binaria(referencia_por_unidad[u]))
                p.append(float(d["probabilidad_inicial"]))
            return np.asarray(y, dtype=int), np.asarray(p, dtype=float)

        # Matriz de probabilidades por juez: TRAIN+VALIDATION para ajustar.
        unidades_ajuste = list(particiones.train) + list(particiones.validation)
        P_ajuste = np.column_stack([serie(unidades_ajuste, j)[1] for j in JUECES])
        y_ajuste = serie(unidades_ajuste, JUECES[0])[0]

        # Rejilla simplex declarada, paso 0,05.
        rejilla: list[tuple[float, ...]] = []
        paso = 0.05
        pasos = int(round(1.0 / paso))
        for a in range(pasos + 1):
            for b in range(pasos + 1 - a):
                for c in range(pasos + 1 - a - b):
                    for d in range(pasos + 1 - a - b - c):
                        e = pasos - a - b - c - d
                        if e < 0:
                            continue
                        rejilla.append(
                            (a * paso, b * paso, c * paso, d * paso, e * paso)
                        )

        def brier_con(w: Sequence[float], P: np.ndarray, y: np.ndarray) -> float:
            p = P @ np.asarray(w, dtype=float)
            return float(np.mean((p - y) ** 2))

        brier_base = brier_con(PESOS_JUECES and tuple(
            PESOS_JUECES[j] for j in JUECES
        ), P_ajuste, y_ajuste)

        mejores = sorted(
            rejilla, key=lambda w: (brier_con(w, P_ajuste, y_ajuste), w)
        )[:5]
        mejor = mejores[0]
        brier_mejor = brier_con(mejor, P_ajuste, y_ajuste)

        # --- Evaluación única en TEST ---
        unidades_test = list(particiones.test)
        P_test = np.column_stack([serie(unidades_test, j)[1] for j in JUECES])
        y_test = serie(unidades_test, JUECES[0])[0]

        w_r06 = np.asarray([PESOS_JUECES[j] for j in JUECES], dtype=float)
        w_r06a = np.asarray(mejor, dtype=float)
        p_test_r06 = P_test @ w_r06
        p_test_r06a = P_test @ w_r06a

        b06 = float(np.mean((p_test_r06 - y_test) ** 2))
        b06a = float(np.mean((p_test_r06a - y_test) ** 2))
        ece06 = float(
            np.sum([
                (np.sum((p_test_r06 >= lo) & (p_test_r06 < hi)) / len(y_test))
                * abs(
                    (y_test[(p_test_r06 >= lo) & (p_test_r06 < hi)].mean()
                     if np.any((p_test_r06 >= lo) & (p_test_r06 < hi)) else 0.0)
                    - (p_test_r06[(p_test_r06 >= lo) & (p_test_r06 < hi)].mean()
                       if np.any((p_test_r06 >= lo) & (p_test_r06 < hi)) else 0.0)
                )
                for lo, hi in zip(np.linspace(0, 1, 11)[:-1], np.linspace(0, 1, 11)[1:])
            ])
        )
        ece06a = float(
            np.sum([
                (np.sum((p_test_r06a >= lo) & (p_test_r06a < hi)) / len(y_test))
                * abs(
                    (y_test[(p_test_r06a >= lo) & (p_test_r06a < hi)].mean()
                     if np.any((p_test_r06a >= lo) & (p_test_r06a < hi)) else 0.0)
                    - (p_test_r06a[(p_test_r06a >= lo) & (p_test_r06a < hi)].mean()
                       if np.any((p_test_r06a >= lo) & (p_test_r06a < hi)) else 0.0)
                )
                for lo, hi in zip(np.linspace(0, 1, 11)[:-1], np.linspace(0, 1, 11)[1:])
            ])
        )

        boot = bootstrap_comparacion_antes_despues(
            y=y_test, p_antes=p_test_r06, p_despues=p_test_r06a,
            grupos=unidades_test, particion="TEST",
            metricas=("brier", "ece"), n_replicas=self.n_replicas_bootstrap,
            semilla=SEMILLA_BOOTSTRAP,
        )
        ic_brier = boot["metricas"]["brier"]["intervalo_95_diferencia"]
        contiene_cero = boot["metricas"]["brier"]["contiene_cero"]

        mejora_brier = b06a < b06
        no_empeora_ece = ece06a <= ece06 + 1e-9
        consistente = contiene_cero is False
        aceptada = bool(mejora_brier and no_empeora_ece and consistente)

        res = {
            "version_mejorada": VERSION_R06A,
            "criterio_congelado": (
                "R06A se acepta si, en TEST, el Brier del algoritmo combinado "
                "mejora, el ECE no empeora y el intervalo bootstrap de la "
                "diferencia de Brier no contiene el cero. El criterio se congeló "
                "antes de examinar TEST."
            ),
            "criterio_se_congelo_antes_de_ver_test": True,
            "que_cambia_en_r06a": (
                "La ponderación de los cinco jueces. Los pesos de R06 eran "
                "parámetros declarados; R06A los reajusta por búsqueda en rejilla "
                "sobre TRAIN+VALIDATION. Nada más cambia: mismos jueces, mismas "
                "evidencias, mismo calibrador."
            ),
            "que_NO_cambia_en_r06a": [
                "La referencia Y_ref_simulada y las etiquetas.",
                "Las particiones TRAIN/VALIDATION/TEST y su sello.",
                "Las decisiones simuladas de los cuatro roles.",
                "Los conjuntos de unidades evaluadas.",
                "El calibrador PAV y su partición de ajuste.",
            ],
            "particion_ajuste_pesos": "TRAIN+VALIDATION",
            "particion_evaluacion": "TEST",
            "rejilla": {
                "paso": paso,
                "n_puntos_simplex": len(rejilla),
                "declarada": "Simplex de 5 pesos con paso 0,05.",
            },
            "pesos_r06": {j: round(float(w), 6) for j, w in zip(JUECES, w_r06)},
            "pesos_r06a": {j: round(float(w), 6) for j, w in zip(JUECES, w_r06a)},
            "brier_ajuste_r06": round(brier_base, 8),
            "brier_ajuste_r06a": round(brier_mejor, 8),
            "top5_pesos_en_ajuste": [
                {
                    "pesos": {j: round(float(w), 4) for j, w in zip(JUECES, w)},
                    "brier_ajuste": round(brier_con(w, P_ajuste, y_ajuste), 8),
                }
                for w in mejores
            ],
            "test": {
                "n": int(len(y_test)),
                "brier_r06": round(b06, 8),
                "brier_r06a": round(b06a, 8),
                "delta_brier": round(b06a - b06, 8),
                "ece_r06": round(ece06, 8),
                "ece_r06a": round(ece06a, 8),
                "delta_ece": round(ece06a - ece06, 8),
                "mejora_brier": mejora_brier,
                "no_empeora_ece": no_empeora_ece,
                "diferencia_consistente_bootstrap": consistente,
                "intervalo_95_diferencia_brier": ic_brier,
            },
            "bootstrap": boot,
            "decision": "MEJORA_ACEPTADA" if aceptada else "MEJORA_RECHAZADA",
            "justificacion_decision": (
                "Se cumplen las tres condiciones del criterio congelado."
                if aceptada else
                "No se cumplen las tres condiciones del criterio congelado: "
                + ", ".join(
                    filtro for filtro, ok in (
                        ("Brier mejora", mejora_brier),
                        ("ECE no empeora", no_empeora_ece),
                        ("diferencia consistente bajo bootstrap", consistente),
                    ) if not ok
                )
                + ". La versión R06 se conserva y R06A no se promueve."
            ),
            "conserva_version_anterior": True,
        }
        self._paso(10, "Evaluar, corregir y generar versión R06A", {
            "decision": res["decision"],
            "brier_r06": res["test"]["brier_r06"],
            "brier_r06a": res["test"]["brier_r06a"],
            "pesos_r06a": res["pesos_r06a"],
        })
        return res
