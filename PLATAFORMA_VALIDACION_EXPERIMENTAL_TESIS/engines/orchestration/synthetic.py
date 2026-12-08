"""Generador de datos sintéticos para la demostración local.

Requisitos: **RNF-014** (demostración local sin servicios externos) y **D-09**
(modo sintético; la plataforma no usa datos reales por defecto).

Diseño deliberado: el generador puede producir **dos** tipos de banco:

1. **Banco honesto** (``generar_decidible=False``) — la categoría de referencia se
   deriva de la evidencia con ruido, y el fenotipo observable **no** la
   determina. Debe superar los controles de decidibilidad y circularidad.
2. **Banco decidible** (``generar_decidible=True``) — la categoría es función
   determinista del fenotipo. **No** es un banco válido: existe para demostrar
   que los controles adversariales lo detectan y lo bloquean.

Esa dualidad es la prueba de que el control funciona. Una prueba que sólo
verifica que un banco bueno pasa no demuestra nada; hay que demostrar que un
banco malo **falla**.

Todos los identificadores son seudónimos sintéticos: no se usa ningún dato
personal real.
"""

from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass, field
from typing import Any

#: Categorías del protocolo inicial (sección 6.6).
CATEGORIAS_PROTOCOLO: tuple[str, ...] = (
    "INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA",
    "NO_INSTITUCIONALIZABLE_EN_ALCANCE_OFERTA",
    "INDETERMINADO",
    "EVIDENCIA_INSUFICIENTE",
    "INSTITUCIONALIZADO_VERIFICADO",
)

#: Etiqueta reservada para bancos sintéticos.
CATEGORIA_SINTETICA = "SINTETICO_NO_INSTITUCIONAL"


@dataclass
class UnidadSintetica:
    unidad_id: str
    claves: dict[str, str]
    fenotipo: str
    evidencia: str
    categoria_referencia: str
    atributos: dict[str, Any] = field(default_factory=dict)

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "unidad_id": self.unidad_id,
            "tipo_unidad": "UNIDAD_OFERTA_ACADEMICA",
            "claves": dict(self.claves),
            "grupo": self.claves.get("asignatura"),
            "categoria_referencia": self.categoria_referencia,
            "origen_referencia": "sintetica",
            "atributos": {
                "fenotipo": self.fenotipo,
                "evidencia": self.evidencia,
                **self.atributos,
            },
        }


def _token(prefijo: str, valor: str, semilla: int) -> str:
    """Token seudónimo determinista. Nunca deriva de un dato personal real."""
    h = hashlib.sha256(f"{semilla}|{prefijo}|{valor}".encode("utf-8")).hexdigest()
    return f"SYN-{h[:16]}"


@dataclass
class BancoSintetico:
    unidades: list[UnidadSintetica]
    semilla: int
    decidible: bool
    metricas_generacion: dict[str, Any] = field(default_factory=dict)

    def como_filas(self) -> list[dict[str, Any]]:
        return [u.como_diccionario() for u in self.unidades]

    def distribucion_categorias(self) -> dict[str, int]:
        conteo: dict[str, int] = {}
        for u in self.unidades:
            conteo[u.categoria_referencia] = conteo.get(u.categoria_referencia, 0) + 1
        return dict(sorted(conteo.items()))


