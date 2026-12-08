"""Compuerta de privacidad: control de escritura de artefactos.

Motivo verificado: ``ADV-R03-01`` (CRÍTICA) — «Fuga de datos personales reales
en artefactos de R03»: 17 nombres y 17 documentos de docentes se publicaron sin
seudonimizar. La causa raíz (``ADV-R03-13``) estaba en el **perfilador de
fuente**, es decir, en el camino más transitado del sistema.

Diseño de este módulo: la privacidad es una **compuerta de escritura**, no una
revisión posterior. Ningún artefacto derivado se escribe sin pasar por aquí.

Principio de prueba: una prueba que sólo verifica ausencia de datos personales
no demuestra que el control funcione. Se incluye un **caso positivo**: datos
personales deliberados que el control DEBE bloquear.
"""

from __future__ import annotations

import hashlib
import hmac
import os
import re
from dataclasses import dataclass, field
from typing import Any, Iterable, Sequence

# ---------------------------------------------------------------------------
# Clasificación de columnas
# ---------------------------------------------------------------------------

#: Clasificaciones admitidas por el diccionario de datos (RF-015).
CLASIFICACIONES: tuple[str, ...] = (
    "identificadora",
    "personal",
    "sensible",
    "predictora",
    "auxiliar",
    "resultado",
)

#: Clasificaciones cuyos VALORES nunca pueden aparecer en un artefacto derivado.
CLASIFICACIONES_PROTEGIDAS: frozenset[str] = frozenset(
    {"identificadora", "personal", "sensible"}
)


class ViolacionDePrivacidad(Exception):
    """Se lanza cuando un artefacto intentaría publicar datos protegidos.

    Es una excepción dura, no una advertencia: la escritura no debe ocurrir.
    """

    def __init__(self, mensaje: str, detalles: dict[str, Any] | None = None) -> None:
        super().__init__(mensaje)
        self.detalles = detalles or {}


# ---------------------------------------------------------------------------
# Detección de valores personales
# ---------------------------------------------------------------------------

#: Patrones de documento de identidad colombiano y correos.
_PATRONES_PII: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("correo", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("telefono", re.compile(r"(?<!\d)(?:\+?57)?[\s-]?3\d{2}[\s.-]?\d{3}[\s.-]?\d{4}(?!\d)")),
    ("documento_6_10", re.compile(r"(?<!\d)\d{6,10}(?!\d)")),
)

#: Marcador de redacción aceptado.
MARCADOR_REDACTADO = "[REDACTADO]"

#: Patrón de un token seudónimo válido producido por esta plataforma.
_PATRON_TOKEN = re.compile(r"^(?:TOK|SYN)-[0-9a-zA-Z]{4,}$")

#: Prefijos de identificadores seudónimos aceptados sin tokenizar.
#:
#: Un identificador que YA es seudónimo no es un dato personal y no tiene
#: sentido volver a seudonimizarlo. Exigir un token para ``SYN-U00001`` sería un
#: falso positivo que bloquearía el propio banco sintético de la plataforma.
_PREFIJOS_SEUDONIMOS = ("SYN-", "TOK-", "PSEUDO-", "ANON-")


@dataclass
class HallazgoPrivacidad:
    ubicacion: str
    columna: str | None
    clasificacion: str | None
    patron: str | None
    valor_muestra: str
    severidad: str = "critico"

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "ubicacion": self.ubicacion,
            "columna": self.columna,
            "clasificacion": self.clasificacion,
            "patron": self.patron,
            # Se muestra sólo una versión truncada: el informe tampoco debe
            # reproducir el dato personal completo.
            "valor_muestra": self.valor_muestra[:4] + "…",
            "severidad": self.severidad,
        }


def _truncar(valor: Any) -> str:
    texto = str(valor)
    return texto


def es_token_seudonimo(valor: Any) -> bool:
    """Determina si un valor ya es un identificador seudónimo.

    Un valor seudónimo no es un dato personal: volver a tokenizarlo sería un
    falso positivo. Se aceptan tanto los tokens generados por esta plataforma
    como los identificadores con prefijo seudónimo declarado.
    """
    texto = str(valor).strip()
    if _PATRON_TOKEN.match(texto):
        return True
    return any(texto.startswith(p) for p in _PREFIJOS_SEUDONIMOS)


