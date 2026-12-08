"""Ejecutor de flujos: produce predicciones trazables por unidad.

Requisitos: **RF-068** a **RF-075**. El ejecutor corre localmente, sin red, con
un transporte **simulado determinista** (RNF-013, RNF-014). Esto es deliberado:
la plataforma debe poder demostrar el recorrido completo sin depender de un
proveedor de modelos ni de una credencial.

Punto crítico de corrección: el ejecutor **nunca** recibe la categoría de
referencia. Si la recibiera, la predicción sería circular y el experimento no
mediría nada. La compuerta de entrada lo verifica antes de ejecutar.
"""

from __future__ import annotations

import hashlib
import math
import random
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Sequence

from .contratos import (
    CAMPOS_PROHIBIDOS_ENTRADA,
    ResultadoFaseMotor,
    verificar_entrada_limpia,
)
#: Transporte simulado determinista. Reproduce una "decisión" a partir de la
#: evidencia observable, sin acceso a la referencia y sin llamada de red.
def transporte_simulado(
    *, evidencia: str, fenotipo: str, fase: str, semilla: int,
    capacidad: float, ruido: float = 0.9,
) -> float:
    """Señal determinista en [0, 1] derivada de la evidencia y de la fase.

    Es reproducible: la misma entrada y la misma semilla producen la misma
    señal. La ``capacidad`` controla cuánta información útil transporta la
    evidencia; ``ruido`` controla la dispersión. Con ``capacidad`` alta y
    ``ruido`` bajo, el flujo "discrimina" mejor, lo que permite comparar
    configuraciones sin cambiar el código.
    """
    base = hashlib.sha256(
        f"{semilla}|{fase}|{evidencia}".encode("utf-8")
    ).hexdigest()
    # Componente determinista ligado a la EVIDENCIA (no al fenotipo).
    componente_evidencia = (int(base[:8], 16) % 10000) / 10000.0
    rng = random.Random(f"{semilla}|{fase}|{evidencia}|ruido")
    componente_aleatorio = rng.random()
    senal = 0.5 + capacidad * (componente_evidencia - 0.5) + ruido * (
        componente_aleatorio - 0.5
    )
    return min(max(senal, 0.001), 0.999)


@dataclass
class ConfiguracionEjecucion:
    """Parámetros de una corrida."""

    run_id: str
    flujo: str
    modalidad: str
    semilla: int
    fases: list[str] = field(default_factory=lambda: ["F1", "F2", "F3"])
    #: Capacidad de discernimiento del flujo (0 = azar, 1 = máxima).
    capacidad: float = 0.55
    #: Ruido por fase.
    ruido: float = 0.85
    #: Si es True, el flujo usa un agregado bayesiano en lugar del promedio.
    usar_bayes: bool = False
    umbral: float = 0.5
    #: Versiones registradas para trazabilidad (RF-027).
    versiones: dict[str, Any] = field(default_factory=dict)


@dataclass
class ResultadoEjecucion:
    run_id: str
    flujo: str
    n_unidades: int
    predicciones: list[dict[str, Any]] = field(default_factory=list)
    resumen: dict[str, Any] = field(default_factory=dict)
    errores: list[str] = field(default_factory=list)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "flujo": self.flujo,
            "n_unidades": self.n_unidades,
            "n_predicciones": len(self.predicciones),
            "resumen": self.resumen,
            "errores": self.errores,
        }


def _agregar_bayes(senales: Sequence[float], prior: float = 0.5) -> float:
    eps = 1e-9
    log_odds = math.log(prior / (1 - prior))
    for p in senales:
        pc = min(max(p, eps), 1 - eps)
        log_odds += math.log(pc) - math.log(1 - pc)
    if log_odds >= 0:
        return 1.0 / (1.0 + math.exp(-log_odds))
    ex = math.exp(log_odds)
    return ex / (1.0 + ex)


