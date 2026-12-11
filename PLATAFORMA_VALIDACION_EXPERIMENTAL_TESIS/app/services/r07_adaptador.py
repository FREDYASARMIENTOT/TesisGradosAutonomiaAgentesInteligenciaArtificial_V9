"""Adaptador de datos institucionales a evidencias de R07.

Convierte una unidad analítica real —``(Periodo, Id. Asignatura, Grupo)``— en el
conjunto de evidencias que el núcleo R07 consume. No modifica la fuente: solo
lee y deriva.

Unidad analítica
----------------

Se conserva la unidad histórica de R05/R06 para permitir continuidad y
comparación. El perfil humano del proceso advierte además que las asignaturas
compartidas, combinadas y con código distinto por plan pueden generar
ambigüedades de identidad. Por eso el adaptador publica una **llave contextual
enriquecida** cuando los campos existen, y documenta la correspondencia entre
ambas llaves. No cambia la unidad histórica en silencio.

Temporalidad
------------

``inscritos`` es evidencia **POSTERIOR** a la publicación de la oferta. No puede
usarse como predictor de una decisión previa. El adaptador lo marca como tal, y
el discriminador lo rechaza vía filtro de constructo.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Sequence

from engines.r07.contratos import EvidenciaR07

#: Campos de la fuente que tienen varianza real y pueden aportar señal.
CAMPOS_CON_VARIANZA: tuple[str, ...] = (
    "creditos",
    "n_docentes_distintos",
    "capacidad_max",
    "inscritos_total",
    "n_horarios_distintos",
    "n_filas",
)

#: Campos constantes medidos en el universo. Se excluyen del juicio porque un
#: campo que vale lo mismo en todas las unidades no aporta información.
CAMPOS_CONSTANTES: tuple[str, ...] = (
    "completitud_campos",
    "evidencia_suficiente",
    "nivel_mixto",
    "tiene_aula",
)


@dataclass(frozen=True, slots=True)
class UnidadInstitucional:
    """Una unidad analítica con sus campos crudos y su llave contextual."""

    unidad_id: str
    periodo: str
    id_asignatura: str
    grupo: str
    campos: dict[str, Any]
    nivel: str | None = None
    llave_contextual: str | None = None
    ambiguedad_identidad: tuple[str, ...] = ()

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "unidad_id": self.unidad_id,
            "periodo": self.periodo,
            "id_asignatura": self.id_asignatura,
            "grupo": self.grupo,
            "nivel": self.nivel,
            "llave_contextual": self.llave_contextual,
            "ambiguedad_identidad": list(self.ambiguedad_identidad),
            "n_campos": len(self.campos),
        }


def construir_llave_contextual(
    campos: dict[str, Any], unidad_id: str
) -> tuple[str, tuple[str, ...]]:
    """Construye la llave contextual enriquecida y declara sus ambigüedades.

    El perfil humano advierte que la identidad de una asignatura puede depender
    del plan, del programa, de si es compartida o combinada. Cuando esos campos
    existen en la fuente, se incorporan. Cuando no existen, se declara la
    ambigüedad en lugar de inferirla.

    **No se infiere nivel académico por ausencia de campos.**
    """
    ambiguedades: list[str] = []
    plan = campos.get("plan") or campos.get("id_plan")
    programa = campos.get("nombre_area") or campos.get("nombre_departamento")
    compartida = campos.get("es_compartida")
    combinada = campos.get("es_combinada")

    if plan is None:
        ambiguedades.append("PLAN_NO_DISPONIBLE_EN_LA_FUENTE")
    if compartida is None:
        ambiguedades.append("MARCA_COMPARTIDA_NO_DISPONIBLE")
    if combinada is None:
        ambiguedades.append("MARCA_COMBINADA_NO_DISPONIBLE")

    componentes = [
        str(plan) if plan is not None else "PLAN_INDETERMINADO",
        str(programa) if programa is not None else "PROGRAMA_INDETERMINADO",
        str(campos.get("id_asignatura") or ""),
        "COMPARTIDA" if compartida else "NO_COMPARTIDA",
        "COMBINADA" if combinada else "NO_COMBINADA",
        str(campos.get("periodo") or ""),
    ]
    return "|".join(componentes), tuple(ambiguedades)


def adaptar_unidad(
    unidad_id: str,
    campos: dict[str, Any],
    *,
    periodo: str,
    id_asignatura: str,
    grupo: str,
) -> tuple[UnidadInstitucional, tuple[EvidenciaR07, ...]]:
    """Convierte los campos de una unidad en evidencias tipadas.

    Cada evidencia declara su procedencia, su temporalidad y su carácter
    epistémico. La ausencia de un dato produce ``estado='AUSENTE'``, nunca un
    cero: un cero donde no hay dato es una afirmación falsa.
    """
    procedencia = f"OFERTA_ACADEMICA::{periodo}"
    llave, ambiguedades = construir_llave_contextual(campos, unidad_id)

    unidad = UnidadInstitucional(
        unidad_id=unidad_id,
        periodo=periodo,
        id_asignatura=id_asignatura,
        grupo=grupo,
        campos=dict(campos),
        nivel=campos.get("nivel"),
        llave_contextual=llave,
        ambiguedad_identidad=ambiguedades,
    )

    def evidencia(
        nombre: str,
        valor: Any,
        *,
        tipo: str,
        estado: str,
        constructo: str,
        regla: str | None = None,
        descripcion: str = "",
    ) -> EvidenciaR07:
        return EvidenciaR07(
            evidencia_id=f"{unidad_id}.{nombre}",
            nombre=nombre,
            valor=valor,
            tipo=tipo,  # type: ignore[arg-type]
            estado=estado,  # type: ignore[arg-type]
            procedencia=procedencia,
            constructo=constructo,  # type: ignore[arg-type]
            regla_relacionada=regla,
            verificada=valor is not None,
            descripcion=descripcion,
        )

    def num(clave: str) -> float | None:
        v = campos.get(clave)
        if v is None:
            return None
        if isinstance(v, bool):
            return 1.0 if v else 0.0
        if isinstance(v, (int, float)):
            return float(v)
        return None

    creditos = num("creditos")
    docentes = num("n_docentes_distintos")
    capacidad = num("capacidad_max")
    inscritos = num("inscritos_total")
    horarios = num("n_horarios_distintos")
    filas = num("n_filas")
    actividades = filas if filas is not None else None

    fuera_de_capacidad = bool(campos.get("inscritos_superan_capacidad"))

    evidencias: list[EvidenciaR07] = [
        evidencia(
            "creditos", creditos,
            tipo="PREVIA",
            estado="POSITIVA" if creditos is not None else "AUSENTE",
            constructo="C1", regla="RUB-C1-001",
            descripcion="Créditos declarados en la fuente.",
        ),
        evidencia(
            "docentes", docentes,
            tipo="PREVIA",
            estado="POSITIVA" if docentes is not None else "AUSENTE",
            constructo="C1", regla="RUB-C1-002",
            descripcion=(
                "Docentes distintos declarados. La ausencia es una condición "
                "estructural de la fuente, no un incumplimiento."
            ),
        ),
        evidencia(
            "capacidad", capacidad,
            tipo="PREVIA",
            estado="POSITIVA" if capacidad is not None else "AUSENTE",
            constructo="C1", regla="RUB-C1-003",
            descripcion="Capacidad máxima declarada del grupo.",
        ),
        evidencia(
            "sobrecupo", 1.0 if fuera_de_capacidad else 0.0,
            tipo="PREVIA",
            estado="NEGATIVA" if fuera_de_capacidad else "POSITIVA",
            constructo="C2", regla="RUB-C2-001",
            descripcion="Contradicción entre inscritos y capacidad declarada.",
        ),
        evidencia(
            "inscritos", inscritos,
            tipo="POSTERIOR",
            estado="POSTERIOR" if inscritos is not None else "AUSENTE",
            constructo="C3", regla="RUB-C2-002",
            descripcion=(
                "Inscritos observados. Evidencia POSTERIOR a la publicación: "
                "no puede predecir una decisión previa a la oferta."
            ),
        ),
        evidencia(
            "horario", 1.0 if horarios else 0.0,
            tipo="PREVIA",
            estado="POSITIVA" if horarios else "AUSENTE",
            constructo="C2", regla="RUB-C2-004",
            descripcion="Número de horarios distintos declarados.",
        ),
        evidencia(
            "aula", 1.0 if campos.get("tiene_aula") else 0.0,
            tipo="PREVIA",
            estado="POSITIVA" if campos.get("tiene_aula") else "AUSENTE",
            constructo="C2", regla="RUB-C2-004",
            descripcion=(
                "La fuente no puebla el aula en ningún registro del universo; "
                "se declara ausente, no incumplida."
            ),
        ),
        evidencia(
            "tipo_actividad", 1.0 if campos.get("id_actividad") else 0.0,
            tipo="PREVIA",
            estado="POSITIVA" if campos.get("id_actividad") else "AUSENTE",
            constructo="C2", regla="RUB-C2-004",
            descripcion="Tipo de actividad declarado.",
        ),
        evidencia(
            "actividades", actividades,
            tipo="PREVIA",
            estado="POSITIVA" if actividades else "AUSENTE",
            constructo="C1",
            descripcion="Número de filas de la unidad, usado como conteo de actividades.",
        ),
    ]

    return unidad, tuple(evidencias)


def filtrar_campos_constantes(
    unidades: Sequence[UnidadInstitucional],
) -> dict[str, Any]:
    """Identifica los campos sin varianza en el conjunto de unidades.

    Un campo constante no discrimina y se excluye del juicio. Se publica cuáles
    se excluyeron y por qué, en lugar de eliminarlos en silencio.
    """
    if not unidades:
        return {"excluidos": [], "motivo": "Sin unidades."}

    claves = set()
    for u in unidades:
        claves.update(u.campos.keys())

    constantes: list[dict[str, Any]] = []
    con_varianza: list[str] = []
    for k in sorted(claves):
        valores = {repr(u.campos.get(k)) for u in unidades}
        if len(valores) <= 1:
            constantes.append({"campo": k, "valor_unico": next(iter(valores))})
        else:
            con_varianza.append(k)

    return {
        "n_campos": len(claves),
        "n_con_varianza": len(con_varianza),
        "n_constantes": len(constantes),
        "con_varianza": con_varianza,
        "constantes_excluidos": constantes,
        "nota": (
            "Un campo constante en todas las unidades no aporta informacion "
            "discriminativa. Se excluye del juicio y se declara la exclusion."
        ),
    }
