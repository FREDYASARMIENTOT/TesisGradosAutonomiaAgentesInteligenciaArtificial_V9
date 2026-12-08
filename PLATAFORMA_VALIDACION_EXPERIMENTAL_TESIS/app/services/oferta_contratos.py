"""Contratos del adaptador de oferta académica.

Este módulo pertenece al **perfil de dominio**, no al núcleo. Aquí SÍ viven los
nombres del esquema académico: el núcleo de discernimiento no los conoce.

Disciplina de datos que este módulo hace cumplir:

* Toda cifra procede de una lectura medida, no de una suposición.
* Un campo que la fuente no informa se declara ``None`` con su motivo. Nunca un
  cero silencioso: un cero donde no hay dato es una afirmación falsa.
* El nivel académico **derivado** se marca como derivado en todo artefacto.
* La ausencia de docente se representa con un token distinto de cualquier
  seudónimo, de modo que jamás se confunda una ausencia con una identidad.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

# ---------------------------------------------------------------------------
# Constantes del esquema real de la fuente
# ---------------------------------------------------------------------------

#: Fila que contiene los encabezados efectivos (la fila 1 contiene el título).
FILA_ENCABEZADO = 2

#: Fila en la que comienzan los datos.
PRIMERA_FILA_DATOS = 3

#: Nombre de la única hoja observada en las fuentes inspeccionadas.
HOJA_ESPERADA = "Sheet1"

#: Número de columnas del esquema real.
N_COLUMNAS = 28

#: Índices de columna verificados sobre las fuentes reales de 2026-1S y 2026-1E.
COL = {
    "periodo": 0,
    "nombre_departamento": 1,
    "sin_encabezado_2": 2,
    "nombre_area": 3,
    "id_asignatura": 4,
    "nombre_asignatura": 5,
    "creditos": 6,
    "sin_encabezado_7": 7,
    "id_actividad": 8,
    "actividad": 9,
    "grupo": 10,
    "descripcion_grupo": 11,
    "capacidad": 12,
    "turno": 13,
    "idioma": 14,
    "activo": 15,
    "fecha_ini": 16,
    "fecha_fin": 17,
    "dia": 18,
    "hora_ini": 19,
    "hora_fin": 20,
    "doc_profesor": 21,
    "nombre_profesor": 22,
    "principal": 23,
    "sede": 24,
    "edificio": 25,
    "salon": 26,
    "inscritos": 27,
}

#: Columnas que el diccionario de datos declaró sin encabezado resoluble.
#: No se les asigna significado: se declaran y se conservan.
COLUMNAS_SIN_ENCABEZADO = ("sin_encabezado_2", "sin_encabezado_7")

#: Índice de la columna que la fuente usa para el pie de impresión.
#: Medido sobre las fuentes reales: la fila de pie de impresión escribe el texto
#: «Fecha y hora de impresión - » en esta columna, que es la misma que aparece
#: sin encabezado resoluble en la fila 2. Esto explica las discrepancias de
#: conteo documentadas entre rondas (31.945 frente a 31.944 filas; 4.275 frente
#: a 4.274 unidades): quien no excluye esta fila cuenta un registro de más.
COLUMNA_PIE_IMPRESION = 2

#: Marca textual que identifica la fila de pie de impresión.
MARCA_PIE_IMPRESION = "fecha y hora de impresi"

#: Token de ausencia de docente. Es deliberadamente distinto de cualquier
#: seudónimo HMAC, de modo que una ausencia nunca se lea como identidad.
TOKEN_DOCENTE_AUSENTE = "DOC_SIN_ASIGNAR"

#: Marca de nivel académico cuando la fuente no la provee como campo propio.
NIVEL_DERIVADO = "DERIVADO"

#: Niveles posibles.
NIVEL_PREGRADO = "PREGRADO"
NIVEL_POSGRADO = "POSGRADO"
NIVEL_INDETERMINADO = "INDETERMINADO"

#: Nivel de una unidad cuyas filas no coinciden en nivel.
#:
#: Medido sobre las fuentes reales: 3 unidades en 2026-1S y 8 en 2026-1E reciben
#: dos niveles distintos entre sus filas (p. ej. ``79810001::1`` tiene filas
#: POSGRADO y filas INDETERMINADO). El nivel se resuelve **a nivel de unidad**:
#: una unidad con niveles discrepantes se declara NIVEL_MIXTO y se **excluye** de
#: toda partición por nivel, porque asignarle uno de los dos rompería la
#: coherencia de la partición y haría que la misma unidad figurara en dos.
NIVEL_MIXTO = "NIVEL_MIXTO"



class ErrorDeFuente(Exception):
    """La fuente no satisface el contrato del adaptador."""


class FuenteNoDisponible(Exception):
    """La fuente declarada no existe físicamente."""


# ---------------------------------------------------------------------------
# Perfil de dominio (lo que el núcleo recibe sin conocer el esquema académico)
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class DefinicionNivel:
    """Regla de derivación del nivel académico a partir de evidencia observable.

    La regla es explícita y auditable: se declara qué marcas textuales
    evidencian cada nivel. No se infiere el nivel por conveniencia.
    """

    nivel: str
    marcas: tuple[str, ...]
    justificacion: str

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "nivel": self.nivel,
            "marcas": list(self.marcas),
            "justificacion": self.justificacion,
        }


@dataclass(frozen=True, slots=True)
class PerfilOferta:
    """Perfil del caso de estudio de oferta académica.

    Contiene TODO lo específico del dominio. El núcleo general no lo necesita.
    """

    identificador: str
    version: str
    unidad_de_analisis: str
    claves_unidad: tuple[str, ...]
    definiciones_nivel: tuple[DefinicionNivel, ...]
    columnas_texto: tuple[str, ...]
    columnas_numericas: tuple[str, ...]
    columnas_personales: tuple[str, ...]

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "identificador": self.identificador,
            "version": self.version,
            "unidad_de_analisis": self.unidad_de_analisis,
            "claves_unidad": list(self.claves_unidad),
            "definiciones_nivel": [d.como_diccionario() for d in self.definiciones_nivel],
            "columnas_texto": list(self.columnas_texto),
            "columnas_numericas": list(self.columnas_numericas),
            "columnas_personales": list(self.columnas_personales),
        }


#: Perfil verificado contra las fuentes reales de 2026-1S y 2026-1E.
#:
#: Las marcas de nivel se midieron, no se supusieron: en 2026-1S aparecen
#: únicamente marcas de PREGRADO (293) y ninguna de posgrado; en 2026-1E
#: aparecen ESPECIALIZAC (4054), MAESTR (2398) y DOCTORAD (222).
PERFIL_OFERTA = PerfilOferta(
    identificador="R05_OFERTA_ACADEMICA",
    version="1.0.0",
    unidad_de_analisis="(Id. Asignatura, Grupo)",
    claves_unidad=("id_asignatura", "grupo"),
    definiciones_nivel=(
        DefinicionNivel(
            nivel=NIVEL_POSGRADO,
            marcas=("ESPECIALIZAC", "MAESTR", "DOCTORAD"),
            justificacion=(
                "Nombre Area declara explícitamente especialización, maestría o "
                "doctorado, que son niveles de posgrado."
            ),
        ),
        DefinicionNivel(
            nivel=NIVEL_PREGRADO,
            marcas=("PREGRADO",),
            justificacion="Nombre Area declara explícitamente pregrado.",
        ),
    ),
    columnas_texto=(
        "periodo",
        "nombre_departamento",
        "nombre_area",
        "id_asignatura",
        "nombre_asignatura",
        "id_actividad",
        "actividad",
        "grupo",
        "descripcion_grupo",
        "turno",
        "idioma",
        "activo",
        "fecha_ini",
        "fecha_fin",
        "dia",
        "hora_ini",
        "hora_fin",
        "principal",
        "sede",
        "edificio",
        "salon",
    ),
    columnas_numericas=("creditos", "capacidad", "inscritos"),
    columnas_personales=("doc_profesor", "nombre_profesor"),
)


# ---------------------------------------------------------------------------
# Registro leído de la fuente
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class RegistroOferta:
    """Una fila de la fuente, con sus tipos normalizados y su unidad resuelta.

    ``valores`` conserva los valores **originales** tal como se leyeron, para que
    la exportación pueda reproducirlos sin alteración. Los campos normalizados
    viven aparte y nunca sustituyen al original.
    """

    numero_fila: int
    valores: tuple[Any, ...]
    unidad_id: str | None
    nivel: str
    nivel_derivado: bool
    motivo_nivel: str
    motivo_sin_unidad: str | None = None

    def campo(self, nombre: str) -> Any:
        """Devuelve un campo original por su nombre lógico."""
        return self.valores[COL[nombre]]

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "numero_fila": self.numero_fila,
            "unidad_id": self.unidad_id,
            "nivel": self.nivel,
            "nivel_derivado": self.nivel_derivado,
            "motivo_nivel": self.motivo_nivel,
            "motivo_sin_unidad": self.motivo_sin_unidad,
        }


@dataclass(slots=True)
class InventarioFuente:
    """Inventario medido de una fuente. Toda cifra procede de una lectura real."""

    archivo: str
    ruta: str
    sha256: str
    bytes: int
    hojas: tuple[str, ...]
    hoja_usada: str
    fila_encabezado: int
    n_columnas: int
    encabezados: tuple[Any, ...]
    filas_datos: int
    filas_sin_periodo: int
    unidades: int
    filas_leidas: int = 0
    filas_pie_impresion: int = 0
    filas_vacias: int = 0
    unidades_por_nivel: dict[str, int] = field(default_factory=dict)
    filas_por_nivel: dict[str, int] = field(default_factory=dict)
    unidades_nivel_mixto: int = 0
    nulos_por_columna: dict[str, int] = field(default_factory=dict)
    filas_sin_unidad: int = 0
    inscritos_mayor_capacidad: int = 0
    columnas_totalmente_vacias: tuple[str, ...] = ()
    notas: tuple[str, ...] = ()

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "archivo": self.archivo,
            "ruta": self.ruta,
            "sha256": self.sha256,
            "bytes": self.bytes,
            "hojas": list(self.hojas),
            "hoja_usada": self.hoja_usada,
            "fila_encabezado": self.fila_encabezado,
            "n_columnas": self.n_columnas,
            "encabezados": [str(e) if e is not None else None for e in self.encabezados],
            "filas_datos": self.filas_datos,
            "filas_leidas": self.filas_leidas,
            "filas_pie_impresion": self.filas_pie_impresion,
            "filas_vacias": self.filas_vacias,
            "filas_sin_periodo": self.filas_sin_periodo,
            "unidades": self.unidades,
            "unidades_por_nivel": dict(sorted(self.unidades_por_nivel.items())),
            "filas_por_nivel": dict(sorted(self.filas_por_nivel.items())),
            "unidades_nivel_mixto": self.unidades_nivel_mixto,
            "filas_sin_unidad": self.filas_sin_unidad,
            "inscritos_mayor_capacidad": self.inscritos_mayor_capacidad,
            "nulos_por_columna": dict(sorted(self.nulos_por_columna.items())),
            "columnas_totalmente_vacias": list(self.columnas_totalmente_vacias),
            "notas": list(self.notas),
        }