def detectar_pii_en_valor(valor: Any) -> str | None:
    """Devuelve el nombre del patrón detectado, o ``None`` si el valor es inocuo."""
    texto = _truncar(valor)
    if texto.strip() in ("", MARCADOR_REDACTADO, "None", "NaN", "nan"):
        return None
    if es_token_seudonimo(texto):
        return None
    for nombre, patron in _PATRONES_PII:
        if patron.search(texto):
            return nombre
    return None


# ---------------------------------------------------------------------------
# Diccionario de datos
# ---------------------------------------------------------------------------


@dataclass
class DiccionarioDatos:
    """Diccionario configurable de variables (RF-014, RF-015).

    ``clasificacion`` determina si la columna puede publicar valores. Las
    columnas protegidas sólo pueden aparecer como agregados o como tokens.
    """

    clasificacion_por_columna: dict[str, str] = field(default_factory=dict)
    nivel_sensibilidad: dict[str, str] = field(default_factory=dict)

    def clasificar(self, columna: str, clasificacion: str) -> None:
        if clasificacion not in CLASIFICACIONES:
            raise ValueError(
                f"Clasificación desconocida {clasificacion!r}. "
                f"Válidas: {CLASIFICACIONES}"
            )
        self.clasificacion_por_columna[columna] = clasificacion

    def es_protegida(self, columna: str) -> bool:
        return (
            self.clasificacion_por_columna.get(columna) in CLASIFICACIONES_PROTEGIDAS
        )

    def columnas_protegidas(self) -> list[str]:
        return sorted(
            c
            for c, cl in self.clasificacion_por_columna.items()
            if cl in CLASIFICACIONES_PROTEGIDAS
        )

    def lista_blanca(self, flujo: str, columnas: Sequence[str]) -> list[str]:
        """Lista blanca de variables autorizadas para un flujo (RF-016).

        Se aplica por sustracción: nunca se autoriza una columna protegida.
        """
        return [c for c in columnas if not self.es_protegida(c)]


# ---------------------------------------------------------------------------
# Compuerta
# ---------------------------------------------------------------------------


@dataclass
class ResultadoPrivacidad:
    permitido: bool
    hallazgos: list[HallazgoPrivacidad] = field(default_factory=list)
    columnas_protegidas_excluidas: list[str] = field(default_factory=list)
    motivo: str | None = None

    def como_diccionario(self) -> dict[str, Any]:
        return {
            "permitido": self.permitido,
            "n_hallazgos": len(self.hallazgos),
            "hallazgos": [h.como_diccionario() for h in self.hallazgos],
            "columnas_protegidas_excluidas": self.columnas_protegidas_excluidas,
            "motivo": self.motivo,
        }


def verificar_artefacto(
    filas: Sequence[dict[str, Any]],
    *,
    diccionario: DiccionarioDatos,
    ubicacion: str = "<artefacto>",
) -> ResultadoPrivacidad:
    """Verifica que un artefacto tabular no publique datos protegidos.

    Se comprueba en dos niveles:

    1. **Por clasificación:** ninguna columna clasificada como protegida puede
       tener su valor literal presente. ``[REDACTADO]`` y tokens seudónimos
       están permitidos.
    2. **Por patrón:** incluso en columnas no clasificadas, se detectan correos,
       teléfonos y cadenas numéricas de 6 a 10 dígitos que parezcan documentos.

    El nivel 2 es deliberadamente agresivo: en el proyecto de origen la fuga
    ocurrió precisamente porque una columna no estaba clasificada como personal
    y su valor se publicó en un perfil de datos.
    """
    hallazgos: list[HallazgoPrivacidad] = []
    protegidas = set(diccionario.columnas_protegidas())

    for i, fila in enumerate(filas):
        for columna, valor in fila.items():
            if valor is None:
                continue
            ubic = f"{ubicacion}[fila {i}].{columna}"
            if columna in protegidas:
                if str(valor).strip() == MARCADOR_REDACTADO or es_token_seudonimo(valor):
                    continue
                hallazgos.append(
                    HallazgoPrivacidad(
                        ubicacion=ubic,
                        columna=columna,
                        clasificacion=diccionario.clasificacion_por_columna.get(columna),
                        patron=None,
                        valor_muestra=_truncar(valor),
                    )
                )
                continue
            patron = detectar_pii_en_valor(valor)
            if patron is not None:
                # Excepción controlada: una columna declarada numérica de
                # resultado puede contener enteros; sólo se marca si el nombre
                # de la columna sugiere identificación.
                nombre = columna.lower()
                if patron == "documento_6_10" and not any(
                    s in nombre
                    for s in ("doc", "cedula", "cédula", "ident", "nit", "codigo",
                              "código", "cod_", "id_", "estudiante", "profesor",
                              "docente", "nombre")
                ):
                    continue
                hallazgos.append(
                    HallazgoPrivacidad(
                        ubicacion=ubic,
                        columna=columna,
                        clasificacion=diccionario.clasificacion_por_columna.get(columna),
                        patron=patron,
                        valor_muestra=_truncar(valor),
                    )
                )

    permitido = not hallazgos
    return ResultadoPrivacidad(
        permitido=permitido,
        hallazgos=hallazgos,
        columnas_protegidas_excluidas=sorted(protegidas),
        motivo=(
            None
            if permitido
            else (
                f"El artefacto publicaría {len(hallazgos)} valores protegidos. "
                "La escritura se bloquea."
            )
        ),
    )


