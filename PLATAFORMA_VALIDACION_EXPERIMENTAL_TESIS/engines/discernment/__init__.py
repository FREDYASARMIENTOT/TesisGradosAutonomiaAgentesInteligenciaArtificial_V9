"""Núcleo general de discernimiento (R05_ALGORITMO_GENERAL).

Este paquete es el **núcleo reutilizable** del algoritmo de discernimiento
institucional. Es independiente de cualquier dominio particular: un caso de
estudio se incorpora como **perfil** configurable (``perfil.py``), no como
código acoplado.

Reglas estructurales que el paquete respeta:

* **No importa ``domain`` ni ``app``** (RNF-006, verificado por
  ``scripts/verificar_dependencias.py``).
* **No contiene identificadores del dominio académico** (``asignatura``,
  ``docente``, ``grupo``, ``facultad``, ``periodo_academico``, ``oferta``,
  ``creditos``, ``inscritos``, ``sede``, ``salon``). La verificación es
  automática y por análisis sintáctico
  (``scripts/verificar_independencia_dominio.py``), no manual: una afirmación de
  independencia sostenida sólo en revisión humana no es evidencia.
* **No reimplementa el motor estadístico ni el CORP.** Los importa de
  ``engines.statistics`` y ``engines.corp``.

Disciplina de datos que el paquete hace cumplir en todos sus módulos:

1. Lo ausente se declara: ``None`` más motivo, nunca un cero silencioso.
2. La ausencia de información **no** demuestra falsedad ni incumplimiento.
3. Las naturalezas de conclusión no se mezclan: un hecho observado, una
   inferencia del algoritmo y una decisión institucional verificada son
   afirmaciones distintas y se etiquetan por separado.
4. Una omisión se registra: ``NO_APLICA`` si la fase no correspondía,
   ``NO_DISPONIBLE`` si correspondía y faltó el dato. Ninguna se presenta como
   ejecución.

Alcance de generalidad (spec ``general-discernment-engine``): lo demostrado es
**generalidad estructural y funcional**. No se ha demostrado generalización
empírica entre dominios, porque no existe un segundo dominio institucional real
autorizado. Cualquier afirmación en contrario requiere datos de un dominio
independiente que la respalden; sin ellos se declara no sostenida.
"""

from __future__ import annotations

__all__ = [
    "contraste",
    "contratos",
    "decision",
    "evidencias",
    "perfil",
    "puertas",
    "razonamiento",
    "reglas",
    "trayectoria",
]

#: Declaración del alcance de generalidad que acompaña a todo informe del núcleo.
ALCANCE_GENERALIDAD: dict[str, object] = {
    "generalidad_estructural": True,
    "generalidad_funcional": True,
    "generalizacion_empirica_entre_dominios": False,
    "segundo_dominio_institucional_real": False,
    "declaracion": (
        "Se declara generalidad ESTRUCTURAL y FUNCIONAL demostrada: el núcleo se "
        "ejecuta sin el perfil de un caso de estudio y sin contener "
        "identificadores de ningún dominio. NO se declara generalización "
        "empírica entre dominios: no existe un segundo dominio institucional "
        "real autorizado que la respalde. Sin datos de un dominio independiente, "
        "una afirmación de generalización empírica se declara NO SOSTENIDA."
    ),
}

__version__ = "1.0.0"