def ejecutar_flujo(
    *,
    unidad_ids: Sequence[str],
    atributos_por_unidad: dict[str, dict[str, Any]],
    config: ConfiguracionEjecucion,
    categorizador: Callable[[float], str] | None = None,
) -> ResultadoEjecucion:
    """Ejecuta un flujo sobre las unidades indicadas.

    Devuelve, por unidad, la cadena probabilística separada y el detalle por
    fase (RF-070, RF-071). La categoría de referencia no se consulta en ningún
    punto.
    """
    resultado = ResultadoEjecucion(
        run_id=config.run_id, flujo=config.flujo, n_unidades=len(unidad_ids)
    )
    inicio = time.perf_counter()

    for uid in unidad_ids:
        atributos = atributos_por_unidad.get(uid, {})
        evidencia = str(atributos.get("evidencia", ""))
        fenotipo = str(atributos.get("fenotipo", ""))

        entradas = {"unidad_id": uid, "evidencia": evidencia}
        verificacion = verificar_entrada_limpia(entradas)
        if not verificacion["limpio"]:
            resultado.errores.append(
                f"{uid}: {verificacion['motivo']}"
            )
            continue

        fases: list[ResultadoFaseMotor] = []
        for fase in config.fases:
            t0 = time.perf_counter()
            senal = transporte_simulado(
                evidencia=evidencia, fenotipo=fenotipo, fase=fase,
                semilla=config.semilla, capacidad=config.capacidad,
                ruido=config.ruido,
            )
            fases.append(
                ResultadoFaseMotor(
                    fase_id=fase, agente_id=f"AG-{fase}", senal=senal,
                    justificacion=(
                        f"Señal simulada determinista de la fase {fase} "
                        f"derivada de la evidencia observable."
                    ),
                    herramientas_usadas=("transporte_simulado",),
                    tiempo_segundos=round(time.perf_counter() - t0, 6),
                    tokens=0,
                )
            )

        senales = [f.senal for f in fases if f.senal is not None]
        if not senales:
            resultado.errores.append(f"{uid}: ninguna fase produjo señal")
            continue
        p_raw = (
            _agregar_bayes(senales) if config.usar_bayes
            else sum(senales) / len(senales)
        )
        categoria = categorizador(p_raw) if categorizador else None

        resultado.predicciones.append(
            {
                "unidad_id": uid,
                "flujo": config.flujo,
                "p_raw": p_raw,
                "p_bayes": _agregar_bayes(senales) if config.usar_bayes else None,
                "p_declarada": p_raw,
                "p_corregida": None,
                "categoria_predicha": categoria,
                "detalle_por_fase": {
                    f.fase_id: {
                        "senal": f.senal,
                        "agente_id": f.agente_id,
                        "justificacion": f.justificacion,
                        "herramientas_usadas": f.herramientas_usadas,
                        "tiempo_segundos": f.tiempo_segundos,
                        "tokens": f.tokens,
                    }
                    for f in fases
                },
            }
        )

    duracion = time.perf_counter() - inicio
    resultado.resumen = {
        "run_id": config.run_id,
        "flujo": config.flujo,
        "modalidad": config.modalidad,
        "semilla": config.semilla,
        "fases": list(config.fases),
        "capacidad": config.capacidad,
        "ruido": config.ruido,
        "usar_bayes": config.usar_bayes,
        "n_predicciones": len(resultado.predicciones),
        "n_errores": len(resultado.errores),
        "tiempo_total_segundos": round(duracion, 6),
        "tiempo_medio_por_unidad_segundos": (
            round(duracion / len(unidad_ids), 6) if unidad_ids else None
        ),
        "versiones_usadas": dict(config.versiones),
        "nota": (
            "Ejecución con transporte simulado determinista. No hubo llamadas "
            "de red ni uso de proveedor externo. Los resultados son sintéticos."
        ),
    }
    return resultado


#: Perfiles de las modalidades experimentales. Permiten comparar flujos sin
#: cambiar el código, que es el objetivo de MOD-04.
PERFILES_MODALIDAD: dict[str, dict[str, Any]] = {
    "HUMANO": {
        "fases": ["F1", "F2"],
        "capacidad": 0.45,
        "ruido": 1.0,
        "usar_bayes": False,
        "descripcion": (
            "Flujo humano simulado: menor capacidad efectiva y mayor ruido, "
            "porque la decisión humana es menos consistente. En un experimento "
            "real, este flujo lo ejecutan personas."
        ),
    },
    "AGENTICO": {
        "fases": ["F1", "F2", "F3"],
        "capacidad": 0.62,
        "ruido": 0.80,
        "usar_bayes": False,
        "descripcion": (
            "Flujo agéntico: tres fases especializadas y agregación por "
            "promedio."
        ),
    },
    "HIBRIDO": {
        "fases": ["F1", "F2", "F3"],
        "capacidad": 0.68,
        "ruido": 0.72,
        "usar_bayes": False,
        "descripcion": (
            "Flujo híbrido: propuesta agéntica revisada por intervención "
            "humana, que corrige parte del error."
        ),
    },
    "MULTIAGENTE": {
        "fases": ["F1", "F2", "F3", "F4"],
        "capacidad": 0.60,
        "ruido": 0.78,
        "usar_bayes": True,
        "descripcion": (
            "Flujo multiagente: cuatro roles con agregación bayesiana. La "
            "agregación supone independencia condicional, suposición que debe "
            "verificarse."
        ),
    },
}


def configuracion_para_modalidad(
    modalidad: str, *, run_id: str, semilla: int,
    umbral: float = 0.5, versiones: dict[str, Any] | None = None,
    sobreescrituras: dict[str, Any] | None = None,
) -> ConfiguracionEjecucion:
    perfil = PERFILES_MODALIDAD.get(modalidad)
    if perfil is None:
        raise ValueError(
            f"Modalidad desconocida {modalidad!r}. Válidas: "
            f"{sorted(PERFILES_MODALIDAD)}"
        )
    datos = {k: v for k, v in perfil.items() if k != "descripcion"}
    if sobreescrituras:
        datos.update(sobreescrituras)
    return ConfiguracionEjecucion(
        run_id=run_id, flujo=modalidad, modalidad=modalidad, semilla=semilla,
        umbral=umbral, versiones=versiones or {}, **datos,
    )