def generar_banco_sintetico(
    *,
    n_unidades: int = 400,
    n_categorias: int = 5,
    n_asignaturas: int = 40,
    n_docentes: int = 25,
    unidades_por_asignatura: int = 10,
    semilla: int = 20260103,
    generar_decidible: bool = False,
    n_fenotipos: int = 7,
) -> BancoSintetico:
    """Genera un banco sintético con estructura de agrupamiento realista.

    Estructura: cada asignatura agrupa ``unidades_por_asignatura`` unidades y
    cada asignatura tiene un docente. Esto reproduce el escenario que en el
    proyecto de origen produjo 49,6 % de contaminación cuando se particionaba
    por fila: bloquear por unidad no basta.

    Referencia honesta: la categoría se decide a partir de la **evidencia** y de
    un componente aleatorio, y es **estadísticamente independiente del
    fenotipo**. Esa independencia es deliberada y necesaria: si el fenotipo
    influyera en la categoría, ``I(clase;fenotipo|evidencia)`` sería positivo y
    el banco incurriría en la circularidad que ``ADV2-R03-01`` midió en el
    proyecto de origen (0,5227 bits donde el protocolo exige ≤ 0,05).

    El generador construye la categoría como función exclusiva de la evidencia
    y de un ruido reproducible, y luego **verifica** que la independencia se
    cumple antes de devolver el banco. Si no se cumple, lo declara en las
    métricas en lugar de devolver un banco silenciosamente viciado.
    """
    if n_categorias < 2 or n_categorias > len(CATEGORIAS_PROTOCOLO):
        raise ValueError(
            f"n_categorias debe estar entre 2 y {len(CATEGORIAS_PROTOCOLO)}"
        )
    if unidades_por_asignatura < 1:
        raise ValueError("unidades_por_asignatura debe ser al menos 1")

    rng = random.Random(semilla)
    categorias = list(CATEGORIAS_PROTOCOLO[:n_categorias])

    fenotipos = [f"FEN-{i:02d}" for i in range(n_fenotipos)]
    # La evidencia tiene muchos más valores que el fenotipo y se asigna de forma
    # INDEPENDIENTE del fenotipo: eso es lo que evita que la evidencia sea un
    # alias del fenotipo y mantiene baja la dependencia condicional.
    n_evidencias = max(12, n_fenotipos * 6)
    evidencias = [f"EVI-{i:03d}" for i in range(n_evidencias)]

    # Cada asignatura recibe un docente distinto mientras haya docentes
    # disponibles; sólo se reutilizan cuando las asignaturas superan a los
    # docentes. Esto hace que el grafo de bloqueo tenga componentes razonables
    # en lugar de fundir todo el banco en pocos grupos gigantes.
    unidades: list[UnidadSintetica] = []
    indice = 0
    asignaturas_necesarias = max(
        1, (n_unidades + unidades_por_asignatura - 1) // unidades_por_asignatura
    )
    for a in range(asignaturas_necesarias):
        asignatura = _token("ASI", str(a), semilla)
        docente = _token("DOC", str(a % max(n_docentes, 1)), semilla)
        for _ in range(unidades_por_asignatura):
            if indice >= n_unidades:
                break
            # Fenotipo y evidencia se sortean de forma INDEPENDIENTE.
            fenotipo = fenotipos[rng.randrange(len(fenotipos))]
            evidencia = evidencias[rng.randrange(len(evidencias))]

            if generar_decidible:
                # BANCO INVÁLIDO A PROPÓSITO: la categoría es función
                # determinista del fenotipo. Sirve para demostrar que el
                # control de decidibilidad lo detecta.
                categoria = categorias[
                    fenotipos.index(fenotipo) % len(categorias)
                ]
            else:
                # Referencia honesta: depende SÓLO de la evidencia y de un ruido
                # reproducible. El fenotipo no interviene.
                base = int(evidencia.split("-")[1]) % len(categorias)
                if rng.random() < 0.30:
                    base = rng.randrange(len(categorias))
                categoria = categorias[base]

            if categoria == CATEGORIAS_PROTOCOLO[4]:
                # La quinta categoría exige evidencia de uso real. En un banco
                # sintético no puede existir: se marca como sintética para que
                # nunca se confunda con la verificación institucional real.
                categoria = CATEGORIA_SINTETICA if n_categorias == 5 else categoria

            unidades.append(
                UnidadSintetica(
                    unidad_id=f"SYN-U{indice:05d}",
                    claves={"asignatura": asignatura, "docente": docente},
                    fenotipo=fenotipo,
                    evidencia=evidencia,
                    categoria_referencia=categoria,
                    atributos={"periodo": "2026-1S", "sintetico": True},
                )
            )
            indice += 1

    banco = BancoSintetico(
        unidades=unidades, semilla=semilla, decidible=generar_decidible
    )
    banco.metricas_generacion = {
        "n_unidades": len(unidades),
        "n_asignaturas_distintas": len({u.claves["asignatura"] for u in unidades}),
        "n_docentes_distintos": len({u.claves["docente"] for u in unidades}),
        "n_fenotipos": len({u.fenotipo for u in unidades}),
        "n_evidencias": len({u.evidencia for u in unidades}),
        "distribucion_categorias": banco.distribucion_categorias(),
        "generado_como_decidible": generar_decidible,
        "advertencia": (
            "Banco generado DELIBERADAMENTE decidible: la categoría es función "
            "del fenotipo observable. NO es un banco válido; existe para "
            "verificar que el control adversarial lo bloquea."
            if generar_decidible
            else None
        ),
        "nota": (
            "Banco sintético. No contiene datos personales reales. No debe "
            "presentarse como validación empírica. La quinta categoría del "
            "protocolo se sustituye por "
            f"{CATEGORIA_SINTETICA!r} porque un banco sintético no puede "
            "acreditar uso real ni autoridad competente."
        ),
    }

    # Verificación de independencia clase-fenotipo. El generador no devuelve un
    # banco viciado en silencio: si la independencia no se cumple, lo declara.
    #
    # Se usa el estimador CORREGIDO por sesgo de muestra finita. El estimador
    # directo de I(clase;fenotipo|evidencia) está sesgado al alza cuando hay
    # muchos estratos, y con él un banco genuinamente independiente parecería
    # circular. Ése fue un defecto real detectado durante la construcción.
    if not generar_decidible:
        from ..adversarial.controls import (
            informacion_mutua_condicional_corregida,
            informacion_mutua_normalizada,
        )

        clases = [u.categoria_referencia for u in unidades]
        fen = [u.fenotipo for u in unidades]
        evi = [u.evidencia for u in unidades]
        correccion = informacion_mutua_condicional_corregida(clases, fen, evi)
        im_cond = float(correccion["corregido_bits"])
        im_norm = informacion_mutua_normalizada(fen, clases)
        banco.metricas_generacion["verificacion_generacion"] = {
            "I_clase_fenotipo_dado_evidencia_bits": round(im_cond, 6),
            "I_clase_fenotipo_dado_evidencia_bits_crudo": round(
                float(correccion["observado_bits"]), 6
            ),
            "sesgo_muestra_finita_bits": round(
                float(correccion["sesgo_estimado_bits"]), 6
            ),
            "informacion_mutua_normalizada": (
                None if im_norm is None else round(im_norm, 6)
            ),
            "cumple_independencia": bool(im_cond <= 0.05),
            "nota": (
                "El generador verifica la independencia clase-fenotipo con el "
                "estimador corregido por sesgo de muestra finita. Si "
                "'cumple_independencia' es False, el banco NO debe congelarse."
            ),
        }
    return banco


# ---------------------------------------------------------------------------
# Perfil de datos seguro (RF-017)
# ---------------------------------------------------------------------------


def perfil_de_banco(filas: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Perfil agregado de un banco, sin valores literales de columnas protegidas.

    Se apoya en ``engines.adversarial.privacy.perfil_seguro``, que aplica la
    compuerta. Aquí sólo se adapta el formato de salida para la interfaz.
    """
    from engines.adversarial.privacy import DiccionarioDatos, perfil_seguro

    dicc = DiccionarioDatos()
    for columna in ("unidad_id", "grupo"):
        dicc.clasificar(columna, "identificadora")
    for columna in ("categoria_referencia", "origen_referencia", "tipo_unidad"):
        dicc.clasificar(columna, "auxiliar")
    perfil = perfil_seguro(filas, diccionario=dicc)
    return [
        {"columna": col, **info} for col, info in sorted(perfil.items())
    ]


def generar_banco_demostracion() -> BancoSintetico:
    """Banco por defecto de la demostración local."""
    return generar_banco_sintetico()
