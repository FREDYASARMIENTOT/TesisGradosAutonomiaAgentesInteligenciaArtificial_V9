"""Particiones experimentales y muestreo estratificado (R06, pasos 1 y 6).

Dos responsabilidades, ambas con disciplina verificable:

1. **Muestreo estratificado** de las unidades analíticas. Se estratifica por
   condiciones observables (presencia de docente, créditos, nivel identificable,
   contradicciones, inscritos, disponibilidad de evidencia) y **no se fuerzan
   cuotas para estratos que no existen**.

2. **Particiones TRAIN / VALIDATION / TEST** separadas por **unidad analítica**.
   Está prohibido, y se verifica por prueba, que registros de una misma unidad
   aparezcan en particiones distintas. La separación se hace por unidad, nunca por
   fila de estudiante ni por registro dependiente.

TEST permanece reservado hasta terminar el ajuste. Ninguna función de este módulo
permite reajustar con TEST: la partición se congela y se sella con hash.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Sequence

import numpy as np

#: Proporciones objetivo de las particiones.
PROPORCIONES = {"TRAIN": 0.60, "VALIDATION": 0.20, "TEST": 0.20}

PARTICIONES: tuple[str, ...] = ("TRAIN", "VALIDATION", "TEST")


# ---------------------------------------------------------------------------
# Estratificación
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class Estrato:
    """Definición de un estrato observable."""

    nombre: str
    descripcion: str
    funcion: Any  # Callable[[ContextoUnidad], str]

    def valor(self, ctx: Any) -> str:
        return str(self.funcion(ctx))


def _valor_ev(ctx: Any, nombre: str) -> Any:
    ev = ctx.evidencias.get(nombre)
    if ev is None or ev.tipo == "AUSENTE":
        return None
    return ev.valor


def estratos_por_defecto() -> list[Estrato]:
    """Estratos derivados de campos efectivamente disponibles en la fuente.

    Se declaran **seis** estratos porque son los que los campos disponibles
    permiten sostener. No se declara ningún estrato cuya variable no exista en la
    fuente: un estrato sin datos sería una cuota forzada.
    """

    def docente(ctx: Any) -> str:
        return "con_docente" if _valor_ev(ctx, "n_docentes") else "sin_docente"

    def creditos(ctx: Any) -> str:
        c = _valor_ev(ctx, "creditos")
        if c is None:
            return "creditos_ausentes"
        return "creditos_cero" if c == 0 else "creditos_positivos"

    def nivel(ctx: Any) -> str:
        n = _valor_ev(ctx, "nivel_unidad")
        if n in ("PREGRADO", "POSGRADO"):
            return f"nivel_{str(n).lower()}"
        return "nivel_indeterminado"

    def contradiccion(ctx: Any) -> str:
        return (
            "con_contradiccion"
            if bool(_valor_ev(ctx, "sobrecupo"))
            else "sin_contradiccion"
        )

    def inscritos(ctx: Any) -> str:
        i = _valor_ev(ctx, "inscritos")
        if i is None:
            return "inscritos_ausentes"
        if i == 0:
            return "inscritos_cero"
        return "inscritos_positivos"

    def suficiencia(ctx: Any) -> str:
        return (
            "evidencia_suficiente"
            if bool(_valor_ev(ctx, "evidencia_suficiente"))
            else "evidencia_insuficiente"
        )

    return [
        Estrato("docente", "Presencia o ausencia de docente declarado", docente),
        Estrato("creditos", "Presencia y valor de créditos", creditos),
        Estrato("nivel", "Nivel académico identificable o indeterminado", nivel),
        Estrato("contradiccion", "Existencia de contradicción verificable",
                contradiccion),
        Estrato("inscritos", "Cantidad de inscritos declarados", inscritos),
        Estrato("suficiencia", "Disponibilidad de evidencia", suficiencia),
    ]


def clave_estrato(ctx: Any, estratos: Sequence[Estrato]) -> str:
    """Clave compuesta del estrato de una unidad."""
    return "|".join(f"{e.nombre}={e.valor(ctx)}" for e in estratos)


# ---------------------------------------------------------------------------
# Muestreo
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class ResultadoMuestreo:
    """Resultado medido del muestreo estratificado."""

    universo: int
    tamano_muestra: int
    tamano_solicitado: int
    metodo: str
    semilla: int
    unidades_seleccionadas: list[str] = field(default_factory=list)
    distribucion_por_estrato: dict[str, int] = field(default_factory=dict)
    universo_por_estrato: dict[str, int] = field(default_factory=dict)
    cuotas_objetivo: dict[str, int] = field(default_factory=dict)
    cuotas_alcanzadas: dict[str, int] = field(default_factory=dict)
    estratos_sin_cuota_forzada: list[str] = field(default_factory=list)
    notas: tuple[str, ...] = ()

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "universo": self.universo,
            "tamano_muestra": self.tamano_muestra,
            "tamano_solicitado": self.tamano_solicitado,
            "metodo": self.metodo,
            "semilla": self.semilla,
            "distribucion_por_estrato": dict(sorted(
                self.distribucion_por_estrato.items()
            )),
            "universo_por_estrato": dict(sorted(
                self.universo_por_estrato.items()
            )),
            "cuotas_objetivo": dict(sorted(self.cuotas_objetivo.items())),
            "cuotas_alcanzadas": dict(sorted(self.cuotas_alcanzadas.items())),
            "estratos_sin_cuota_forzada": sorted(self.estratos_sin_cuota_forzada),
            "n_estratos_presentes": len(self.universo_por_estrato),
            "notas": list(self.notas),
        }


def muestrear_estratificado(
    contextos: Sequence[Any],
    *,
    tamano_objetivo: int = 240,
    semilla: int = 20260101,
    estratos: Sequence[Estrato] | None = None,
) -> ResultadoMuestreo:
    """Selecciona unidades por muestreo estratificado proporcional.

    Reglas:

    * Si el universo es menor que el tamaño objetivo, se usan **todas** las
      unidades disponibles y se documenta el tamaño real.
    * La asignación es proporcional al tamaño del estrato, con **al menos una**
      unidad por estrato presente, de modo que ningún estrato observable quede
      representado por cero.
    * **No se fuerza** una cuota para un estrato que no existe en el universo.
    """
    ests = list(estratos) if estratos is not None else estratos_por_defecto()
    universo = len(contextos)
    if universo == 0:
        return ResultadoMuestreo(
            universo=0, tamano_muestra=0, tamano_solicitado=tamano_objetivo,
            metodo="NO_APLICABLE", semilla=semilla,
            notas=("El universo está vacío: no hay unidades que muestrear.",),
        )

    por_estrato: dict[str, list[str]] = {}
    claves: dict[str, str] = {}
    for ctx in contextos:
        k = clave_estrato(ctx, ests)
        claves[ctx.id_unidad] = k
        por_estrato.setdefault(k, []).append(ctx.id_unidad)

    universo_por_estrato = {k: len(v) for k, v in por_estrato.items()}
    tamano = min(tamano_objetivo, universo)

    # Asignación proporcional con suelo de una unidad por estrato presente.
    total = sum(universo_por_estrato.values())
    cuotas: dict[str, int] = {}
    for k, n_k in universo_por_estrato.items():
        proporcional = int(round(tamano * n_k / total))
        cuotas[k] = max(1, min(proporcional, n_k))

    # Ajuste al tamaño pedido, sin exceder la disponibilidad del estrato.
    while sum(cuotas.values()) > tamano:
        # Se reduce el estrato con mayor cuota holgada.
        candidatos = [
            k for k, c in cuotas.items() if c > 1 and c < universo_por_estrato[k] + 1
        ]
        if not candidatos:
            # Se permite bajar a una unidad en el estrato más grande.
            candidatos = sorted(
                cuotas, key=lambda k: (-cuotas[k], k)
            )
            if cuotas[candidatos[0]] <= 1:
                break
        k = max(candidatos, key=lambda x: (cuotas[x], x))
        if cuotas[k] > 1:
            cuotas[k] -= 1
        else:
            break

    while sum(cuotas.values()) < tamano:
        candidatos = [
            k for k in cuotas if cuotas[k] < universo_por_estrato[k]
        ]
        if not candidatos:
            break
        k = max(candidatos, key=lambda x: (universo_por_estrato[x] - cuotas[x], x))
        cuotas[k] += 1

    rng = np.random.default_rng(semilla)
    seleccionadas: list[str] = []
    for k in sorted(por_estrato):
        disponibles = sorted(por_estrato[k])
        n = cuotas.get(k, 0)
        if n >= len(disponibles):
            seleccionadas.extend(disponibles)
        else:
            idx = rng.choice(len(disponibles), size=n, replace=False)
            seleccionadas.extend(sorted(disponibles[int(i)] for i in idx))

    seleccionadas = sorted(set(seleccionadas))
    dist = {}
    for uid in seleccionadas:
        k = claves[uid]
        dist[k] = dist.get(k, 0) + 1

    notas = [
        "Muestreo estratificado proporcional con suelo de una unidad por estrato "
        "presente.",
        "No se forzó ninguna cuota para estratos inexistentes en el universo.",
    ]
    if universo < tamano_objetivo:
        notas.append(
            f"El universo ({universo}) es menor que el tamaño objetivo "
            f"({tamano_objetivo}): se usaron todas las unidades disponibles y se "
            "documenta el tamaño real."
        )
    ausentes_de_cuota = [
        k for k in universo_por_estrato if k not in dist
    ]
    if ausentes_de_cuota:
        notas.append(
            f"{len(ausentes_de_cuota)} estratos presentes no recibieron unidades."
        )

    return ResultadoMuestreo(
        universo=universo,
        tamano_muestra=len(seleccionadas),
        tamano_solicitado=tamano_objetivo,
        metodo="ESTRATIFICADO_PROPORCIONAL_SEMILLA_FIJA",
        semilla=semilla,
        unidades_seleccionadas=seleccionadas,
        distribucion_por_estrato=dist,
        universo_por_estrato=universo_por_estrato,
        cuotas_objetivo=cuotas,
        cuotas_alcanzadas=dist,
        estratos_sin_cuota_forzada=ausentes_de_cuota,
        notas=tuple(notas),
    )


# ---------------------------------------------------------------------------
# Particiones
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class Particiones:
    """Particiones experimentales con su sello de integridad."""

    train: list[str] = field(default_factory=list)
    validation: list[str] = field(default_factory=list)
    test: list[str] = field(default_factory=list)
    semilla: int = 0
    sello: str = ""
    estratificado: bool = False

    def de(self, particion: str) -> list[str]:
        return {
            "TRAIN": self.train,
            "VALIDATION": self.validation,
            "TEST": self.test,
        }[particion]

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "n_train": len(self.train),
            "n_validation": len(self.validation),
            "n_test": len(self.test),
            "n_total": len(self.train) + len(self.validation) + len(self.test),
            "proporciones_observadas": {
                "TRAIN": self._prop(len(self.train)),
                "VALIDATION": self._prop(len(self.validation)),
                "TEST": self._prop(len(self.test)),
            },
            "proporciones_objetivo": dict(PROPORCIONES),
            "semilla": self.semilla,
            "sello": self.sello,
            "estratificado": self.estratificado,
            "unidad_de_separacion": "UNIDAD_ANALITICA (Periodo, Id. Asignatura, Grupo)",
        }

    def _prop(self, n: int) -> float | None:
        total = len(self.train) + len(self.validation) + len(self.test)
        return round(n / total, 6) if total else None


def construir_particiones(
    unidades: Sequence[str],
    *,
    semilla: int = 20260101,
    claves_estrato: dict[str, str] | None = None,
) -> Particiones:
    """Construye TRAIN/VALIDATION/TEST separando por unidad analítica.

    La separación se hace **por unidad**: cada identificador aparece en exactamente
    una partición. Una unidad nunca se parte entre particiones, porque hacerlo
    filtraría información de entrenamiento hacia la evaluación.
    """
    unicas = sorted(set(unidades))
    n = len(unicas)
    if n == 0:
        p = Particiones(semilla=semilla, estratificado=False)
        p.sello = _sellar(p)
        return p

    rng = np.random.default_rng(semilla)
    estratificado = bool(claves_estrato)

    if estratificado and claves_estrato:
        # Se reparte dentro de cada estrato para preservar su composición.
        grupos: dict[str, list[str]] = {}
        for u in unicas:
            grupos.setdefault(claves_estrato.get(u, "SIN_ESTRATO"), []).append(u)
        train, val, test = [], [], []
        for k in sorted(grupos):
            miembros = sorted(grupos[k])
            perm = rng.permutation(len(miembros))
            ordenados = [miembros[int(i)] for i in perm]
            m = len(ordenados)
            n_train = int(round(m * PROPORCIONES["TRAIN"]))
            n_val = int(round(m * PROPORCIONES["VALIDATION"]))
            n_train = min(n_train, m)
            n_val = min(n_val, m - n_train)
            train.extend(ordenados[:n_train])
            val.extend(ordenados[n_train:n_train + n_val])
            test.extend(ordenados[n_train + n_val:])
    else:
        ordenados = [unicas[int(i)] for i in rng.permutation(n)]
        n_train = int(round(n * PROPORCIONES["TRAIN"]))
        n_val = int(round(n * PROPORCIONES["VALIDATION"]))
        train = ordenados[:n_train]
        val = ordenados[n_train:n_train + n_val]
        test = ordenados[n_train + n_val:]

    p = Particiones(
        train=sorted(train), validation=sorted(val), test=sorted(test),
        semilla=semilla, estratificado=estratificado,
    )
    p.sello = _sellar(p)
    return p


def _sellar(p: Particiones) -> str:
    canonico = json.dumps(
        {"TRAIN": sorted(p.train), "VALIDATION": sorted(p.validation),
         "TEST": sorted(p.test), "semilla": p.semilla},
        sort_keys=True, ensure_ascii=False,
    )
    return hashlib.sha256(canonico.encode("utf-8")).hexdigest()


def verificar_no_fuga(p: Particiones, *, contextos_por_unidad: dict[str, Any] | None = None) -> dict[str, Any]:
    """Verifica que ninguna unidad aparezca en más de una partición.

    Comprueba también, cuando se dispone de la información, que las particiones no
    compartan asignatura-grupo ni filas: la unidad es ``(Periodo, Id. Asignatura,
    Grupo)`` y el identificador ya la representa, de modo que la intersección vacía
    de identificadores **es** la garantía de separación por unidad.
    """
    s_train, s_val, s_test = set(p.train), set(p.validation), set(p.test)
    inter_tv = sorted(s_train & s_val)
    inter_tt = sorted(s_train & s_test)
    inter_vt = sorted(s_val & s_test)
    duplicados = [
        u for u in set(p.train) | set(p.validation) | set(p.test)
        if (p.train + p.validation + p.test).count(u) > 1
    ]
    completo = len(s_train) + len(s_val) + len(s_test) == len(
        p.train + p.validation + p.test
    )
    ok = not (inter_tv or inter_tt or inter_vt or duplicados) and completo

    # Verificación adicional: ninguna asignatura-grupo se repite dentro de una
    # partición (sería una unidad contada dos veces).
    repes: dict[str, list[str]] = {}
    for nombre, lista in (("TRAIN", p.train), ("VALIDATION", p.validation),
                          ("TEST", p.test)):
        vistos: dict[str, int] = {}
        for u in lista:
            vistos[u] = vistos.get(u, 0) + 1
        repes[nombre] = [u for u, c in vistos.items() if c > 1]

    return {
        "interseccion_train_validation": inter_tv[:20],
        "interseccion_train_test": inter_tt[:20],
        "interseccion_validation_test": inter_vt[:20],
        "unidades_duplicadas": duplicados[:20],
        "n_duplicados": len(duplicados),
        "particiones_cubren_todo_sin_repetir": completo,
        "duplicados_intra_particion": {k: v[:20] for k, v in repes.items()},
        "separacion_por_unidad_analitica": ok,
        "veredicto": "PASA" if ok else "NO_CUMPLE",
    }


def verificar_test_reservado(
    p: Particiones,
    *,
    unidades_usadas_en_ajuste: Sequence[str],
) -> dict[str, Any]:
    """Verifica que TEST no haya participado en el ajuste.

    Se comprueba contra el registro de unidades efectivamente usadas para ajustar
    el calibrador. Si alguna unidad de TEST aparece allí, la evaluación fuera de
    muestra está invalidada.
    """
    contaminantes = sorted(set(p.test) & set(unidades_usadas_en_ajuste))
    ok = not contaminantes
    return {
        "n_test": len(p.test),
        "n_unidades_en_ajuste": len(set(unidades_usadas_en_ajuste)),
        "unidades_de_test_usadas_en_ajuste": contaminantes[:20],
        "n_contaminantes": len(contaminantes),
        "test_reservado": ok,
        "veredicto": "PASA" if ok else "NO_CUMPLE",
    }
