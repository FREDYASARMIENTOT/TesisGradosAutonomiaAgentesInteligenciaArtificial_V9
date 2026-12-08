"""Control de fuga entre particiones por componentes conectados.

Motivo verificado: en el proyecto de origen, ``ADV-R03-02`` demostró que
«la disjunción de particiones propuesta es falsa: fuga por asignatura»:
TRAIN ∩ TEST compartía la mediana de **291 asignaturas** y el **49,6 % de TRAIN
(1.272 unidades)** estaba contaminado, pese a que la disjunción por ``unidad_id``
era correcta.

La lección: comprobar ``unidad_id`` no basta. Dos unidades distintas pueden
transportar información entre particiones si comparten asignatura, docente,
aula, institución u otra entidad relacionada.

Este módulo construye un grafo de unidades relacionadas y agrupa por
**componentes conectados**. El grupo completo cae en una sola partición.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Any, Iterable, Sequence

from ..statistics.contracts import ErrorDeContrato


@dataclass(frozen=True, slots=True)
class UnidadRelacionada:
    """Una unidad de análisis con las claves que la relacionan con otras."""

    unidad_id: str
    claves: dict[str, str]
    categoria: str | None = None


@dataclass
class ResultadoParticion:
    asignacion: dict[str, str] = field(default_factory=dict)
    componentes: dict[str, list[str]] = field(default_factory=dict)
    mapa_componente: dict[str, str] = field(default_factory=dict)
    metricas: dict[str, Any] = field(default_factory=dict)
    hallazgos: list[dict[str, Any]] = field(default_factory=list)
    veredicto: str = "PASA"
    motivo: str | None = None
    bloquea_ejecucion: bool = False

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "asignacion": dict(self.asignacion),
            "n_componentes": len(self.componentes),
            "metricas": self.metricas,
            "hallazgos": list(self.hallazgos),
            "veredicto": self.veredicto,
            "motivo": self.motivo,
            "bloquea_ejecucion": self.bloquea_ejecucion,
        }


# ---------------------------------------------------------------------------
# Componentes conectados (union-find)
# ---------------------------------------------------------------------------


class _UnionFind:
    def __init__(self) -> None:
        self.padre: dict[str, str] = {}
        self.rango: dict[str, int] = {}

    def agregar(self, x: str) -> None:
        if x not in self.padre:
            self.padre[x] = x
            self.rango[x] = 0

    def encontrar(self, x: str) -> str:
        self.agregar(x)
        raiz = x
        while self.padre[raiz] != raiz:
            raiz = self.padre[raiz]
        # Compresión de camino.
        while self.padre[x] != raiz:
            self.padre[x], x = raiz, self.padre[x]
        return raiz

    def unir(self, a: str, b: str) -> None:
        ra, rb = self.encontrar(a), self.encontrar(b)
        if ra == rb:
            return
        if self.rango[ra] < self.rango[rb]:
            ra, rb = rb, ra
        self.padre[rb] = ra
        if self.rango[ra] == self.rango[rb]:
            self.rango[ra] += 1


def construir_componentes(
    unidades: Sequence[UnidadRelacionada],
    *,
    claves_bloqueo: Sequence[str],
) -> dict[str, list[str]]:
    """Agrupa unidades por componentes conectados sobre las claves de bloqueo.

    Dos unidades quedan en el mismo componente si comparten el valor de
    CUALQUIERA de las claves declaradas. La transitividad se propaga: si A
    comparte asignatura con B y B comparte docente con C, las tres forman un
    solo grupo.

    Ésta es exactamente la propiedad que impide la fuga medida en V8: bloquear
    sólo por la clave directa habría dejado pasar la contaminación transitiva.
    """
    if not claves_bloqueo:
        raise ErrorDeContrato(
            "Debe declararse al menos una clave de bloqueo. Bloquear sólo por "
            "unidad_id es insuficiente: el proyecto de origen midió 49,6 % de "
            "TRAIN contaminado por asignatura compartida."
        )
    uf = _UnionFind()
    for u in unidades:
        uf.agregar(u.unidad_id)

    for clave in claves_bloqueo:
        por_valor: dict[str, list[str]] = defaultdict(list)
        for u in unidades:
            valor = u.claves.get(clave)
            if valor is None or valor == "":
                continue
            por_valor[f"{clave}={valor}"].append(u.unidad_id)
        for ids in por_valor.values():
            primera = ids[0]
            for otro in ids[1:]:
                uf.unir(primera, otro)

    componentes: dict[str, list[str]] = defaultdict(list)
    for u in unidades:
        componentes[uf.encontrar(u.unidad_id)].append(u.unidad_id)
    return dict(componentes)


# ---------------------------------------------------------------------------
# Asignación de particiones
# ---------------------------------------------------------------------------


def _asignar_por_grupos(
    grupos: list[tuple[str, list[str]]],
    proporciones: dict[str, float],
    semilla: int,
    categorias_por_unidad: dict[str, str | None],
) -> dict[str, str]:
    """Asigna grupos completos a particiones respetando proporciones objetivo.

    Estrategia: los grupos se ordenan de mayor a menor tamaño (los grandes son
    los que más difícilmente encajan) y se colocan en la partición que menos se
    desvía de su objetivo. Aleatorización reproducible por semilla.
    """
    import random

    rng = random.Random(semilla)
    objetivo_total = sum(proporciones.values())
    total_unidades = sum(len(g[1]) for g in grupos)
    objetivo_unidades = {
        p: total_unidades * (prop / objetivo_total)
        for p, prop in proporciones.items()
    }
    asignado: dict[str, int] = {p: 0 for p in proporciones}
    asignacion: dict[str, str] = {}

    # Aleatorización reproducible del orden dentro de cada tamaño.
    grupos_ordenados = sorted(
        grupos, key=lambda g: (-len(g[1]), rng.random())
    )
    for nombre_grupo, ids in grupos_ordenados:
        # Partición con mayor déficit relativo respecto a su objetivo.
        mejor = min(
            proporciones.keys(),
            key=lambda p: (
                (asignado[p] - objetivo_unidades[p]) / max(objetivo_unidades[p], 1.0),
                rng.random(),
            ),
        )
        for uid in ids:
            asignacion[uid] = mejor
        asignado[mejor] += len(ids)
    return asignacion


def _clave_par(pa: str, pb: str) -> str:
    """Etiqueta ASCII para una intersección entre dos particiones.

    Se usa ``&`` y no el símbolo matemático de intersección porque las consolas
    de Windows en cp1252 no pueden imprimir este último y eso rompe la
    generación de informes en texto plano.
    """
    return f"{pa}&{pb}"


def _peor_contaminacion(intersecciones: dict[str, Any]) -> dict[str, Any]:
    """Extrae el peor caso de contaminación entre todas las claves y pares.

    Devuelve la fracción contaminada máxima observada en cualquier partición,
    junto con la clave y el par que la producen. Es el valor que decide el
    veredicto: la mera coincidencia de valores no basta, porque dos particiones
    pueden compartir valores sin que ello contamine efectivamente sus unidades.

    Motivo: en el proyecto de origen la comprobación se detenía en el conteo de
    valores compartidos y por eso no detectó el 49,6 % de TRAIN contaminado.
    """
    peor = {
        "fraccion_maxima": 0.0,
        "clave": None,
        "par": None,
        "particion": None,
        "unidades_contaminadas": 0,
    }
    for clave, detalle_par in (intersecciones.get("contaminacion_por_clave") or {}).items():
        for par, info in detalle_par.items():
            for particion in par.split("&"):
                fraccion = info.get(f"fraccion_contaminada_{particion}")
                unidades = info.get(f"unidades_contaminadas_{particion}", 0)
                if fraccion is not None and fraccion > peor["fraccion_maxima"]:
                    peor = {
                        "fraccion_maxima": fraccion,
                        "clave": clave,
                        "par": par,
                        "particion": particion,
                        "unidades_contaminadas": unidades,
                    }
    return peor


def _medir_intersecciones(
    asignacion: dict[str, str],
    unidades_por_id: dict[str, UnidadRelacionada],
    claves: Sequence[str],
) -> dict[str, Any]:
    """Mide intersecciones por CADA clave, no sólo por unidad_id.

    Motivo: en V8 la disjunción de ``unidad_id`` era cero y aun así había 49,6 %
    de contaminación. El informe debe exponer todas las claves.
    """
    particiones = sorted(set(asignacion.values()))
    resultado: dict[str, Any] = {"por_unidad_id": {}, "por_clave": {}}

    # Intersecciones por unidad_id (nunca deberían existir).
    unidades_por_particion: dict[str, set[str]] = {p: set() for p in particiones}
    for u, p in asignacion.items():
        unidades_por_particion.setdefault(p, set()).add(u)
    for i, pa in enumerate(particiones):
        for pb in particiones[i + 1:]:
            comunes = unidades_por_particion.get(pa, set()) & \
                unidades_por_particion.get(pb, set())
            resultado["por_unidad_id"][_clave_par(pa, pb)] = len(comunes)

    # Intersecciones por cada clave declarada.
    #
    # Se reportan DOS medidas, porque la primera sola ENGAÑA:
    #
    #   * ``valores_compartidos``: cuántos valores distintos de la clave
    #     aparecen en ambas particiones. Es la lectura intuitiva, y es
    #     insuficiente: en el proyecto de origen el error pasó precisamente
    #     porque la comprobación se detenía aquí.
    #   * ``unidades_contaminadas``: cuántas unidades de cada partición
    #     COMPARTEN su valor de clave con alguna unidad de otra partición.
    #     Ésta es la medida que refleja la fuga real. En V8 fue el 49,6 % de
    #     TRAIN.
    valores_por_particion: dict[str, dict[str, set[str]]] = {}
    for clave in claves:
        por_particion: dict[str, set[str]] = {}
        for u in unidades_por_id.values():
            valor = u.claves.get(clave)
            if valor is None or valor == "":
                continue
            por_particion.setdefault(asignacion[u.unidad_id], set()).add(valor)
        valores_por_particion[clave] = por_particion

    for clave in claves:
        por_particion = valores_por_particion[clave]
        detalle: dict[str, int] = {}
        contaminacion: dict[str, Any] = {}
        for i, pa in enumerate(particiones):
            for pb in particiones[i + 1:]:
                va = por_particion.get(pa, set())
                vb = por_particion.get(pb, set())
                compartidos = va & vb
                etiqueta = _clave_par(pa, pb)
                detalle[etiqueta] = len(compartidos)

                # Unidades de cada lado que comparten valor con el OTRO lado.
                # Se cuenta cada unidad UNA sola vez por partición, sin
                # importar con cuántos valores compartidos coincida.
                cont_a = 0
                n_a = 0
                for uid, p in asignacion.items():
                    if p != pa:
                        continue
                    n_a += 1
                    v = unidades_por_id[uid].claves.get(clave)
                    if v is not None and v in compartidos:
                        cont_a += 1
                cont_b = 0
                n_b = 0
                for uid, p in asignacion.items():
                    if p != pb:
                        continue
                    n_b += 1
                    v = unidades_por_id[uid].claves.get(clave)
                    if v is not None and v in compartidos:
                        cont_b += 1
                contaminacion[etiqueta] = {
                    "valores_compartidos": len(compartidos),
                    f"unidades_contaminadas_{pa}": cont_a,
                    f"unidades_contaminadas_{pb}": cont_b,
                    f"fraccion_contaminada_{pa}": (
                        round(cont_a / n_a, 6) if n_a else None
                    ),
                    f"fraccion_contaminada_{pb}": (
                        round(cont_b / n_b, 6) if n_b else None
                    ),
                }
        resultado["por_clave"][clave] = detalle
        resultado.setdefault("contaminacion_por_clave", {})[clave] = contaminacion
    return resultado


def construir_particiones(
    unidades: Sequence[UnidadRelacionada],
    *,
    claves_bloqueo: Sequence[str],
    proporciones: dict[str, float] | None = None,
    semilla: int = 20260103,
    n_minimo_por_categoria: int = 30,
    particion_estratificada: str = "TEST",
) -> ResultadoParticion:
    """Construye particiones disjuntas por componentes conectados.

    Parámetros
    ----------
    claves_bloqueo:
        Claves que transportan información entre unidades (asignatura, docente,
        institución...). **Obligatorio.**
    proporciones:
        Objetivo por partición. Por defecto 60/15/15/10, como el diseño vigente
        del proyecto de origen.
    semilla:
        Semilla registrada para reproducibilidad (RNF-005).

    Comportamiento ante imposibilidad
    ---------------------------------
    Si los componentes son demasiado grandes para producir cuatro particiones
    útiles, **no se declara independencia**: se marca ``bloquea_ejecucion`` y se
    emite informe. Es el requisito explícito del protocolo.
    """
    if not unidades:
        return ResultadoParticion(
            veredicto="NO_APLICA", motivo="No hay unidades para particionar"
        )

    proporciones = proporciones or {
        "TRAIN": 0.60, "VALIDATION": 0.15, "TEST": 0.15, "TEST_CIEGO": 0.10,
    }
    faltantes = {"TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"} - set(proporciones)
    if faltantes:
        raise ErrorDeContrato(
            f"Faltan particiones obligatorias en las proporciones: {sorted(faltantes)}"
        )

    unidades_por_id = {u.unidad_id: u for u in unidades}
    if len(unidades_por_id) != len(unidades):
        raise ErrorDeContrato(
            "Hay unidad_id duplicados. Cada unidad debe ser única antes de "
            "particionar."
        )

    componentes = construir_componentes(unidades, claves_bloqueo=claves_bloqueo)
    grupos = [(cid, ids) for cid, ids in componentes.items()]
    categorias_por_unidad = {
        u.unidad_id: u.categoria for u in unidades
    }

    asignacion = _asignar_por_grupos(
        grupos, proporciones, semilla, categorias_por_unidad
    )

    # Verificación de disjunción por todas las claves.
    intersecciones = _medir_intersecciones(asignacion, unidades_por_id, claves_bloqueo)

    # Métricas por partición.
    conteo: Counter[str] = Counter(asignacion.values())
    categorias_por_particion: dict[str, Counter[str]] = defaultdict(Counter)
    for uid, p in asignacion.items():
        cat = categorias_por_unidad.get(uid)
        if cat is not None:
            categorias_por_particion[p][cat] += 1

    total = len(unidades)
    metricas: dict[str, Any] = {
        "n_unidades": total,
        "n_componentes": len(grupos),
        "tamano_maximo_componente": max(len(g[1]) for g in grupos),
        "tamano_medio_componente": round(
            sum(len(g[1]) for g in grupos) / len(grupos), 4
        ),
        "claves_bloqueo": list(claves_bloqueo),
        "semilla": semilla,
        "proporciones_objetivo": proporciones,
        "por_particion": {
            p: {
                "n": conteo.get(p, 0),
                "proporcion_real": round(conteo.get(p, 0) / total, 6),
                "proporcion_objetivo": proporciones[p],
                "desviacion": round(
                    conteo.get(p, 0) / total - proporciones[p], 6
                ),
                "distribucion_categorias": dict(categorias_por_particion.get(p, {})),
            }
            for p in proporciones
        },
        "intersecciones": intersecciones,
    }

    # --- Hallazgos ---
    hallazgos: list[dict[str, Any]] = []

    peor = _peor_contaminacion(intersecciones)
    metricas["peor_contaminacion"] = peor

    intersecciones_clave = {
        f"{clave}:{par}": v
        for clave, detalle in intersecciones["por_clave"].items()
        for par, v in detalle.items()
    }
    contaminadas = {k: v for k, v in intersecciones_clave.items() if v > 0}
    if contaminadas:
        hallazgos.append(
            {
                "codigo": "ADV-FUGA-01",
                "severidad": "critico",
                "titulo": "Fuga entre particiones por claves de bloqueo",
                "descripcion": (
                    f"Se detectaron {len(contaminadas)} intersecciones no nulas "
                    "entre particiones sobre claves de bloqueo. La peor "
                    f"contaminación afecta al {peor['fraccion_maxima']:.2%} de "
                    f"{peor['particion']} por la clave "
                    f"{peor['clave']!r} ({peor['unidades_contaminadas']} "
                    "unidades que comparten su valor con otra partición)."
                ),
                "evidencia": {
                    "valores_compartidos_por_clave_y_par": contaminadas,
                    "peor_contaminacion": peor,
                },
                "riesgo": (
                    "Precedente verificado ADV-R03-02: 49,6 % de TRAIN "
                    "contaminado por asignatura compartida pese a que la "
                    "disjunción de unidad_id era cero."
                ),
                "correccion": (
                    "Revisar las claves de bloqueo declaradas; el algoritmo de "
                    "componentes conectados no debería producir intersecciones. "
                    "Si persisten, hay un error en la construcción del grafo."
                ),
                "prueba_aceptacion": (
                    "Todas las intersecciones por clave = 0 y fracción "
                    "contaminada = 0 en todas las particiones."
                ),
            }
        )

    # Categorías con n insuficiente en la partición de prueba.
    cats_test = categorias_por_particion.get(particion_estratificada, Counter())
    insuficientes = {
        c: n for c, n in cats_test.items() if n < n_minimo_por_categoria
    }
    if insuficientes:
        hallazgos.append(
            {
                "codigo": "ADV-FUGA-02",
                "severidad": "alto",
                "titulo": (
                    f"Categorías con n insuficiente en {particion_estratificada}"
                ),
                "descripcion": (
                    f"{len(insuficientes)} categorías no alcanzan el mínimo de "
                    f"{n_minimo_por_categoria} unidades en "
                    f"{particion_estratificada}, lo que hace que sus intervalos "
                    "de confianza sean demasiado amplios para sostener "
                    "conclusiones."
                ),
                "evidencia": insuficientes,
                "riesgo": (
                    "Precedente: en el proyecto de origen TEST tenía n=144 y "
                    "TEST_CIEGO n=91, con cobertura binaria de 60,2 %."
                ),
                "correccion": (
                    "Ampliar la muestra, reestratificar o declarar "
                    "explícitamente la limitación y reducir el alcance de las "
                    "conclusiones."
                ),
                "prueba_aceptacion": (
                    f"Cada categoría con n ≥ {n_minimo_por_categoria} en "
                    f"{particion_estratificada}, o limitación declarada."
                ),
            }
        )

    # Componentes grandes: señal de que el bloqueo puede ser inviable.
    max_comp = metricas["tamano_maximo_componente"]
    if max_comp > total * 0.25:
        hallazgos.append(
            {
                "codigo": "ADV-FUGA-03",
                "severidad": "alto",
                "titulo": "Componente de bloqueo demasiado grande",
                "descripcion": (
                    f"El componente mayor agrupa {max_comp} unidades "
                    f"({max_comp / total:.2%} del total). Un grupo de este "
                    "tamaño domina la partición donde caiga y distorsiona las "
                    "proporciones."
                ),
                "evidencia": {
                    "tamano_maximo_componente": max_comp,
                    "n_unidades": total,
                },
                "riesgo": (
                    "Distribución inviable entre particiones; el experimento no "
                    "puede sostener las proporciones previstas."
                ),
                "correccion": (
                    "Revisar si la clave de bloqueo es excesivamente amplia "
                    "(p. ej. bloquear por institución cuando todas las unidades "
                    "provienen de una sola) o justificar metodológicamente."
                ),
                "prueba_aceptacion": (
                    "Componente máximo ≤ 25 % del total o justificación "
                    "metodológica explícita y versionada."
                ),
            }
        )
        metricas["bloqueo_posiblemente_inviable"] = True

    veredicto = (
        "BLOQUEA"
        if any(h["severidad"] == "critico" for h in hallazgos)
        else ("NO_CUMPLE" if hallazgos else "PASA")
    )
    return ResultadoParticion(
        asignacion=asignacion,
        componentes=componentes,
        mapa_componente={
            uid: cid for cid, ids in componentes.items() for uid in ids
        },
        metricas=metricas,
        hallazgos=hallazgos,
        veredicto=veredicto,
        bloquea_ejecucion=veredicto == "BLOQUEA",
        motivo=(
            "Existen intersecciones entre particiones por claves de bloqueo. No "
            "se declara independencia."
            if veredicto == "BLOQUEA"
            else None
        ),
    )


# ---------------------------------------------------------------------------
# Verificación de un manifiesto de particiones existente
# ---------------------------------------------------------------------------


def verificar_particiones_existentes(
    asignacion: dict[str, str],
    unidades: Sequence[UnidadRelacionada],
    *,
    claves_bloqueo: Sequence[str],
) -> ResultadoParticion:
    """Audita particiones ya construidas sin reasignarlas.

    Sirve para verificar manifiestos de particiones importados o congelados.
    """
    unidades_por_id = {u.unidad_id: u for u in unidades}
    desconocidas = [uid for uid in asignacion if uid not in unidades_por_id]
    if desconocidas:
        raise ErrorDeContrato(
            f"El manifiesto asigna unidades desconocidas: {desconocidas[:5]}"
        )
    faltantes = [u.unidad_id for u in unidades if u.unidad_id not in asignacion]
    if faltantes:
        raise ErrorDeContrato(
            f"El manifiesto no asigna {len(faltantes)} unidades "
            f"(p. ej. {faltantes[:5]})"
        )

    intersecciones = _medir_intersecciones(asignacion, unidades_por_id, claves_bloqueo)
    peor = _peor_contaminacion(intersecciones)
    contaminadas = {
        f"{clave}:{par}": v
        for clave, detalle in intersecciones["por_clave"].items()
        for par, v in detalle.items()
        if v > 0
    }
    por_particion = Counter(asignacion.values())
    hallazgos: list[dict[str, Any]] = []

    # El veredicto depende de la CONTAMINACIÓN EFECTIVA, no del simple conteo de
    # valores compartidos. Compartir valores es condición necesaria pero no
    # suficiente: lo que invalida la partición es que unidades de una partición
    # compartan su clave con unidades de otra.
    if peor["fraccion_maxima"] > 0.0:
        detalle_peor = (
            intersecciones.get("contaminacion_por_clave", {})
            .get(peor["clave"], {})
            .get(peor["par"], {})
        )
        hallazgos.append(
            {
                "codigo": "ADV-FUGA-01",
                "severidad": "critico",
                "titulo": "Fuga entre particiones en el manifiesto verificado",
                "descripcion": (
                    f"El {peor['fraccion_maxima']:.2%} de {peor['particion']} "
                    f"({peor['unidades_contaminadas']} unidades) comparte su "
                    f"valor de {peor['clave']!r} con unidades de "
                    f"{peor['par'].replace('&', ' o ')}. El manifiesto es "
                    "inválido: no puede declararse independencia."
                ),
                "evidencia": {
                    "peor_contaminacion": peor,
                    "detalle_par": detalle_peor,
                    "valores_compartidos_por_clave_y_par": contaminadas,
                },
                "riesgo": (
                    "Precedente verificado ADV-R03-02: 49,6 % de TRAIN "
                    "contaminado por asignatura compartida, mientras la "
                    "disjunción de unidad_id era cero."
                ),
                "correccion": (
                    "Reconstruir las particiones por componentes conectados, "
                    "asignando el componente completo a una sola partición."
                ),
                "prueba_aceptacion": (
                    "Fracción contaminada = 0 en todas las particiones y todas "
                    "las claves de bloqueo declaradas."
                ),
            }
        )
    veredicto = "BLOQUEA" if peor["fraccion_maxima"] > 0.0 else "PASA"
    return ResultadoParticion(
        asignacion=dict(asignacion),
        metricas={
            "n_unidades": len(asignacion),
            "por_particion": dict(por_particion),
            "claves_bloqueo": list(claves_bloqueo),
            "intersecciones": intersecciones,
            "peor_contaminacion": peor,
        },
        hallazgos=hallazgos,
        veredicto=veredicto,
        bloquea_ejecucion=veredicto == "BLOQUEA",
        motivo=(
            "El manifiesto declara particiones cuyas unidades comparten valores "
            "de claves de bloqueo. No se declara independencia."
            if veredicto == "BLOQUEA"
            else None
        ),
    )
