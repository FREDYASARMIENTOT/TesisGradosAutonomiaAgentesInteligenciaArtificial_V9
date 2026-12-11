"""Núcleo experimental de la ronda R07.

Este paquete contiene el algoritmo de discernimiento institucional de R07 y sus
componentes de evaluación. Es **independiente del dominio**: no importa
``app.*`` ni ``domain.*``. El perfil académico vive en ``app.services.r07_*``.

Arquitectura en cuatro capas, conforme al contrato de R07:

    E_i = phi(C_i, P_i, T_i, R_i)   evidencias (contenido, procedencia,
                                     temporalidad, reglas aplicables)
    D_i = g(E_i, R_v)               discernimiento institucional
    X_i = psi(E_i, D_i)             características derivadas
    S_i = f_theta(X_i)              probabilidad del discriminador
    A_i = pi(D_i, S_i, U_i, H_i)    recomendación gobernada por incertidumbre

Separación de constructos que este paquete hace cumplir:

* **C1 — Cumplimiento y consistencia normativa.** Satisface reglas documentadas.
* **C2 — Coherencia del contenido institucional.** Consistencia semántica y
  estructural. Es el objeto propio del discernimiento.
* **C3 — Uso operativo posterior.** Respuesta observada tras la publicación.

C3 **no** es sinónimo de calidad institucional. Una unidad con alta ocupación no
es más coherente, y una de baja ocupación no es defectuosa. El paquete prohíbe
mezclar C3 dentro de la puntuación de C1/C2 y exponerlo como si fuera calidad.

Advertencia permanente: nada de lo que este paquete produce constituye
validación humana ni institucional real.
"""

from __future__ import annotations

from .contratos import (
    ETIQUETA_ESCENARIO_A,
    ETIQUETA_ESCENARIO_B,
    ESTADO_NO_VALIDADO,
    NATURALEZA_REFERENCIA_R07,
    VERSION_NUCLEO_R07,
    CaracteristicaDerivada,
    EvidenciaR07,
    ReferenciaR07,
    TipoEvidencia,
    EstadoEvidencia,
)

__all__ = [
    "ETIQUETA_ESCENARIO_A",
    "ETIQUETA_ESCENARIO_B",
    "ESTADO_NO_VALIDADO",
    "NATURALEZA_REFERENCIA_R07",
    "VERSION_NUCLEO_R07",
    "CaracteristicaDerivada",
    "EstadoEvidencia",
    "EvidenciaR07",
    "ReferenciaR07",
    "TipoEvidencia",
]
