"""Utilidades compartidas por las pruebas del núcleo de discernimiento.

Construye artefactos genéricos: ningún dato de este módulo pertenece al caso
académico. Es deliberado: si las pruebas necesitaran entidades del dominio para
funcionar, el núcleo no sería independiente y la prueba de independencia
estaría midiendo otra cosa.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

from engines.discernment.contratos import (
    ContenidoGenerico,
    Evidencia,
    UnidadAnalisis,
)
from engines.discernment.evidencias import Enunciado


def contenido(
    contenido_id: str = "C-1",
    *,
    fuente_id: str = "F-1",
    campos: Mapping[str, Any] | None = None,
    localizador: str = "hoja1!A1",
) -> ContenidoGenerico:
    """Contenido genérico de prueba."""
    return ContenidoGenerico(
        contenido_id=contenido_id,
        fuente_id=fuente_id,
        campos=dict(campos or {}),
        hash_contenido="h-" + contenido_id,
        tipo_contenido="documento",
        localizador=localizador,
    )


def unidad(
    unidad_id: str = "U-1",
    *,
    clave: Sequence[str] = ("alfa", "beta"),
    contenidos: Sequence[ContenidoGenerico] = (),
    tipo: str = "entidad_generica",
) -> UnidadAnalisis:
    """Unidad de análisis genérica de prueba."""
    return UnidadAnalisis(
        unidad_id=unidad_id,
        clave=tuple(clave),
        tipo=tipo,
        contenidos=tuple(contenidos),
    )


def enunciado(
    enunciado_id: str = "E-1",
    *,
    campo: str = "campo_a",
    valor_esperado: Any = "esperado",
    operador: str = "igual",
    obligatorio: bool = True,
    peso: float = 1.0,
) -> Enunciado:
    """Enunciado verificable genérico de prueba."""
    return Enunciado(
        enunciado_id=enunciado_id,
        descripcion=f"El campo {campo} debe satisfacer {operador} {valor_esperado!r}",
        campo=campo,
        valor_esperado=valor_esperado,
        operador=operador,
        obligatorio=obligatorio,
        peso=peso,
    )


def evidencia_favorable(
    evidencia_id: str = "EV-F",
    *,
    unidad_id: str = "U-1",
    enunciado_texto: str = "enunciado de prueba",
    valor: Any = "esperado",
    valor_esperado: Any = "esperado",
    peso: float = 1.0,
    fuente_id: str = "F-1",
    contenido_id: str = "C-1",
) -> Evidencia:
    """Evidencia favorable de prueba."""
    return Evidencia(
        evidencia_id=evidencia_id,
        unidad_id=unidad_id,
        enunciado=enunciado_texto,
        categoria="FAVORABLE",
        valor=valor,
        valor_esperado=valor_esperado,
        fuente_id=fuente_id,
        contenido_id=contenido_id,
        localizador="hoja1!A1",
        peso=peso,
    )


def evidencia_negativa(
    evidencia_id: str = "EV-N",
    *,
    unidad_id: str = "U-1",
    enunciado_texto: str = "enunciado de prueba",
    valor: Any = "contrario",
    valor_esperado: Any = "esperado",
    peso: float = 1.0,
    fuente_id: str = "F-2",
    contenido_id: str = "C-2",
) -> Evidencia:
    """Evidencia negativa de prueba: la fuente afirma algo contrario."""
    return Evidencia(
        evidencia_id=evidencia_id,
        unidad_id=unidad_id,
        enunciado=enunciado_texto,
        categoria="NEGATIVA",
        valor=valor,
        valor_esperado=valor_esperado,
        fuente_id=fuente_id,
        contenido_id=contenido_id,
        localizador="hoja1!B2",
        peso=peso,
    )


def evidencia_ausente(
    evidencia_id: str = "EV-A",
    *,
    unidad_id: str = "U-1",
    enunciado_texto: str = "enunciado de prueba",
    motivo: str = "La fuente no informa el campo requerido.",
    peso: float = 1.0,
    fuente_id: str = "F-1",
    contenido_id: str = "C-1",
) -> Evidencia:
    """Evidencia ausente de prueba: la fuente no informa el campo."""
    return Evidencia(
        evidencia_id=evidencia_id,
        unidad_id=unidad_id,
        enunciado=enunciado_texto,
        categoria="AUSENTE",
        valor=None,
        valor_esperado="esperado",
        fuente_id=fuente_id,
        contenido_id=contenido_id,
        localizador="hoja1!A1",
        motivo_ausencia=motivo,
        peso=peso,
    )


def perfil_valido(**sobrescribir: Any) -> dict[str, Any]:
    """Perfil de dominio completo y genérico, listo para usar o mutilar.

    Ninguno de sus elementos nombra el caso académico: es un perfil de un
    dominio inventado, y con él debe bastar para ejecutar el núcleo.
    """
    base: dict[str, Any] = {
        "perfil_id": "PERFIL_GENERICO_PRUEBA",
        "version": "1.0.0",
        "dominio_institucional": "dominio_generico_de_prueba",
        "tipo_contenido": "documento_tabular",
        "unidad_analisis": {
            "unidad_id": "entidad_generica",
            "componentes_clave": ["componente_uno", "componente_dos"],
            "tipo": "entidad_generica",
        },
        "fuentes_autorizadas": ["FUENTE_GENERICA_A"],
        "taxonomia": ["CATEGORIA_UNO", "CATEGORIA_DOS"],
        "tipos_evidencia": ["DOCUMENTAL", "OBSERVACIONAL"],
        "reglas": [],
        "rubricas": [],
        "categorias_discernimiento": ["SOSTENIDO", "EVIDENCIA_INSUFICIENTE"],
        "criterios_incertidumbre": {"metodo": "banda"},
        "umbrales": {"suficiencia_alta": 0.75},
        "politica_adjudicacion": {"por": "revision_humana"},
        "workflows": [],
        "requisitos_trazabilidad": ["fuente", "unidad", "evidencia"],
        "correspondencia_campos": {"campo_origen": "campo_a"},
    }
    base.update(sobrescribir)
    return base
