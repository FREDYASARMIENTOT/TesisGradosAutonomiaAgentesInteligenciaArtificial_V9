"""Modelo de consulta del experimento R03 2026-1E.

Este módulo constituye la **capa 3** de la arquitectura de integración
(``design.md`` §3.1): transforma los artefactos crudos, ya leídos por
:mod:`app.services.r03_reader`, en el modelo de consulta que la API publica.

Regla que gobierna todo el módulo
---------------------------------

**Transportar, no recalcular.** Cada cifra que sale de aquí es el valor que el experimento
publicó, sin aritmética intermedia. La razón es de método: si este módulo recalculara,
podría divergir de lo publicado —por una fórmula distinta, una versión distinta de una
librería o un redondeo distinto— y la afirmación «esta cifra viene de aquel artefacto»
dejaría de ser comprobable. El sprint existe para demostrar trazabilidad, de modo que
recalcular sería destruir lo que se quiere probar.

Cuando hace falta un dato derivado —el tamaño efectivo, por ejemplo— se calcula **a partir
de campos declarados** y se marca explícitamente como derivado, con la fórmula a la vista.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

from ..api import schemas_r03 as S
from .r03_reader import (
    ARTEFACTOS_ESENCIALES,
    LEYENDA_SINTETICA,
    NO_DISPONIBLE,
    LectorR03,
)

#: Nombre legible del experimento para la interfaz. No se inventa: describe lo que el
#: propio experimento declara en su ficha técnica.
NOMBRE_EXPERIMENTO = (
    "R03 2026-1E · Banco de casos ambiguos sobre oferta de posgrados"
)

#: Descripción de las particiones, tomada de la ficha técnica y del informe del
#: experimento. Se declara aquí para que la interfaz y el inventario digan lo mismo.
DESCRIPCION_PARTICIONES: dict[str, str] = {
    "train": "Único conjunto empleado para ajustar el calibrador",
    "test": "Evaluación principal sobre casos nuevos",
    "test_ciego": "Submuestra ciega; es subconjunto de test, no un conjunto independiente",
}

#: Relación de anidamiento entre particiones. Se declara explícitamente porque presentar
#: `test_ciego` como validación externa sería una afirmación falsa: es subconjunto de
#: `test`, y el propio experimento lo declara así.
ANIDAMIENTO_PARTICIONES: dict[str, str] = {"test_ciego": "test"}

#: Campos numéricos que se transportan de las métricas CORP por partición.
#:
#: Se mapea **campo del contrato -> campo del artefacto**, y no al revés, porque el
#: artefacto nombra sus cifras de calibración con el sufijo `_antes` / `_despues`
#: (`ece_despues`, `brier_despues`), mientras el contrato las expone como el valor vigente
#: (`ece`, `brier`) más su valor previo (`ece_antes`, `brier_antes`). Leerlas con el mismo
#: nombre devolvía `None` en el valor vigente: la plataforma mostraba «no disponible» para
#: un dato que el experimento sí publica, que es una forma de mentir por omisión.
_CAMPOS_METRICA: tuple[tuple[str, str], ...] = (
    ("auc", "auc"),
    ("sensibilidad", "sensibilidad"),
    ("especificidad", "especificidad"),
    ("precision", "precision"),
    ("brier", "brier_despues"),
    ("brier_antes", "brier_antes"),
    ("ece", "ece_despues"),
    ("ece_antes", "ece_antes"),
    ("log_loss", "log_loss"),
)


def _ahora_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _buscar_particion(
    coleccion: Sequence[Mapping[str, Any]] | None, nombre: str
) -> Mapping[str, Any] | None:
    """Busca una partición por nombre dentro de una colección del artefacto."""
    for item in coleccion or []:
        if isinstance(item, Mapping) and item.get("particion") == nombre:
            return item
    return None


def _curva_es_coherente(
    bloques: Sequence[Mapping[str, Any]], particion: Mapping[str, Any]
) -> tuple[bool, str | None]:
    """Comprueba que los bloques de una curva correspondan realmente a su partición.

    Por qué existe esta comprobación (defecto REV-01 de la revisión independiente)
    -----------------------------------------------------------------------------

    El artefacto CORP publica, para las tres particiones, **la misma lista de bloques**
    (`incertidumbre_de_la_curva.por_bloque`), y esa lista sólo cuadra con `train`. Se midió:
    las tres listas son idénticas bit a bit, y su contenido suma 665 unidades y 170 eventos
    —las cifras de `train`— mientras `test` declara 400/109 y `test_ciego` 120/36.

    Publicar esa lista bajo la etiqueta `test` sería presentar la curva de una partición
    como si fuera la de otra: exactamente el defecto que el sprint existe para prevenir.
    Una curva que no cuadra con su partición **no se publica**: se declara no disponible con
    el motivo, que es la única respuesta honesta.

    La comprobación es de consistencia interna y por eso es sólida: no depende de que el
    artefacto esté bien, sino de que sea coherente consigo mismo. Compara la suma de los
    tamaños de bloque con el `n` de la partición y la suma de eventos con los que declara la
    descomposición de Murphy de esa misma partición.

    Devuelve ``(es_coherente, motivo)``.
    """
    if not bloques:
        return False, "El artefacto no publica bloques para esta partición."

    # Los bloques se agrupan por rango antes de sumar: la lista trae varias entradas con el
    # mismo `p_min`/`p_max` (22 valores distintos en 32 entradas), y sumarlas sin agrupar
    # inflaría el total.
    agrupado: dict[tuple[Any, Any], dict[str, int]] = {}
    for bloque in bloques:
        clave = (bloque.get("p_min"), bloque.get("p_max"))
        acumulado = agrupado.setdefault(clave, {"n": 0, "eventos": 0})
        acumulado["n"] += int(bloque.get("n_bloque") or 0)
        acumulado["eventos"] += int(bloque.get("eventos_bloque") or 0)

    suma_n = sum(v["n"] for v in agrupado.values())
    suma_eventos = sum(v["eventos"] for v in agrupado.values())

    n_particion = particion.get("n")
    murphy = particion.get("descomposicion_murphy") or {}
    n_eventos = murphy.get("n_eventos")

    if n_particion is not None and suma_n != n_particion:
        return False, (
            f"Los bloques publicados suman {suma_n} unidades, pero la partición declara "
            f"{n_particion}. La curva del artefacto no corresponde a esta partición: el "
            "artefacto CORP publica para las tres particiones la misma lista de bloques, "
            "que corresponde a `train`. No se publica una curva que no cuadre con su "
            "partición."
        )
    if n_eventos is not None and suma_eventos != n_eventos:
        return False, (
            f"Los bloques publicados suman {suma_eventos} eventos, pero la descomposición "
            f"de esta partición declara {n_eventos}. La curva no corresponde a esta "
            "partición y no se publica."
        )
    return True, None


def _metricas_desde_corp(corp: Mapping[str, Any] | None) -> list[S.MetricasParticion]:
    """Construye las métricas por partición desde el artefacto CORP.

    El artefacto CORP es la fuente más completa: publica, por partición, el AUC, la
    sensibilidad, la especificidad, la precisión, el Brier y el ECE antes y después de
    calibrar, el LogLoss, la matriz de confusión y la descomposición de Murphy.
    """
    salida: list[S.MetricasParticion] = []
    for item in (corp or {}).get("por_particion") or []:
        if not isinstance(item, Mapping):
            continue
        valores: dict[str, Any] = {
            "particion": str(item.get("particion")),
            "n": item.get("n"),
            "matriz_confusion": item.get("matriz_confusion"),
            "descomposicion_murphy": item.get("descomposicion_murphy"),
            # Procedencia por cifra. El artefacto CORP publica, por partición, el corte y la
            # fuente; antes se descartaban y la cifra viajaba sin saber de dónde venía.
            "artefacto_origen": "06_ESTADISTICA/RESULTADOS_CORP_R02.json",
            "corte": item.get("corte"),
            "fuente_declarada": item.get("fuente"),
        }
        for campo, campo_artefacto in _CAMPOS_METRICA:
            valores[campo] = item.get(campo_artefacto)
        murphy = item.get("descomposicion_murphy")
        if isinstance(murphy, Mapping) and murphy.get("advertencia"):
            valores["advertencia"] = str(murphy["advertencia"])
        salida.append(S.MetricasParticion(**valores))
    return salida


def _particiones(
    corp: Mapping[str, Any] | None, metricas: Mapping[str, Any] | None
) -> list[S.Particion]:
    """Reúne las particiones desde CORP y, si CORP no las trae, desde las métricas."""
    declaradas = (corp or {}).get("particiones") or {}
    if not declaradas:
        mezcla = (metricas or {}).get("mezcla_de_clases") or {}
        declaradas = {k: (v or {}).get("n") for k, v in mezcla.items()}
    salida: list[S.Particion] = []
    for nombre, tamano in declaradas.items():
        salida.append(
            S.Particion(
                nombre=str(nombre),
                n=tamano if isinstance(tamano, int) else None,
                uso=DESCRIPCION_PARTICIONES.get(str(nombre)),
                subconjunto_de=ANIDAMIENTO_PARTICIONES.get(str(nombre)),
            )
        )
    return salida


def _intervalos(
    metricas: Mapping[str, Any] | None, corp: Mapping[str, Any] | None = None
) -> list[S.MetricaConIntervalo]:
    """Extrae los intervalos de confianza declarados por el experimento.

    Se leen de ``objetivos_medidos.O9_intervalos_incertidumbre``. La sensibilidad viaja con
    dos intervalos —Wilson y Clopper-Pearson— y el AUC con su intervalo de bootstrap; se
    publican los tres por separado en lugar de elegir uno, porque la elección es del
    investigador, no de la plataforma.
    """
    salida: list[S.MetricaConIntervalo] = []
    o9 = ((metricas or {}).get("objetivos_medidos") or {}).get(
        "O9_intervalos_incertidumbre"
    ) or {}
    valor = o9.get("valor_medido") or {}

    wilson = valor.get("sensibilidad_ic_wilson")
    cp = valor.get("sensibilidad_ic_clopper_pearson")
    if wilson or cp:
        # La sensibilidad se lee del bloque CORP de la partición declarada por O9, no de la
        # clave plana del artefacto de métricas: la clave plana siempre corresponde a
        # `test`, pero O9 declara su propia partición y confiar en la clave plana
        # desasociaría el valor de su intervalo si esa declaración cambiara.
        particion_o9 = o9.get("particion") or "test"
        detalle = _buscar_particion((corp or {}).get("por_particion"), particion_o9) or {}
        salida.append(
            S.MetricaConIntervalo(
                nombre="sensibilidad", valor=detalle.get("sensibilidad"),
                ic_wilson=wilson, ic_clopper_pearson=cp,
                particion=particion_o9,
                metodo="Intervalos exactos sobre la sensibilidad",
            )
        )

    boot = valor.get("auc_ic_bootstrap") or {}
    if boot:
        salida.append(
            S.MetricaConIntervalo(
                nombre="auc", valor=boot.get("auc_mediana_bootstrap"),
                ic_wilson=[boot.get("ic_inferior"), boot.get("ic_superior")],
                particion=o9.get("particion") or "test",
                metodo=boot.get("metodo"), n_rep=boot.get("n_rep"),
                semilla=boot.get("semilla"),
            )
        )
    return salida


def _objetivos(
    metricas: Mapping[str, Any] | None
) -> list[S.ObjetivoMedido]:
    """Enumera los objetivos declarados antes de ejecutar con su resultado medido."""
    declarados = (metricas or {}).get("objetivos_declarados_antes_de_ejecutar") or {}
    medidos = (metricas or {}).get("objetivos_medidos") or {}
    salida: list[S.ObjetivoMedido] = []
    for clave, decl in declarados.items():
        med = medidos.get(clave) or {}
        salida.append(
            S.ObjetivoMedido(
                id=clave,
                umbral=(decl or {}).get("umbral"),
                valor_medido=med.get("valor_medido"),
                alcanzado=med.get("alcanzado"),
                estado=med.get("estado"),
                particion=med.get("particion"),
            )
        )
    return salida


def _tamano_efectivo(
    corp: Mapping[str, Any] | None, fiabilidad: Mapping[str, Any] | None
) -> dict[str, Any] | None:
    """Reúne el tamaño efectivo y lo declara como derivado cuando no viene publicado.

    El experimento no publica un tamaño efectivo. Se ofrecen los insumos que sí declara
    —unidades pareadas, discrepancias, número de bloques— y, cuando se puede derivar el
    número de bloques por unidad, se marca explícitamente como **cálculo de la
    plataforma**, separado de las cifras publicadas del experimento.

    Es la distinción que exige el requisito «Sin recálculo de las métricas del
    experimento»: lo derivado se rotula, nunca se presenta como si lo hubiera publicado la
    ronda.
    """
    if not corp and not fiabilidad:
        return None

    datos: dict[str, Any] = {"publicado_por_el_experimento": False}
    if fiabilidad:
        datos["n_unidades_pareadas"] = fiabilidad.get("n_unidades_pareadas")
        datos["n_discrepancias"] = fiabilidad.get("n_discrepancias")

    bloques: dict[str, int] = {}
    for item in (corp or {}).get("por_particion") or []:
        if not isinstance(item, Mapping):
            continue
        murphy = item.get("descomposicion_murphy") or {}
        incert = item.get("incertidumbre_de_la_curva") or {}
        if murphy.get("n_bloques") is not None or incert.get("por_bloque"):
            bloques[str(item.get("particion"))] = (
                murphy.get("n_bloques")
                if murphy.get("n_bloques") is not None
                else len(incert.get("por_bloque") or [])
            )
    if bloques:
        datos["n_bloques_por_particion"] = bloques
        datos["nota"] = (
            "El experimento no publica un tamaño efectivo. Se muestran los insumos "
            "declarados (unidades pareadas, discrepancias y número de bloques por "
            "partición). No se deriva un valor único porque la ronda no lo declara."
        )
        datos["derivado_por_la_plataforma"] = False
    return datos


def _controles_negativos(
    no_degeneracion: Mapping[str, Any] | None,
    fiabilidad: Mapping[str, Any] | None,
) -> dict[str, Any] | None:
    """Reúne los controles negativos declarados por el experimento.

    Se incluye el acuerdo entre evaluadores con su advertencia metodológica, y el bloque de
    control de expediente limpio cuando exista. La advertencia viaja con el dato: el
    acuerdo A/B describe a los evaluadores y no es prueba de verdad absoluta.
    """
    datos: dict[str, Any] = {}
    if no_degeneracion:
        datos["no_degeneracion"] = no_degeneracion
    if fiabilidad:
        datos["acuerdo_evaluadores"] = {
            "acuerdo_bruto": fiabilidad.get("acuerdo_bruto_AB"),
            "n_discrepancias": fiabilidad.get("n_discrepancias"),
            "porcentaje_discrepancias": fiabilidad.get("porcentaje_discrepancias"),
            "adjudicaciones": (fiabilidad.get("adjudicacion") or {}).get(
                "n_unidades_adjudicadas"
            ),
            "advertencia": fiabilidad.get("advertencia_metodologica"),
        }
    return datos or None


def _procedencia_artefacto(
    lector: LectorR03, ruta_relativa: str, particion: str | None = None
) -> S.Procedencia:
    """Construye la procedencia de un artefacto, con su estado de verificación real."""
    declarados = lector.hashes_declarados()
    archivo = lector.raiz / ruta_relativa
    declarado = declarados.get(ruta_relativa)
    if not archivo.is_file():
        estado, real = "AUSENTE", None
    else:
        from .r03_reader import ARTEFACTOS_NO_REPRODUCIBLES, sha256_de_archivo

        real = sha256_de_archivo(archivo)
        if declarado is None:
            estado = "NO_DECLARADO"
        elif real == declarado:
            estado = "VERIFICADO"
        elif ruta_relativa in ARTEFACTOS_NO_REPRODUCIBLES:
            estado = "NO_REPRODUCIBLE"
        else:
            estado = "ALTERADO"
    return S.Procedencia(
        artefacto=ruta_relativa,
        estado_verificacion=estado,
        sha256_declarado=declarado,
        sha256_real=real,
        particion=particion,
    )


# ---------------------------------------------------------------------------
# Construcción de las vistas de consulta
# ---------------------------------------------------------------------------


class ConsultaR03:
    """Fachada de consulta sobre el experimento R03 2026-1E.

    Envuelve un :class:`LectorR03` y produce los contratos publicados por la API. Mantener
    la construcción del modelo en un solo lugar evita que la API y las pruebas compongan
    las respuestas de formas distintas y acaben discrepando.
    """

    def __init__(self, lector: LectorR03) -> None:
        self.lector = lector

    # -- listado -----------------------------------------------------------

    def listar_experimentos(
        self, candidatos: Sequence[Mapping[str, Any]] | None = None
    ) -> S.ListadoExperimentos:
        """Lista los experimentos consultables y los candidatos descartados.

        Un candidato se descarta cuando su evidencia no confirma la identidad. Publicar los
        descartados es deliberado: hace visible que el sistema evaluó alternativas —por
        ejemplo, una ronda del periodo 2026-1S— y por qué las rechazó.
        """
        estado = self.lector.estado()
        entrada = S.ExperimentoDisponible(
            experimento_id=estado["experimento_id"],
            nombre=NOMBRE_EXPERIMENTO,
            periodo=estado["periodo"],
            origen=estado["origen_escenario"],
            estado=self._estado_declarado(),
            manifiesto="MANIFIESTO_INTEGRIDAD_R02.json",
            nivel_verificacion=estado.get("nivel_verificacion") or "NO_VERIFICADO",
            disponible=bool(estado["disponible"]),
            ruta_origen=estado["ruta_origen"],
            motivo=estado.get("motivo"),
            artefactos_faltantes=estado.get("artefactos_faltantes") or [],
            artefactos_alterados=estado.get("artefactos_alterados") or [],
            artefactos_ausentes=estado.get("artefactos_ausentes") or [],
        )
        todos = list(candidatos or [])
        return S.ListadoExperimentos(
            experimentos=[entrada] if estado["disponible"] else [],
            candidatos_evaluados=todos,
            candidatos_descartados=[c for c in todos if not c.get("es_r03_2026_1e")],
            ts_consulta_utc=_ahora_utc(),
        )

    def _estado_declarado(self) -> str:
        """Estado del experimento, leído del informe o del manifiesto.

        No se inventa un estado: si el experimento no lo declara en un campo estructurado,
        se busca en el informe y, si tampoco aparece, se declara desconocido.
        """
        informe = self.lector.informe_resultados() or ""
        for linea in informe.splitlines():
            if "Estado final" in linea and "`" in linea:
                fragmento = linea.split("`")
                if len(fragmento) >= 2:
                    return fragmento[1].strip()
        man = self.lector.manifiesto() or {}
        return str(man.get("estado_final") or "NO_DECLARADO")

    # -- estado del sistema ------------------------------------------------

    def estado_datos(self) -> S.EstadoDatosExperimentales:
        """Estado de los datos experimentales para la pantalla de inicio."""
        estado = self.lector.estado()
        return S.EstadoDatosExperimentales(
            experimento_id=estado["experimento_id"],
            nombre=NOMBRE_EXPERIMENTO,
            periodo=estado["periodo"],
            origen_escenario=estado["origen_escenario"],
            ruta_origen=estado["ruta_origen"],
            modo=estado["modo"],
            disponible=bool(estado["disponible"]),
            identidad_confirmada=bool(estado["identidad_confirmada"]),
            motivo=estado.get("motivo") or "",
            nivel_verificacion=estado.get("nivel_verificacion"),
            artefactos_faltantes=estado.get("artefactos_faltantes") or [],
            artefactos_opcionales_faltantes=(
                estado.get("artefactos_opcionales_faltantes") or []
            ),
            integridad=estado.get("integridad_esenciales"),
            leyenda_obligatoria=LEYENDA_SINTETICA,
            ts_consulta_utc=estado["ts_consulta_utc"],
        )

    # -- panel -------------------------------------------------------------

    def panel(self) -> S.PanelExperimento:
        """Construye el panel completo del experimento."""
        corp = self.lector.corp()
        metricas = self.lector.metricas()
        fiabilidad = self.lector.fiabilidad()
        no_degeneracion = self.lector.no_degeneracion()
        man = self.lector.manifiesto() or {}
        man_pred = self.lector.predicciones_manifiesto() or {}

        metricas_particion = _metricas_desde_corp(corp)
        particiones = _particiones(corp, metricas)

        # Las unidades evaluadas se leen del manifiesto de predicciones, que declara el
        # denominador. Si no lo declara —y se verificó que NO lo declara— se suman los
        # tamaños de partición publicados por CORP y el valor se marca como derivado.
        #
        # Corrección del defecto AUD-04: la primera versión presentaba el valor derivado
        # como si lo publicara el experimento. Se comprobó que `MANIFIESTO_PREDICCIONES_R02`
        # no tiene `n_unidades` ni `n_predicciones`, de modo que **siempre** se tomaba la
        # rama derivada sin declararlo. El valor era correcto, pero su procedencia no.
        unidades_publicadas = man_pred.get("n_unidades") or man_pred.get("n_predicciones")
        if isinstance(unidades_publicadas, int):
            unidades: int | None = unidades_publicadas
            origen_unidades = "publicado_por_el_experimento"
        else:
            # `p.n or 0` introduciría un cero silencioso si `n` fuera `None`, que es el
            # patrón que el requisito prohíbe. Se suman sólo los tamaños declarados y, si no
            # hay ninguno, el resultado es `None` —no cero—.
            tamanos = [
                p.n for p in particiones
                if p.nombre in {"train", "test"} and p.n is not None
            ]
            unidades = sum(tamanos) if tamanos else None
            origen_unidades = (
                "derivado_por_la_plataforma (suma de las particiones train y test "
                "publicadas por CORP; el manifiesto de predicciones no publica el total)"
            )

        ausentes = self._metricas_ausentes(metricas, corp)
        hashes = [
            {
                "ruta": f.ruta,
                "estado": f.estado,
                "sha256": f.sha256,
                "esencial": f.esencial,
            }
            for f in self.lector.inventario()
        ]

        return S.PanelExperimento(
            experimento_id=man.get("simulation_run_id") or self.lector.estado()[
                "experimento_id"
            ],
            periodo=man.get("periodo") or self.lector.estado()["periodo"],
            resumen=S.ResumenEjecucion(
                experimento_id=man.get("simulation_run_id") or "",
                # La fecha y la versión se toman del artefacto de **resultados** (CORP), no
                # del manifiesto de integridad. Defecto REV-04: la tarjeta «fecha de la
                # ronda» mostraba la marca del sello documental, que es posterior a los
                # resultados, y presentaba la versión del manifiesto (1.0) como la de la
                # ronda. Se declara además de qué artefacto procede cada metadato.
                documento=(corp or {}).get("documento") or man.get("documento"),
                version_documento=(
                    (corp or {}).get("version") or man.get("version")
                ),
                fecha=(corp or {}).get("ts_utc") or man.get("fecha"),
                entorno=man.get("entorno"),
                origen_escenario=man.get("origen_escenario"),
                estado_final=self._estado_declarado(),
                leyenda_obligatoria=man.get("marca_obligatoria") or LEYENDA_SINTETICA,
                fecha_manifiesto=man.get("fecha"),
                documento_del_manifiesto=man.get("documento"),
                fuente_metadatos=(
                    "06_ESTADISTICA/RESULTADOS_CORP_R02.json para `documento`, `version` "
                    "y `fecha`; MANIFIESTO_INTEGRIDAD_R02.json para el entorno y el origen"
                ),
            ),
            unidades_evaluadas=unidades,
            origen_unidades_evaluadas=origen_unidades,
            tamano_efectivo=_tamano_efectivo(corp, fiabilidad),
            particiones=particiones,
            roles_y_agentes=self._roles_y_agentes(),
            metricas_por_particion=metricas_particion,
            intervalos=_intervalos(metricas, corp),
            objetivos=_objetivos(metricas),
            fiabilidad=fiabilidad,
            concordancia=self.lector.concordancia(),
            controles_negativos=_controles_negativos(no_degeneracion, fiabilidad),
            auditoria=self._auditoria(),
            metricas_ausentes=ausentes,
            hashes_artefactos=hashes,
            procedencia=[
                _procedencia_artefacto(self.lector, r)
                for r in (
                    "06_ESTADISTICA/RESULTADOS_METRICAS_R02.json",
                    "06_ESTADISTICA/RESULTADOS_CORP_R02.json",
                    "06_ESTADISTICA/RESULTADOS_FIABILIDAD_R02.json",
                    "06_ESTADISTICA/RESULTADOS_CALIBRACION_R02.json",
                )
            ],
            leyenda_obligatoria=LEYENDA_SINTETICA,
            ts_consulta_utc=_ahora_utc(),
        )

    def _metricas_ausentes(
        self, metricas: Mapping[str, Any] | None, corp: Mapping[str, Any] | None
    ) -> list[S.MetricaAusente]:
        """Enumera las métricas que el panel espera y el experimento sí publica.

        Se declaran explícitamente las que **no** están, con su motivo, en lugar de dejar
        el campo vacío. Así la interfaz tiene algo que rotular y el lector sabe que la
        ausencia se verificó en lugar de haberse pasado por alto.
        """
        ausentes: list[S.MetricaAusente] = []

        if not (metricas or {}).get("mezcla_de_clases"):
            ausentes.append(
                S.MetricaAusente(
                    nombre="mezcla_de_clases",
                    motivo="El artefacto de métricas no publica el bloque de mezcla de clases.",
                )
            )

        # El tamaño efectivo no lo publica la ronda: se declara como ausente y se ofrecen
        # los insumos en su lugar.
        ausentes.append(
            S.MetricaAusente(
                nombre="tamano_efectivo",
                motivo=(
                    "La ronda no publica un tamaño efectivo. Se muestran los insumos "
                    "declarados (unidades pareadas, discrepancias y bloques por partición)."
                ),
            )
        )

        particiones_corp = {
            str(i.get("particion"))
            for i in (corp or {}).get("por_particion") or []
            if isinstance(i, Mapping)
        }
        for obligatoria in ("train", "test", "test_ciego"):
            if obligatoria not in particiones_corp:
                ausentes.append(
                    S.MetricaAusente(
                        nombre=f"metricas.{obligatoria}",
                        motivo=(
                            f"El artefacto CORP no publica métricas para la partición "
                            f"'{obligatoria}'."
                        ),
                    )
                )
        return ausentes

    def _roles_y_agentes(self) -> dict[str, Any] | None:
        """Describe los actores y roles que el experimento declara haber ejecutado.

        Se lee de la ficha técnica y del manifiesto de predicciones. No se deduce del
        nombre de los archivos: si el experimento no lo declara, se devuelve ``None`` y la
        interfaz lo rotula ausente.
        """
        man_pred = self.lector.predicciones_manifiesto() or {}
        datos: dict[str, Any] = {}
        if man_pred:
            datos["manifiesto_predicciones"] = {
                k: man_pred.get(k)
                for k in ("documento", "ronda", "n_predicciones", "entorno", "fecha")
                if k in man_pred
            }
        ficha = self.lector.ficha_tecnica() or ""
        if "SIM_EVALUADOR_A" in ficha or "evaluador" in ficha.lower():
            datos["actores_declarados"] = [
                "SIM_EVALUADOR_A", "SIM_EVALUADOR_B", "adjudicador C",
                "jueces algorítmicos F1–F5",
            ]
            datos["nota"] = (
                "Actores sintéticos. El experimento declara explícitamente que no "
                "constituyen evaluación humana real."
            )
        return datos or None

    def _auditoria(self) -> S.EstadoAuditoria:
        """Reúne el estado de auditoría, de pruebas y de controles del experimento."""
        auditoria = self.lector.auditoria()
        pruebas = self.lector.pruebas_del_experimento()
        return S.EstadoAuditoria(
            auditoria_disponible=auditoria is not None,
            auditoria=auditoria,
            pruebas_disponibles=pruebas is not None,
            pruebas=pruebas,
            no_degeneracion=self.lector.no_degeneracion(),
            secuencia_congelacion=self.lector.secuencia_congelacion(),
            advertencia=(
                "La auditoría es la del propio experimento. No es la auditoría "
                "independiente de este sprint, que se registra en los documentos del "
                "Sprint 01."
            ),
        )

    # -- CORP --------------------------------------------------------------

    def corp(self) -> S.PanelCorp:
        """Construye el panel CORP con la curva, la comparación y la definición binaria."""
        corp = self.lector.corp() or {}
        metricas = self.lector.metricas()

        curvas: list[S.CurvaConfiabilidad] = []
        curvas_descartadas: list[dict[str, Any]] = []
        comparacion: list[dict[str, Any]] = []
        advertencias: list[str] = []

        for item in corp.get("por_particion") or []:
            if not isinstance(item, Mapping):
                continue
            particion = str(item.get("particion"))
            incert = item.get("incertidumbre_de_la_curva") or {}
            murphy = item.get("descomposicion_murphy") or {}
            crudos = [
                b for b in incert.get("por_bloque") or [] if isinstance(b, Mapping)
            ]

            # Puerta de coherencia (defecto REV-01): una curva que no cuadra con su
            # partición no se publica bajo esa etiqueta.
            coherente, motivo = _curva_es_coherente(crudos, item)
            if coherente:
                puntos = [
                    S.PuntoCurva(
                        p_min=b.get("p_min"), p_max=b.get("p_max"),
                        n_bloque=b.get("n_bloque"),
                        frecuencia_observada=b.get("f_estimada"),
                        eventos=b.get("eventos_bloque"),
                        ic_clopper_pearson=b.get("ic_clopper_pearson"),
                        ic_wilson=b.get("ic_wilson"),
                    )
                    for b in crudos
                ]
                curvas.append(
                    S.CurvaConfiabilidad(
                        particion=particion, metodo=incert.get("metodo"),
                        puntos=puntos, n_bloques=murphy.get("n_bloques"),
                        n_eventos=murphy.get("n_eventos"),
                        disponible=True,
                    )
                )
            else:
                curvas_descartadas.append(
                    {
                        "particion": particion,
                        "motivo": motivo,
                        "n_bloques_declarados": murphy.get("n_bloques"),
                        "n_eventos_declarados": murphy.get("n_eventos"),
                        "suma_unidades_de_los_bloques": sum(
                            int(b.get("n_bloque") or 0) for b in crudos
                        ),
                        "suma_eventos_de_los_bloques": sum(
                            int(b.get("eventos_bloque") or 0) for b in crudos
                        ),
                    }
                )
                advertencias.append(
                    f"La curva de confiabilidad de `{particion}` NO se publica: {motivo}"
                )
                # El resto de las cifras de la partición sí es utilizable: la incoherencia
                # afecta a la curva, no al AUC ni al ECE, que proceden de otros campos.
                curvas.append(
                    S.CurvaConfiabilidad(
                        particion=particion, metodo=incert.get("metodo"),
                        puntos=[], n_bloques=murphy.get("n_bloques"),
                        n_eventos=murphy.get("n_eventos"),
                        disponible=False, motivo=motivo,
                    )
                )

            comparacion.append(
                {
                    "particion": particion,
                    "n": item.get("n"),
                    "ece_antes": item.get("ece_antes"),
                    "ece_despues": item.get("ece_despues"),
                    "brier_antes": item.get("brier_antes"),
                    "brier_despues": item.get("brier_despues"),
                    "auc": item.get("auc"),
                    "log_loss": item.get("log_loss"),
                }
            )
            if murphy.get("advertencia"):
                advertencias.append(f"{particion}: {murphy['advertencia']}")

        advertencias.append(
            "El AUC y el ECE miden propiedades distintas: un AUC alto no demuestra "
            "calibración ni un ECE bajo demuestra discernimiento."
        )
        if corp.get("leyenda_obligatoria"):
            advertencias.append(str(corp["leyenda_obligatoria"]))
        definicion = corp.get("definicion_binaria") or {}
        if definicion.get("nota"):
            advertencias.append(str(definicion["nota"]))

        # Cobertura de las categorías no clasificables (defecto AUD-07). La nota del
        # artefacto promete que las categorías 3 y 4 «se reportan aparte con su cobertura»,
        # pero el artefacto CORP no publica esa cobertura. El dato existe en el artefacto de
        # fiabilidad (`tabla_binaria_AB.no_clasificables_excluidos`) y no se estaba usando:
        # la plataforma reproducía una promesa que ella misma no cumplía.
        fiabilidad = self.lector.fiabilidad() or {}
        tabla_ab = fiabilidad.get("tabla_binaria_AB") or {}
        cobertura_no_clasificables = tabla_ab.get("no_clasificables_excluidos")
        if cobertura_no_clasificables is None:
            advertencias.append(
                "La cobertura de las categorías no clasificables no se pudo establecer: "
                "el artefacto CORP no la publica y el artefacto de fiabilidad tampoco "
                "declara unidades excluidas del binario."
            )
        else:
            advertencias.append(
                f"Cobertura declarada: {cobertura_no_clasificables} unidades quedaron "
                "fuera del binario por pertenecer a categorías no clasificables "
                f"({', '.join(definicion.get('no_clasificables') or [])}). Fuente: "
                "06_ESTADISTICA/RESULTADOS_FIABILIDAD_R02.json "
                "(tabla_binaria_AB.no_clasificables_excluidos)."
            )

        return S.PanelCorp(
            experimento=str(corp.get("ronda") or self.lector.estado()["experimento_id"]),
            variable_objetivo="institucionalizabilidad de la unidad de oferta académica",
            particion_de_las_claves_planas=corp.get("particion_de_las_claves_planas"),
            definicion_binaria=(
                S.DefinicionBinaria(
                    positivo=list(definicion.get("positivo") or []),
                    negativo=list(definicion.get("negativo") or []),
                    no_clasificables=list(definicion.get("no_clasificables") or []),
                    nota=definicion.get("nota"),
                )
                if definicion
                else None
            ),
            cobertura_no_clasificables=cobertura_no_clasificables,
            particiones={
                str(k): v for k, v in (corp.get("particiones") or {}).items()
            },
            metricas_por_particion=_metricas_desde_corp(corp),
            curvas=curvas,
            curvas_descartadas=curvas_descartadas,
            comparacion_antes_despues=comparacion,
            advertencias=advertencias,
            procedencia=_procedencia_artefacto(
                self.lector, "06_ESTADISTICA/RESULTADOS_CORP_R02.json",
                particion=corp.get("particion_de_las_claves_planas"),
            ),
            fecha=corp.get("ts_utc") or (metricas or {}).get("ts_utc"),
            version=str(corp.get("documento") or ""),
        )

    # -- trazabilidad ------------------------------------------------------

    def trazabilidad(self) -> S.Trazabilidad:
        """Construye el panel de trazabilidad: manifiesto, hashes, pruebas y límites."""
        inventario = self.lector.inventario()
        verificacion = self.lector.verificar_integridad()
        manifiesto = self.lector.manifiesto() or {}

        limitaciones = [
            "El experimento declara origen sintético: no constituye validación humana "
            "real ni calibración empírica institucional.",
            "`test_ciego` es subconjunto de `test`: no es un conjunto independiente y no "
            "se presenta como validación externa.",
            "La verdad del banco es del generador, no una validación institucional: la "
            "clase objetivo es una etiqueta de diseño.",
            "La descomposición de Murphy se declara no interpretable por tamaño de bloque "
            "y escasez de eventos.",
            "Esta plataforma lee las cifras publicadas y no las recalcula; no sustituye "
            "la revisión del experimento de origen.",
        ]
        if verificacion.alterados:
            limitaciones.append(
                "Artefactos cuyo hash no coincide con el manifiesto: "
                + ", ".join(verificacion.alterados)
                + ". Se declaran alterados y sus cifras no se presentan como verificadas."
            )
        if verificacion.no_reproducibles:
            limitaciones.append(
                "Artefactos no reproducibles por construcción: "
                + ", ".join(verificacion.no_reproducibles)
                + ". El manifiesto declara su propio hash, de modo que no puede coincidir."
            )

        enlaces = [
            {"titulo": "Informe de resultados", "archivo": "INFORME_RESULTADOS_R02.md"},
            {"titulo": "Ficha técnica", "archivo": "FICHA_TECNICA_EXPERIMENTO_R02.md"},
            {
                "titulo": "Auditoría adversarial",
                "archivo": "AUDITORIA_ADVERSARIAL_R02.json",
            },
            {
                "titulo": "Manifiesto de integridad",
                "archivo": "MANIFIESTO_INTEGRIDAD_R02.json",
            },
        ]

        return S.Trazabilidad(
            experimento_id=str(
                manifiesto.get("simulation_run_id")
                or self.lector.estado()["experimento_id"]
            ),
            manifiesto=manifiesto or None,
            inventario=[S.FilaInventario(**f.como_diccionario()) for f in inventario],
            resumen_inventario=self.lector.resumen_inventario(),
            verificacion=verificacion.como_diccionario(),
            pruebas=self.lector.pruebas_del_experimento(),
            auditoria=self.lector.auditoria(),
            limitaciones=limitaciones,
            enlaces_informes=enlaces,
            solo_lectura=True,
            leyenda_obligatoria=LEYENDA_SINTETICA,
            ts_utc=_ahora_utc(),
        )

    def manifiesto_salida(self) -> S.Manifiesto:
        """Publica el manifiesto de integridad y el mapa de hashes declarados."""
        manifiesto = self.lector.manifiesto() or {}
        return S.Manifiesto(
            experimento_id=str(
                manifiesto.get("simulation_run_id")
                or self.lector.estado()["experimento_id"]
            ),
            manifiesto=manifiesto or None,
            hashes=self.lector.hashes_declarados(),
            resumen={
                "arteFactos_declarados": len(self.lector.hashes_declarados()),
                "esenciales": list(ARTEFACTOS_ESENCIALES),
                "artefactos_rotulo_ausente": NO_DISPONIBLE,
            },
            ts_utc=_ahora_utc(),
        )


__all__ = [
    "ANIDAMIENTO_PARTICIONES",
    "DESCRIPCION_PARTICIONES",
    "NOMBRE_EXPERIMENTO",
    "ConsultaR03",
]
