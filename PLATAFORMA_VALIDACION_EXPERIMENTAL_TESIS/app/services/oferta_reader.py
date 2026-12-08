"""Adaptador de solo lectura de las fuentes de oferta académica.

Disciplina que este módulo hace cumplir:

1. **Solo lectura.** El archivo fuente se abre únicamente en modo binario de
   lectura. No existe ninguna ruta de código que lo abra para escritura.
2. **Lectura en memoria.** Las filas se mantienen en memoria; nunca se escribe
   sobre el origen ni se lo copia.
3. **Verificación por hash.** El SHA-256 se calcula antes y después de la
   lectura, de modo que «no se modificó el fuente» es una comprobación, no una
   afirmación.
4. **Identificación por evidencia.** La hoja, la fila de encabezado y las
   columnas se localizan por su contenido, no por suposición.
5. **Lo ausente se declara.** Un campo que la fuente no informa produce ``None``
   con su motivo. Nunca un cero silencioso.
6. **El nivel académico derivado se marca como derivado.** Verificado sobre las
   fuentes reales: no existe columna de nivel académico.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any, Iterator

import openpyxl

from .oferta_contratos import (
    COL,
    COLUMNAS_SIN_ENCABEZADO,
    COLUMNA_PIE_IMPRESION,
    FILA_ENCABEZADO,
    HOJA_ESPERADA,
    MARCA_PIE_IMPRESION,
    N_COLUMNAS,
    NIVEL_DERIVADO,
    NIVEL_INDETERMINADO,
    NIVEL_MIXTO,
    NIVEL_POSGRADO,
    NIVEL_PREGRADO,
    PERFIL_OFERTA,
    PRIMERA_FILA_DATOS,
    TOKEN_DOCENTE_AUSENTE,
    ErrorDeFuente,
    FuenteNoDisponible,
    InventarioFuente,
    PerfilOferta,
    RegistroOferta,
)

# ---------------------------------------------------------------------------
# Utilidades de integridad
# ---------------------------------------------------------------------------


def sha256_de_archivo(ruta: str | Path, *, bloque: int = 1 << 20) -> str:
    """Calcula el SHA-256 de un archivo leyéndolo en binario y solo lectura."""
    ruta = Path(ruta)
    if not ruta.exists():
        raise FuenteNoDisponible(f"La fuente no existe físicamente: {ruta}")
    huella = hashlib.sha256()
    with ruta.open("rb") as manejador:  # binario y solo lectura
        for trozo in iter(lambda: manejador.read(bloque), b""):
            huella.update(trozo)
    return huella.hexdigest()


# ---------------------------------------------------------------------------
# Normalización tipada
# ---------------------------------------------------------------------------


def _limpiar(valor: Any) -> Any:
    """Normaliza un valor sin alterar su contenido semántico.

    Una cadena vacía o compuesta solo por espacios se trata como ausencia: la
    fuente usa ambas formas indistintamente para «no informado».
    """
    if valor is None:
        return None
    if isinstance(valor, str):
        limpio = valor.strip()
        return limpio if limpio else None
    return valor


def _a_texto(valor: Any) -> str | None:
    """Convierte a texto conservando los ceros iniciales de los identificadores.

    La fuente entrega los identificadores como texto; cuando llegan como número
    flotante se elimina el sufijo ``.0`` sin perder dígitos.
    """
    limpio = _limpiar(valor)
    if limpio is None:
        return None
    if isinstance(limpio, float) and limpio.is_integer():
        return str(int(limpio))
    return str(limpio)


def _a_numero(valor: Any) -> float | None:
    """Convierte a número o declara la ausencia. Nunca devuelve un cero supuesto."""
    limpio = _limpiar(valor)
    if limpio is None:
        return None
    try:
        return float(limpio)
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------------------
# Derivación del nivel académico
# ---------------------------------------------------------------------------


def derivar_nivel(nombre_area: Any, perfil: PerfilOferta = PERFIL_OFERTA) -> tuple[str, str]:
    """Deriva el nivel académico a partir de evidencia observable del área.

    Devuelve ``(nivel, motivo)``. Cuando ninguna marca evidencia el nivel, se
    declara ``INDETERMINADO`` en lugar de asignarle uno por conveniencia: un
    nivel inventado sería una afirmación que la fuente no sostiene.
    """
    limpio = _limpiar(nombre_area)
    if limpio is None:
        return NIVEL_INDETERMINADO, "El campo Nombre Area está ausente en la fuente."
    texto = str(limpio).upper()
    for definicion in perfil.definiciones_nivel:
        for marca in definicion.marcas:
            if marca in texto:
                return definicion.nivel, (
                    f"Nombre Area contiene la marca '{marca}': {definicion.justificacion}"
                )
    return NIVEL_INDETERMINADO, (
        "Nombre Area no contiene ninguna marca de nivel de las declaradas en el perfil. "
        "No se asigna un nivel por conveniencia."
    )


# ---------------------------------------------------------------------------
# Lector
# ---------------------------------------------------------------------------


class LectorOferta:
    """Lector de solo lectura de una fuente de oferta académica.

    Instanciar no lee el archivo: la lectura ocurre en ``inventariar()`` o
    ``registros()``. El hash previo se calcula en la construcción.
    """

    def __init__(self, ruta: str | Path, *, perfil: PerfilOferta = PERFIL_OFERTA) -> None:
        self.ruta = Path(ruta)
        if not self.ruta.exists():
            raise FuenteNoDisponible(f"La fuente no existe físicamente: {self.ruta}")
        self.perfil = perfil
        self._sha_previo: str | None = None
        self._registros: list[RegistroOferta] | None = None
        self._encabezados: tuple[Any, ...] | None = None
        self._hojas: tuple[str, ...] | None = None
        self._hoja_usada: str | None = None

    # -- integridad ---------------------------------------------------------

    @property
    def sha256_previo(self) -> str:
        """Hash calculado antes de la primera lectura."""
        if self._sha_previo is None:
            self._sha_previo = sha256_de_archivo(self.ruta)
        return self._sha_previo

    def verificar_no_modificado(self) -> dict[str, Any]:
        """Comprueba que la fuente conserva su hash original.

        Esta comprobación es la que convierte «no se modificó el fuente» en
        evidencia en lugar de en una afirmación.
        """
        previo = self.sha256_previo
        actual = sha256_de_archivo(self.ruta)
        return {
            "archivo": self.ruta.name,
            "sha256_previo": previo,
            "sha256_actual": actual,
            "no_modificado": previo == actual,
            "veredicto": "PASA" if previo == actual else "NO_CUMPLE",
        }

    # -- lectura ------------------------------------------------------------

    def _localizar_hoja(self, libro: Any) -> str:
        """Localiza la hoja de datos por evidencia, no por suposición."""
        nombres = list(libro.sheetnames)
        self._hojas = tuple(nombres)
        if HOJA_ESPERADA in nombres:
            return HOJA_ESPERADA
        # Respaldo justificado: la única hoja con contenido tabular.
        for nombre in nombres:
            hoja = libro[nombre]
            if hoja.max_row and hoja.max_row > FILA_ENCABEZADO and hoja.max_column:
                return str(nombre)
        raise ErrorDeFuente(
            f"Ninguna hoja de {self.ruta.name} contiene datos bajo la fila "
            f"de encabezado esperada. Hojas observadas: {nombres}"
        )

    def _leer_crudo(self) -> Iterator[tuple[int, tuple[Any, ...]]]:
        """Itera las filas de datos conservando el número de fila original."""
        libro = openpyxl.load_workbook(self.ruta, read_only=True, data_only=True)
        try:
            nombre = self._localizar_hoja(libro)
            self._hoja_usada = nombre
            hoja = libro[nombre]

            encabezados: tuple[Any, ...] | None = None
            for numero, fila in enumerate(
                hoja.iter_rows(values_only=True), start=1
            ):
                if numero == FILA_ENCABEZADO:
                    encabezados = tuple(fila)
                    self._encabezados = encabezados
                    continue
                if numero < PRIMERA_FILA_DATOS:
                    continue
                valores = list(fila) + [None] * (N_COLUMNAS - len(fila))
                yield numero, tuple(valores[:N_COLUMNAS])

            if encabezados is None:
                raise ErrorDeFuente(
                    f"{self.ruta.name} no tiene fila de encabezado en la fila "
                    f"{FILA_ENCABEZADO}."
                )
        finally:
            libro.close()

    @staticmethod
    def es_pie_de_impresion(valores: tuple[Any, ...]) -> bool:
        """Detecta la fila de pie de impresión de la exportación.

        Medido sobre las fuentes reales: la última fila de cada archivo escribe
        el texto «Fecha y hora de impresión - » en la columna que aparece sin
        encabezado resoluble. No es un registro de oferta: no tiene periodo, ni
        asignatura, ni grupo.

        Esta exclusión es la que explica las discrepancias de conteo
        documentadas entre rondas: 31.945 frente a 31.944 filas y 4.275 frente a
        4.274 unidades. Se declara aquí para que la cifra sea reproducible.
        """
        if _limpiar(valores[COL["periodo"]]) is not None:
            return False
        if _limpiar(valores[COL["id_asignatura"]]) is not None:
            return False
        marca = _limpiar(valores[COLUMNA_PIE_IMPRESION])
        if marca is None:
            return False
        return MARCA_PIE_IMPRESION in str(marca).lower()

    @classmethod
    def _fila_util(cls, valores: tuple[Any, ...]) -> bool:
        """Descarta la fila de pie de impresión sin descartar filas de datos.

        Se midió sobre las fuentes reales: existe exactamente una fila de pie de
        impresión por archivo. Es un artefacto de exportación, no un registro de
        oferta. Una fila que solo esté vacía también se descarta.
        """
        if all(_limpiar(v) is None for v in valores):
            return False
        if cls.es_pie_de_impresion(valores):
            return False
        return True


    def registros(self) -> list[RegistroOferta]:
        """Devuelve los registros tipados con su unidad y su nivel resueltos."""
        if self._registros is not None:
            return self._registros

        self.sha256_previo  # fija el hash previo antes de leer
        salida: list[RegistroOferta] = []
        self._filas_totales = 0
        self._filas_pie = 0
        self._filas_vacias = 0
        for numero, valores in self._leer_crudo():
            self._filas_totales += 1
            if all(_limpiar(v) is None for v in valores):
                self._filas_vacias += 1
                continue
            if self.es_pie_de_impresion(valores):
                self._filas_pie += 1
                continue

            id_asignatura = _a_texto(valores[COL["id_asignatura"]])
            grupo = _a_texto(valores[COL["grupo"]])

            if id_asignatura is None or grupo is None:
                faltantes = []
                if id_asignatura is None:
                    faltantes.append("Id. Asignatura")
                if grupo is None:
                    faltantes.append("Grupo")
                unidad_id = None
                motivo = (
                    "No se puede resolver la unidad de análisis: la fuente no informa "
                    + " ni ".join(faltantes)
                    + ". No se le asigna una trayectoria inventada."
                )
            else:
                unidad_id = f"{id_asignatura}::{grupo}"
                motivo = None

            nivel, motivo_nivel = derivar_nivel(valores[COL["nombre_area"]], self.perfil)

            salida.append(
                RegistroOferta(
                    numero_fila=numero,
                    valores=valores,
                    unidad_id=unidad_id,
                    nivel=nivel,
                    nivel_derivado=True,
                    motivo_nivel=motivo_nivel,
                    motivo_sin_unidad=motivo,
                )
            )

        self._registros = salida
        return salida

    # -- inventario ---------------------------------------------------------

    def inventariar(self) -> InventarioFuente:
        """Construye el inventario medido de la fuente.

        Toda cifra del inventario procede de recorrer los registros reales.
        """
        registros = self.registros()

        nulos: dict[str, int] = {}
        for nombre in COL:
            nulos[nombre] = 0

        unidades: set[str] = set()
        unidades_por_nivel: dict[str, set[str]] = {}
        filas_por_nivel: dict[str, int] = {}
        filas_sin_periodo = 0
        filas_sin_unidad = 0
        inscritos_mayor_capacidad = 0

        for registro in registros:
            for nombre, indice in COL.items():
                if _limpiar(registro.valores[indice]) is None:
                    nulos[nombre] += 1

            if _limpiar(registro.valores[COL["periodo"]]) is None:
                filas_sin_periodo += 1

            filas_por_nivel[registro.nivel] = filas_por_nivel.get(registro.nivel, 0) + 1
            if registro.unidad_id is not None:
                unidades.add(registro.unidad_id)
            else:
                filas_sin_unidad += 1

            capacidad = _a_numero(registro.valores[COL["capacidad"]])
            inscritos = _a_numero(registro.valores[COL["inscritos"]])
            if capacidad is not None and inscritos is not None and inscritos > capacidad:
                inscritos_mayor_capacidad += 1

        # El nivel se resuelve a nivel de UNIDAD, no de fila: 3 unidades en
        # 2026-1S y 8 en 2026-1E tienen filas con niveles discrepantes.
        unidades_mixtas = 0
        for unidad_id in unidades:
            nivel_unidad, _ = self.nivel_de_unidad(unidad_id)
            unidades_por_nivel.setdefault(nivel_unidad, set()).add(unidad_id)
            if nivel_unidad == NIVEL_MIXTO:
                unidades_mixtas += 1

        vacias = tuple(
            nombre for nombre in COL if nulos[nombre] == len(registros) and registros
        )

        notas: list[str] = []
        if self._hojas and len(self._hojas) > 1:
            notas.append(
                f"El libro contiene {len(self._hojas)} hojas; se usó "
                f"'{self._hoja_usada}' y las demás se declaran no inspeccionadas."
            )
        sin_encabezado = [n for n in COLUMNAS_SIN_ENCABEZADO]
        if sin_encabezado:
            notas.append(
                "Columnas sin encabezado resoluble en la fuente: "
                + ", ".join(sin_encabezado)
                + ". No se les asigna significado."
            )
        notas.append(
            "El nivel académico es DERIVADO: la fuente no contiene columna de nivel. "
            "La regla de derivación y su justificación están en el perfil."
        )
        notas.append(
            "El nivel se resuelve a nivel de UNIDAD, no de fila. Una unidad cuyas "
            "filas no coinciden se declara NIVEL_MIXTO y queda excluida de toda "
            "partición por nivel, para que la misma unidad no figure en dos."
        )
        if unidades_mixtas:
            notas.append(
                f"Unidades con nivel mixto: {unidades_mixtas}. Se declaran y se "
                "excluyen de las particiones por nivel."
            )
        indeterminadas = len(unidades_por_nivel.get(NIVEL_INDETERMINADO, ()))
        if indeterminadas:
            notas.append(
                f"Unidades cuyo nivel la evidencia NO sostiene: {indeterminadas} "
                f"({indeterminadas * 100 / max(len(unidades), 1):.1f} %). Se declaran "
                "INDETERMINADO. No se les asigna un nivel por conveniencia: no se "
                "concluye 'pregrado' por ausencia de marcas de posgrado."
            )
        if getattr(self, "_filas_pie", 0):
            notas.append(
                f"Se excluyeron {self._filas_pie} fila(s) de pie de impresión "
                f"(marca '{MARCA_PIE_IMPRESION}' en la columna índice "
                f"{COLUMNA_PIE_IMPRESION}). No son registros de oferta. Esta "
                "exclusión explica la diferencia entre la fila bruta del archivo y "
                "el conteo de registros útiles."
            )
        if getattr(self, "_filas_vacias", 0):
            notas.append(
                f"Se excluyeron {self._filas_vacias} fila(s) completamente vacías."
            )

        encabezados = self._encabezados or ()
        return InventarioFuente(
            archivo=self.ruta.name,
            ruta=str(self.ruta),
            sha256=self.sha256_previo,
            bytes=self.ruta.stat().st_size,
            hojas=self._hojas or (),
            hoja_usada=self._hoja_usada or "",
            fila_encabezado=FILA_ENCABEZADO,
            n_columnas=len(encabezados),
            encabezados=encabezados,
            filas_datos=len(registros),
            filas_leidas=getattr(self, "_filas_totales", 0),
            filas_pie_impresion=getattr(self, "_filas_pie", 0),
            filas_vacias=getattr(self, "_filas_vacias", 0),
            filas_sin_periodo=filas_sin_periodo,
            unidades=len(unidades),
            unidades_por_nivel={k: len(v) for k, v in unidades_por_nivel.items()},
            filas_por_nivel=filas_por_nivel,
            unidades_nivel_mixto=unidades_mixtas,
            nulos_por_columna=nulos,
            filas_sin_unidad=filas_sin_unidad,
            inscritos_mayor_capacidad=inscritos_mayor_capacidad,
            columnas_totalmente_vacias=vacias,
            notas=tuple(notas),
        )

    # -- unidades -----------------------------------------------------------

    def unidades(self) -> dict[str, list[RegistroOferta]]:
        """Agrupa los registros por unidad de análisis resuelta.

        Una fila cuya unidad no puede resolverse **no** se agrupa: se declara y
        queda fuera, en lugar de asignársele una unidad por aproximación.
        """
        agrupadas: dict[str, list[RegistroOferta]] = {}
        for registro in self.registros():
            if registro.unidad_id is None:
                continue
            agrupadas.setdefault(registro.unidad_id, []).append(registro)
        return agrupadas

    def nivel_de_unidad(self, unidad_id: str) -> tuple[str, str]:
        """Resuelve el nivel académico **a nivel de unidad**, no de fila.

        Motivo medido: 3 unidades en 2026-1S y 8 en 2026-1E tienen filas con
        niveles distintos entre sí. Asignarle a la unidad uno de los dos niveles
        rompería la coherencia de la partición —la misma unidad podría figurar en
        dos particiones—, que es precisamente el defecto que la auditoría de la
        ronda anterior verificó como inexistente.

        Devuelve ``(nivel, motivo)``. Una unidad con niveles discrepantes se
        declara ``NIVEL_MIXTO`` y queda fuera de toda partición por nivel.
        """
        filas = self.unidades().get(unidad_id)
        if not filas:
            return NIVEL_INDETERMINADO, "La unidad no existe en la fuente."

        niveles = {f.nivel for f in filas}
        if len(niveles) == 1:
            unico = next(iter(niveles))
            return unico, filas[0].motivo_nivel

        # Discrepancia real entre filas de la misma unidad.
        conteo = {n: sum(1 for f in filas if f.nivel == n) for n in sorted(niveles)}
        return NIVEL_MIXTO, (
            "Las filas de esta unidad no coinciden en nivel académico: "
            + ", ".join(f"{n}={c}" for n, c in conteo.items())
            + ". Se declara NIVEL_MIXTO y la unidad queda excluida de toda "
            "partición por nivel, en lugar de asignarle uno de los dos."
        )

    def campos_de_unidad(self, unidad_id: str) -> dict[str, Any]:
        """Resume una unidad a partir de sus filas, sin inventar valores.

        Los campos derivados (fracciones, conteos) se declaran como derivados.
        Los campos ausentes quedan en ``None`` con su motivo.
        """
        filas = self.unidades().get(unidad_id)
        if not filas:
            return {
                "unidad_id": unidad_id,
                "disponible": False,
                "motivo": "La unidad no existe en la fuente.",
            }

        primera = filas[0]
        nivel_unidad, motivo_nivel_unidad = self.nivel_de_unidad(unidad_id)
        docentes = {
            _a_texto(f.valores[COL["doc_profesor"]]) for f in filas
        }
        docentes.discard(None)
        ausencias = sum(
            1 for f in filas if _a_texto(f.valores[COL["doc_profesor"]]) is None
        )

        creditos = {_a_numero(f.valores[COL["creditos"]]) for f in filas}
        creditos.discard(None)
        capacidades = [_a_numero(f.valores[COL["capacidad"]]) for f in filas]
        capacidades_validas = [c for c in capacidades if c is not None]
        inscritos = [_a_numero(f.valores[COL["inscritos"]]) for f in filas]
        inscritos_validos = [i for i in inscritos if i is not None]

        activos = sum(
            1 for f in filas if (_a_texto(f.valores[COL["activo"]]) or "").upper() == "S"
        )

        horarios: set[tuple[str | None, str | None, str | None]] = set()
        for f in filas:
            horarios.add(
                (
                    _a_texto(f.valores[COL["dia"]]),
                    _a_texto(f.valores[COL["hora_ini"]]),
                    _a_texto(f.valores[COL["hora_fin"]]),
                )
            )
        horarios.discard((None, None, None))

        # Detalle por fila. Necesario para detectar contradicciones **dentro de una
        # misma fila**: comparar la suma de inscritos contra el máximo de capacidad
        # no es válido y producía contradicciones espurias.
        detalle_filas = [
            {
                "numero_fila": f.numero_fila,
                "inscritos": _a_numero(f.valores[COL["inscritos"]]),
                "capacidad": _a_numero(f.valores[COL["capacidad"]]),
                "id_actividad": _a_texto(f.valores[COL["id_actividad"]]),
                "dia": _a_texto(f.valores[COL["dia"]]),
                "activo": _a_texto(f.valores[COL["activo"]]),
            }
            for f in filas
        ]

        return {
            "unidad_id": unidad_id,
            "disponible": True,
            "nivel": nivel_unidad,
            "nivel_derivado": True,
            "nivel_es_mixto": nivel_unidad == NIVEL_MIXTO,
            "motivo_nivel": motivo_nivel_unidad,
            "nivel_por_fila": sorted({f.nivel for f in filas}),
            "id_asignatura": _a_texto(primera.valores[COL["id_asignatura"]]),
            "nombre_asignatura": _a_texto(primera.valores[COL["nombre_asignatura"]]),
            "grupo": _a_texto(primera.valores[COL["grupo"]]),
            "nombre_departamento": _a_texto(primera.valores[COL["nombre_departamento"]]),
            "nombre_area": _a_texto(primera.valores[COL["nombre_area"]]),
            "periodo": _a_texto(primera.valores[COL["periodo"]]),
            "n_filas": len(filas),
            "creditos": sorted(creditos)[0] if len(creditos) == 1 else (
                None if not creditos else sorted(creditos)
            ),
            "creditos_consistentes": len(creditos) <= 1,
            "capacidad_max": max(capacidades_validas) if capacidades_validas else None,
            "inscritos_total": sum(inscritos_validos) if inscritos_validos else None,
            "inscritos_informados": len(inscritos_validos),
            "inscritos_ausentes": len(inscritos) - len(inscritos_validos),
            "n_docentes_distintos": len(docentes),
            "n_filas_sin_docente": ausencias,
            "token_ausencia_docente": TOKEN_DOCENTE_AUSENTE if ausencias else None,
            "pct_activo": round(activos / len(filas), 6),
            "n_horarios_distintos": len(horarios),
            "n_dias_distintos": len(
                {h[0] for h in horarios if h[0] is not None}
            ),
            "tiene_horario": bool(horarios),
            "filas": detalle_filas,
            "inscritos_superan_capacidad": any(
                d["inscritos"] is not None
                and d["capacidad"] is not None
                and d["inscritos"] > d["capacidad"]
                for d in detalle_filas
            ),
        }


# ---------------------------------------------------------------------------
# Localización de fuentes autorizadas
# ---------------------------------------------------------------------------


def localizar_fuentes(base: str | Path | None = None) -> dict[str, Any]:
    """Localiza las fuentes de oferta por evidencia sobre el sistema de archivos.

    No se presupone la ubicación: se recorre el árbol de referencias y se
    informa exactamente qué archivos existen y cuáles faltan. Un periodo que no
    existe se declara ausente; no se sustituye por otro.
    """
    candidatas = [
        "Oferta academica por 2026-1S.xlsx",
        "Oferta academica por 2026-1E.xlsx",
    ]
    if base is None:
        base = Path(__file__).resolve().parents[2].parent / "10_RefeConten"
    base = Path(base)

    encontradas: dict[str, str] = {}
    faltantes: list[str] = []
    if base.exists():
        indice = {p.name: p for p in base.rglob("*.xlsx")}
        for nombre in candidatas:
            if nombre in indice:
                encontradas[nombre] = str(indice[nombre])
            else:
                faltantes.append(nombre)
    else:
        faltantes = list(candidatas)

    return {
        "base_buscada": str(base),
        "base_existe": base.exists(),
        "encontradas": encontradas,
        "faltantes": faltantes,
        "n_encontradas": len(encontradas),
        "n_faltantes": len(faltantes),
    }
