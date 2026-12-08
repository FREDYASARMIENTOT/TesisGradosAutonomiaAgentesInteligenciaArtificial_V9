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

DATOS PERSONALES EN LA SALIDA — declaración obligatoria
-------------------------------------------------------

**El archivo de salida CONTIENE datos personales.** Las columnas ``Doc.Profesor``
y ``Nombre Profesor`` de la fuente se copian íntegras, porque el requisito exige
conservar los registros y los valores originales. Medido sobre las dos
exportaciones reales:

* ``OFERTA_2026_1S_R05_TRAZABILIDAD.xlsx``: 16.112 celdas con documento y 16.112
  con nombre.
* ``OFERTA_2026_1E_R05_TRAZABILIDAD.xlsx``: 5.192 y 5.192.

**Una versión anterior de este docstring afirmaba que «ningún nombre ni documento
de docente llega al archivo de salida». Era falso**, y la auditoría adversarial de
la implementación lo refutó con evidencia. La afirmación se retira en lugar de
matizarse, porque una garantía de privacidad declarada y no cumplida es peor que
su ausencia: induce a confiar en un control que no existe.

**Por qué se conservan y no se seudonimizan.** El entregable es una copia de
trabajo para el investigador, y su requisito expreso es conservar los valores
originales: seudonimizar las columnas rompería la correspondencia con la fuente y
haría el archivo inútil para su propósito. La protección no se aplica
transformando el archivo, sino **impidiendo su publicación**:

1. El archivo **no se versiona**: ``.gitignore`` lo excluye por patrón.
2. Vive en una carpeta local documentada como material con datos personales.
3. La no publicación es **verificable**, no declarada: ``verificar_no_publicado``
   comprueba que Git no lo rastrea y lo informa como puerta.
4. Los artefactos derivados —manifiestos, inventarios, eventos, informes— **sí
   están libres de datos personales**: la seudonimización se aplica a todo lo que
   sale del archivo, y solo el archivo los conserva.