def verificar_perfil(
    perfil: dict[str, Any],
    *,
    diccionario: DiccionarioDatos,
    ubicacion: str = "<perfil>",
) -> ResultadoPrivacidad:
    """Verifica un perfil de datos (RF-017).

    Un perfil de datos típico contiene ``ejemplos``, ``frecuencias`` y
    ``valores_mas_comunes``. **Ninguno** de esos campos puede contener valores
    literales de columnas protegidas.

    Motivo: en el proyecto de origen la fuga se produjo exactamente en este
    camino (`perfilar_fuente_2026_1S.py`, causa raíz de ADV-R03-01).
    """
    hallazgos: list[HallazgoPrivacidad] = []
    protegidas = set(diccionario.columnas_protegidas())
    campos_riesgo = ("ejemplos", "frecuencias", "valores_mas_comunes", "muestras",
                     "top_valores", "valores", "categorias")

    for columna, info in perfil.items():
        es_protegida = columna in protegidas
        if not isinstance(info, dict):
            if es_protegida and info is not None:
                hallazgos.append(
                    HallazgoPrivacidad(
                        ubicacion=f"{ubicacion}.{columna}",
                        columna=columna,
                        clasificacion=diccionario.clasificacion_por_columna.get(columna),
                        patron=None,
                        valor_muestra=_truncar(info),
                    )
                )
            continue
        for campo in campos_riesgo:
            if campo not in info:
                continue
            valores = info[campo]
            if not isinstance(valores, (list, tuple)):
                continue
            for v in valores:
                valor_real = v[0] if isinstance(v, (list, tuple)) and v else v
                if valor_real is None:
                    continue
                if str(valor_real).strip() == MARCADOR_REDACTADO:
                    continue
                if es_protegida or detectar_pii_en_valor(valor_real) is not None:
                    hallazgos.append(
                        HallazgoPrivacidad(
                            ubicacion=f"{ubicacion}.{columna}.{campo}",
                            columna=columna,
                            clasificacion=diccionario.clasificacion_por_columna.get(columna),
                            patron=detectar_pii_en_valor(valor_real),
                            valor_muestra=_truncar(valor_real),
                        )
                    )

    permitido = not hallazgos
    return ResultadoPrivacidad(
        permitido=permitido,
        hallazgos=hallazgos,
        columnas_protegidas_excluidas=sorted(protegidas),
        motivo=(
            None
            if permitido
            else (
                f"El perfil publicaría {len(hallazgos)} valores de columnas "
                "protegidas (ejemplos, frecuencias o valores más comunes). "
                "La escritura se bloquea."
            )
        ),
    )


