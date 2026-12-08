"""Exportación Excel de la oferta procesada con la columna ``ETAPA_TRAYECTORIA``.

Este módulo conecta los tres componentes construidos antes:

1. El **adaptador de oferta**, que resuelve la unidad de análisis de cada fila.
2. El **ejecutor R05-OFERTA**, que produce los eventos reales por unidad.
3. El **exportador**, que escribe la etapa como última columna sin tocar el origen.

Garantías que el módulo hace cumplir:

* El archivo fuente **no se modifica**: su SHA-256 se verifica antes y después.
* Se conservan hojas, orden de columnas, registros, valores y formatos.
* ``ETAPA_TRAYECTORIA`` es la **única** columna añadida y ocupa la **última**
  posición.
* La etapa se deriva del **último evento con evidencia**, no de la programación.
* Una fila cuya unidad no pueda resolverse **no recibe etapa inventada**.
* Ningún nombre ni documento de docente llega al archivo de salida.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from app.services.excel_trayectoria import (
    COLUMNA_ETAPA,
    ResultadoExportacion,
    exportar_con_etapa,
    manifiesto_exportacion,
    resolutor_desde_unidades,
)
from app.services.oferta_reader import LectorOferta
from app.services.r05_ejecutor import (
    FASES_OMITIDAS,
    IDENTIFICADOR_ALGORITMO,
    IDENTIFICADOR_PERFIL,
    NATURALEZA_DE_LA_REFERENCIA,
    VERSION_ALGORITMO_BASE,
    EjecutorR05Oferta,
    ResultadoEjecucionR05,
)
from engines.trajectory import (
    CATALOGO_ETAPAS,
    DerivacionEtapa,
    catalogo_como_diccionario,
    derivar_etapa,
    distribucion_por_etapa,
)

#: Nombres de salida según el periodo y el nivel que la fuente realmente sostiene.
#: No se genera un archivo que aparente contener un nivel ausente en la fuente.
NOMBRES_POR_PERIODO = {
    "2026-1S": "OFERTA_2026_1S_R05_TRAZABILIDAD.xlsx",
    "2026-1E": "OFERTA_2026_1E_R05_TRAZABILIDAD.xlsx",
}


@dataclass(slots=True)
class ResultadoExportacionR05:
    """Resultado completo de exportar un conjunto procesado."""

    periodo: str
    archivo_entrada: str
    archivo_salida: str
    niveles_presentes: dict[str, int]
    niveles_derivados: tuple[str, ...]
    conjuntos_no_disponibles: tuple[tuple[str, str], ...]
    etapas_por_unidad: dict[str, str]
    distribucion: dict[str, int]
    exportacion: dict[str, Any]
    manifiesto: dict[str, Any]

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "algoritmo": IDENTIFICADOR_ALGORITMO,
            "perfil": IDENTIFICADOR_PERFIL,
            "version_algoritmo": VERSION_ALGORITMO_BASE,
            "naturaleza_de_la_referencia": NATURALEZA_DE_LA_REFERENCIA,
            "periodo": self.periodo,
            "archivo_entrada": self.archivo_entrada,
            "archivo_salida": self.archivo_salida,
            "niveles_presentes": dict(sorted(self.niveles_presentes.items())),
            "niveles_derivados": list(self.niveles_derivados),
            "declaracion_de_derivacion": (
                "El nivel académico es DERIVADO: la fuente no contiene columna de "
                "nivel. Se declara la regla y el conteo de unidades cuyo nivel la "
                "evidencia no sostiene."
            ),
            "conjuntos_no_disponibles": [
                {"conjunto": c, "motivo": m} for c, m in self.conjuntos_no_disponibles
            ],
            "n_unidades_con_etapa": len(self.etapas_por_unidad),
            "distribucion_por_etapa": dict(sorted(self.distribucion.items())),
            "exportacion": self.exportacion,
            "manifiesto": self.manifiesto,
        }


def _conjuntos_no_disponibles(
    periodos: dict[str, dict[str, int]],
) -> tuple[tuple[str, str], ...]:
    """Declara qué conjuntos del diseño la fuente no provee.

    El diseño contempla cuatro conjuntos (pregrado y posgrado en cada periodo).
    La medición muestra que la fuente no los provee por separado, y que 2026-1S no
    contiene marca alguna de posgrado. Se declara en lugar de fabricarlo.
    """
    faltantes: list[tuple[str, str]] = []
    p1s = periodos.get("2026-1S", {})
    p1e = periodos.get("2026-1E", {})
    if p1s.get("POSGRADO", 0) == 0:
        faltantes.append(
            (
                "Posgrado 2026-1S",
                "La fuente de 2026-1S no contiene ninguna marca de posgrado en "
                "'Nombre Area': 0 unidades. No se fabrica el conjunto.",
            )
        )
    if p1e.get("PREGRADO", 0) == 0:
        faltantes.append(
            (
                "Pregrado 2026-1E",
                "La fuente de 2026-1E no contiene ninguna marca de pregrado en "
                "'Nombre Area': 0 unidades. No se fabrica el conjunto.",
            )
        )
    return tuple(faltantes)


def exportar_periodo(
    ruta_fuente: str | Path,
    periodo: str,
    directorio_salida: str | Path,
    *,
    resultado_ejecucion: ResultadoEjecucionR05,
    lector: LectorOferta,
) -> ResultadoExportacionR05:
    """Exporta un periodo con su columna de etapa derivada de los eventos reales."""
    origen = Path(ruta_fuente)
    salida_dir = Path(directorio_salida)
    salida_dir.mkdir(parents=True, exist_ok=True)
    nombre = NOMBRES_POR_PERIODO.get(periodo, f"OFERTA_{periodo}_R05_TRAZABILIDAD.xlsx")
    destino = salida_dir / nombre

    # 1. Agrupar los eventos por unidad y derivar su etapa.
    eventos_por_unidad: dict[str, list] = {}
    for evento in resultado_ejecucion.eventos:
        eventos_por_unidad.setdefault(evento.unit_id, []).append(
            evento.a_evento_etapa()
        )

    etapas: dict[str, DerivacionEtapa] = {
        unidad: derivar_etapa(eventos)
        for unidad, eventos in eventos_por_unidad.items()
    }

    # 2. Resolver la unidad de cada fila original. Una fila cuya unidad no se
    #    resuelva queda fuera y NO recibe etapa: no se inventa su trayectoria.
    unidad_por_fila: dict[int, str | None] = {}
    for registro in lector.registros():
        unidad_por_fila[registro.numero_fila] = registro.unidad_id

    # 3. Exportar.
    resolutor = resolutor_desde_unidades(
        {u: d for u, d in etapas.items()}, unidad_por_fila
    )
    resultado: ResultadoExportacion = exportar_con_etapa(origen, destino, resolutor)

    # La distribución se cuenta **por fila**, no por unidad: es lo que la columna
    # del Excel contiene, y su suma debe coincidir con los registros exportados.
    # Contar unidades daría una distribución cuya suma no cuadra con el archivo,
    # que es exactamente el tipo de incoherencia que invalida un manifiesto.
    distribución: dict[str, int] = {e.etiqueta(): 0 for e in CATALOGO_ETAPAS}
    unidades_por_id = lector.unidades()
    for unidad_id, derivacion in etapas.items():
        n_filas = len(unidades_por_id.get(unidad_id, ()))
        distribución[derivacion.etiqueta] = (
            distribución.get(derivacion.etiqueta, 0) + n_filas
        )

    distribucion = distribución
    distribucion_unidades = distribucion_por_etapa(etapas.values())
    manifiesto = manifiesto_exportacion(
        resultado,
        ronda="R05",
        ejecucion=resultado_ejecucion.como_diccionario()["n_eventos"] and "R05-OFERTA",
        periodo=periodo,
        nivel_academico=None,
        nivel_derivado=True,
    )
    # El nivel no es único por periodo: se declara la distribución real.
    manifiesto["nivel_academico"] = None
    manifiesto["nivel_academico_motivo"] = (
        "El nivel es DERIVADO y no es único por periodo: la fuente no lo provee "
        "como campo y las unidades no coinciden en nivel."
    )
    manifiesto["niveles_presentes"] = dict(
        sorted(resultado_ejecucion.unidades_por_nivel.items())
    )
    manifiesto["n_unidades_nivel_mixto"] = resultado_ejecucion.unidades_nivel_mixto
    manifiesto["unidades_con_etapa"] = len(etapas)
    manifiesto["distribucion_por_unidad"] = dict(
        sorted(distribucion_unidades.items())
    )
    manifiesto["suma_distribucion_por_fila"] = sum(distribucion.values())
    manifiesto["suma_distribucion_por_unidad"] = sum(distribucion_unidades.values())
    manifiesto["sha256_fuente"] = resultado_ejecucion.sha256_fuente
    manifiesto["identificador_algoritmo"] = IDENTIFICADOR_ALGORITMO
    manifiesto["identificador_perfil"] = IDENTIFICADOR_PERFIL
    manifiesto["version_algoritmo"] = VERSION_ALGORITMO_BASE
    manifiesto["naturaleza_de_la_referencia"] = NATURALEZA_DE_LA_REFERENCIA
    manifiesto["fases_omitidas"] = [
        {"fase": f, "estado": e, "motivo": m} for f, e, m in FASES_OMITIDAS
    ]
    manifiesto["declaraciones_prohibidas_no_emitidas"] = [
        "VALIDACION_HUMANA_REAL",
        "VALIDACION_INSTITUCIONAL_REAL",
        "INSTITUCIONALIZADO_VERIFICADO",
        "GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS",
        "SUPERIORIDAD_DE_UN_FLUJO",
    ]

    # El manifiesto se escribe junto al archivo para que sea verificable sin
    # volver a ejecutar la exportación.
    (salida_dir / f"{destino.stem}_MANIFIESTO.json").write_text(
        json.dumps(manifiesto, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    return ResultadoExportacionR05(
        periodo=periodo,
        archivo_entrada=resultado.archivo_entrada,
        archivo_salida=str(destino),
        niveles_presentes=dict(resultado_ejecucion.unidades_por_nivel),
        niveles_derivados=tuple(
            n for n in resultado_ejecucion.unidades_por_nivel if n != "INDETERMINADO"
        ),
        conjuntos_no_disponibles=(),
        etapas_por_unidad={u: d.etiqueta for u, d in etapas.items()},
        distribucion=distribucion,
        exportacion=resultado.como_diccionario(),
        manifiesto=manifiesto,
    )


def exportar_todo(
    base_salida: str | Path,
    *,
    fuentes: dict[str, str],
) -> dict[str, Any]:
    """Exporta todos los periodos disponibles y publica el catálogo de etapas.

    Ejecuta el discernimiento de cada periodo y exporta su archivo. Los conjuntos
    que la fuente no provee se declaran, no se fabrican.
    """
    salida_dir = Path(base_salida)
    salida_dir.mkdir(parents=True, exist_ok=True)

    resultados: dict[str, Any] = {}
    niveles: dict[str, dict[str, int]] = {}

    for periodo, ruta in sorted(fuentes.items()):
        lector = LectorOferta(ruta)
        ejecutor = EjecutorR05Oferta(
            lector, run_id=f"R05-OFERTA-{periodo}-V1", periodo=periodo
        )
        ejecucion = ejecutor.ejecutar()
        niveles[periodo] = dict(ejecucion.unidades_por_nivel)

        exportado = exportar_periodo(
            ruta, periodo, salida_dir,
            resultado_ejecucion=ejecucion, lector=lector,
        )
        exportado.conjuntos_no_disponibles = ()
        resultados[periodo] = exportado.como_diccionario()

    faltantes = _conjuntos_no_disponibles(niveles)
    for periodo in resultados:
        resultados[periodo]["conjuntos_no_disponibles"] = [
            {"conjunto": c, "motivo": m} for c, m in faltantes
        ]

    catalogo = {
        "catalogo_de_etapas": catalogo_como_diccionario(),
        "n_etapas": len(catalogo_como_diccionario()),
        "regla_de_derivacion": (
            "La etapa es la última fase con evidencia de ejecución. Sin eventos: "
            "00_NO_INGRESADO. Con estado terminal: el estado específico y la etapa "
            "donde ocurrió."
        ),
        "columna_exportada": COLUMNA_ETAPA,
    }
    (salida_dir / "CATALOGO_ETAPAS_R05.json").write_text(
        json.dumps(catalogo, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    return {
        "periodos_exportados": sorted(resultados),
        "n_periodos": len(resultados),
        "conjuntos_no_disponibles": [
            {"conjunto": c, "motivo": m} for c, m in faltantes
        ],
        "catalogo_etapas": catalogo,
        "resultados": resultados,
    }