"""

from __future__ import annotations

import json
import subprocess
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

    # Verificación de privacidad del entregable. El archivo CONSERVA las columnas
    # personales porque el requisito exige conservar los valores originales; la
    # protección consiste en impedir su publicación, y eso se comprueba.
    privacidad = contar_datos_personales(destino)
    no_publicado = verificar_no_publicado(destino)
    manifiesto["privacidad"] = {
        "contiene_datos_personales": privacidad["contiene_datos_personales"],
        "columnas_con_datos_personales": privacidad["columnas_con_datos_personales"],
        "celdas_con_datos_personales": privacidad["total_celdas"],
        "celdas_por_columna": privacidad["celdas_por_columna"],
        "filas_medidas": privacidad["filas_medidas"],
        "declaracion": (
            "El archivo exportado contiene datos personales de la fuente porque el "
            "requisito exige conservar los registros y valores originales. La "
            "protección no es transformar el archivo, sino impedir su publicación."
        ),
        "no_publicado": no_publicado,
        "veredicto": no_publicado["veredicto"],
    }
    manifiesto["artefactos_derivados_sin_datos_personales"] = True
    manifiesto["nota_privacidad"] = (
        "Los artefactos derivados —este manifiesto, los eventos, los inventarios y "
        "los informes— están libres de datos personales y sí son versionables. Solo "
        "el archivo Excel los conserva."
    )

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


def verificar_no_publicado(archivo: str | Path) -> dict[str, Any]:
    """Comprueba que un archivo con datos personales NO está versionado en Git.

    **Por qué es una puerta y no una declaración.** El entregable contiene las
    columnas ``Doc.Profesor`` y ``Nombre Profesor`` de la fuente, porque el
    requisito exige conservar los valores originales. La protección no puede venir
    de transformar el archivo —eso rompería su propósito— sino de **impedir su
    publicación**, y eso se comprueba:

    1. ``git check-ignore``: el archivo está cubierto por una regla de exclusión.
    2. ``git ls-files --error-unmatch``: Git no lo rastrea.

    Si cualquiera de las dos falla, el archivo con datos personales podría llegar
    a un repositorio remoto, y la puerta lo declara.
    """
    ruta = Path(archivo).resolve()
    if not ruta.exists():
        return {
            "archivo": ruta.name,
            "existe": False,
            "ignorado_por_git": False,
            "rastreado_por_git": False,
            "veredicto": "NO_DISPONIBLE",
            "motivo": "El archivo no existe en disco.",
        }

    def _git(*args: str) -> tuple[int, str]:
        try:
            proceso = subprocess.run(
                ["git", *args],
                cwd=str(ruta.parent),
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
            return proceso.returncode, (proceso.stdout or proceso.stderr).strip()
        except (OSError, subprocess.SubprocessError) as exc:
            return -1, f"{type(exc).__name__}: {exc}"

    codigo_ignore, salida_ignore = _git("check-ignore", "-v", str(ruta))
    ignorado = codigo_ignore == 0
    codigo_rastreo, _ = _git("ls-files", "--error-unmatch", str(ruta))
    rastreado = codigo_rastreo == 0

    seguro = ignorado and not rastreado
    return {
        "archivo": ruta.name,
        "existe": True,
        "ignorado_por_git": ignorado,
        "regla_de_exclusion": salida_ignore if ignorado else None,
        "rastreado_por_git": rastreado,
        "veredicto": "PASA" if seguro else "NO_CUMPLE",
        "motivo": (
            "El archivo con datos personales está excluido del control de versiones "
            "y Git no lo rastrea: no puede publicarse."
            if seguro
            else "RIESGO: el archivo con datos personales podría publicarse. "
            + ("" if ignorado else "No está cubierto por ninguna regla de exclusión. ")
            + ("Git lo tiene registrado en el índice." if rastreado else "")
        ),
    }


def contar_datos_personales(archivo: str | Path) -> dict[str, Any]:
    """Cuenta las celdas con datos personales en un archivo exportado.

    La cifra se **mide** sobre el archivo real en lugar de declararse: una
    garantía de privacidad que no se comprueba no es una garantía. La medición
    cubre todas las filas, no una muestra.
    """
    import openpyxl

    ruta = Path(archivo)
    libro = openpyxl.load_workbook(ruta, read_only=True, data_only=True)
    try:
        hoja = libro[libro.sheetnames[0]]
        encabezados = [
            hoja.cell(row=2, column=c).value for c in range(1, hoja.max_column + 1)
        ]
        indices: dict[str, int] = {}
        for nombre in ("Doc.Profesor", "Nombre Profesor"):
            if nombre in encabezados:
                indices[nombre] = encabezados.index(nombre)
        conteo = {nombre: 0 for nombre in indices}
        for fila in hoja.iter_rows(min_row=3, values_only=True):
            for nombre, idx in indices.items():
                if idx < len(fila) and fila[idx] not in (None, ""):
                    conteo[nombre] += 1
        total = sum(conteo.values())
        # Las dos columnas personales describen a la misma persona en la misma
        # fila: el total de celdas es el doble del número de filas con docente.
        # Se declaran las tres cifras para que la lectura no induzca a error.
        filas_con_datos = max(conteo.values()) if conteo else 0
        return {
            "archivo": ruta.name,
            "columnas_con_datos_personales": sorted(indices),
            "celdas_por_columna": conteo,
            "total_celdas": total,
            "filas_con_datos_personales": filas_con_datos,
            "contiene_datos_personales": total > 0,
            "filas_medidas": hoja.max_row - 2,
            "nota": (
                "`total_celdas` suma las dos columnas personales, que describen a "
                "la misma persona en cada fila: es aproximadamente el doble de "
                "`filas_con_datos_personales`."
            ),
        }
    finally:
        libro.close()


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