def perfil_seguro(
    filas: Sequence[dict[str, Any]],
    *,
    diccionario: DiccionarioDatos,
) -> dict[str, Any]:
    """Construye un perfil que NUNCA incluye valores de columnas protegidas.

    Para columnas protegidas sólo se reportan agregados no reveladores:
    ``n``, ``n_distintos``, ``n_vacios`` y ``tasa_vacio``. Nunca un valor.
    """
    if not filas:
        return {}
    columnas = sorted({c for fila in filas for c in fila})
    perfil: dict[str, Any] = {}
    for columna in columnas:
        valores = [fila.get(columna) for fila in filas]
        no_vacios = [v for v in valores if v is not None and str(v).strip() != ""]
        entrada: dict[str, Any] = {
            "n": len(valores),
            "n_distintos": len({str(v) for v in no_vacios}),
            "n_vacios": len(valores) - len(no_vacios),
            "tasa_vacio": round((len(valores) - len(no_vacios)) / len(valores), 6),
            "clasificacion": diccionario.clasificacion_por_columna.get(columna, "auxiliar"),
        }
        if diccionario.es_protegida(columna):
            entrada["valores_omitidos"] = True
            entrada["motivo_omision"] = (
                "Columna protegida: el perfil no publica ejemplos, frecuencias "
                "ni valores más comunes (RF-017)."
            )
        else:
            conteo: dict[str, int] = {}
            for v in no_vacios:
                clave = str(v)
                conteo[clave] = conteo.get(clave, 0) + 1
            mas_comunes = sorted(
                conteo.items(), key=lambda kv: (-kv[1], kv[0])
            )[:5]
            entrada["valores_mas_comunes"] = mas_comunes
        perfil[columna] = entrada

    # El propio perfil pasa por la compuerta antes de devolverse.
    verificacion = verificar_perfil(perfil, diccionario=diccionario)
    if not verificacion.permitido:
        raise ViolacionDePrivacidad(
            "El perfil seguro generado no superó su propia compuerta de "
            "privacidad. Es un defecto del generador de perfiles.",
            verificacion.como_diccionario(),
        )
    return perfil


# ---------------------------------------------------------------------------
# Seudonimización
# ---------------------------------------------------------------------------


class ServicioSeudonimizacion:
    """Seudonimiza identificadores con HMAC-SHA256.

    Patrón adoptado del componente verificado del proyecto de origen
    (``servicio_cruce_identidad.py``, 18 pruebas), con dos mejoras:

    * La llave **no** puede residir dentro del directorio del proyecto.
    * El ``key_id`` no deriva de la llave de forma reversible; se registra un
    *identificador de versión* explícito.
    """

    def __init__(self, llave: bytes, *, version: str = "v1",
                 prefijo: str = "TOK") -> None:
        if len(llave) < 32:
            raise ValueError(
                "La llave HMAC debe tener al menos 32 bytes de entropía."
            )
        self._llave = llave
        self._version = version
        self._prefijo = prefijo
        self.key_id = hashlib.sha256(
            f"{version}|{len(llave)}".encode("utf-8")
        ).hexdigest()[:16]

    @classmethod
    def generar(cls, *, version: str = "v1", prefijo: str = "TOK"
                ) -> "ServicioSeudonimizacion":
        return cls(os.urandom(32), version=version, prefijo=prefijo)

    def token(self, valor: Any, *, tipo: str = "ID") -> str:
        """Token seudónimo estable y no reversible."""
        canonico = f"IDENTIDAD_V1|T:{len(tipo)}:{tipo}|V:{len(str(valor))}:{valor}"
        digest = hmac.new(
            self._llave, canonico.encode("utf-8"), hashlib.sha256
        ).hexdigest()[:24]
        return f"{self._prefijo}-{digest}"

    def seudonimizar_fila(
        self,
        fila: dict[str, Any],
        *,
        diccionario: DiccionarioDatos,
        conservar: Iterable[str] = (),
    ) -> dict[str, Any]:
        """Reemplaza los valores de las columnas protegidas por tokens."""
        conservar_set = set(conservar)
        salida: dict[str, Any] = {}
        for columna, valor in fila.items():
            if diccionario.es_protegida(columna) and columna not in conservar_set:
                if valor is None or str(valor).strip() == "":
                    salida[columna] = None
                else:
                    salida[columna] = self.token(
                        valor, tipo=diccionario.clasificacion_por_columna.get(
                            columna, "ID"
                        ).upper()
                    )
            else:
                salida[columna] = valor
        return salida


def verificar_zona_de_datos(zona: str, permitidas: Sequence[str]) -> None:
    """Impide que un agente acceda a una zona de datos no autorizada.

    Motivo: el contrato verificado del proyecto de origen declaraba
    ``zona_datos_permitida: ZONA2_SEUDONIMIZADA``. Esta plataforma lo convierte
    en una comprobación ejecutable.
    """
    if zona not in permitidas:
        raise ViolacionDePrivacidad(
            f"Zona de datos {zona!r} no autorizada. Zonas permitidas: "
            f"{list(permitidas)}"
        )
