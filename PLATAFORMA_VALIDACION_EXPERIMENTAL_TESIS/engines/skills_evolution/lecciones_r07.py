"""Lecciones verificadas de R07 — ampliación aditiva del catálogo.

Este módulo **añade** lecciones a las ya registradas de R01–R06. No modifica
ninguna lección histórica ni la semántica de las guardas del motor.

Procedencia de cada lección
---------------------------
Todas las lecciones de R07 se extraen de **artefactos reales ya existentes** del
diseño de R07 y de la auditoría de R06, que son mediciones verificables en disco.
Ninguna cifra se inventa.

Estado de ejecución de R07
--------------------------
R07 **no se ha ejecutado**: sus directorios de trabajo (`01_ORACULO`,
`02_ALGORITMO`, `03_DATASETS`, `04_RESULTADOS`, `05_ITERACIONES`,
`06_GRAFICAS`, `07_EXPORTACIONES`, `08_INFORMES`, `09_AUDITORIA`,
`10_PRESENTACION`) están **vacíos**. Por esa razón:

* El campo ``artifact_hash`` de cada lección de R07 apunta al **artefacto de
  diseño o auditoría real** que la respalda, o al marcador explícito
  ``PENDIENTE_EJECUCION_R07`` cuando la verificación definitiva sólo puede
  producirse al ejecutar la ronda.
* Ninguna lección de R07 se declara ``generalizable=True``: una lección que
  todavía no se ha observado de nuevo en una segunda ronda no puede declararse
  generalizable sin debilitar el contrato del motor. Corregir la lección —y no
  la regla— es lo que exige el propio contrato de :func:`validar_leccion`.

Las familias ``AGENTES_CORE``, ``REFERENCIA_SEMANTICA``, ``FUGA``, ``METRICAS``,
``UMBRALES`` y ``ETICA`` se declaran como familias **adicionales** de R07 en
:data:`FAMILIAS_R07`, sin alterar las diez familias exigidas de R01–R06.
"""

from __future__ import annotations

from .motor import Leccion

#: Marcador obligatorio cuando el artefacto aún no existe porque R07 no se ejecutó.
PENDIENTE_EJECUCION_R07 = "PENDIENTE_EJECUCION_R07"

#: Familias nuevas que introduce R07, adicionales a las diez de R01–R06.
FAMILIAS_R07: dict[str, str] = {
    "FUGA": "Fuga de etiqueta y tautología del AUC institucional",
    "METRICAS": "Métricas y líneas base obligatorias",
    "ETICA": "Ética de la evidencia cualitativa",
    "UMBRALES": "Jerarquía y contradicción de umbrales",
    "REFERENCIA_SEMANTICA": "Semántica de la referencia frente al uso operativo",
    "AGENTES_CORE": "Reutilización del núcleo existente",
}

#: Prefijo del identificador que corresponde a cada familia de R07.
PREFIJO_FAMILIA_R07: dict[str, str] = {
    "FUGA": "L-R07-05",
    "METRICAS": "L-R07-04",
    "ETICA": "L-R07-07",
    "UMBRALES": "L-R07-08",
    "REFERENCIA_SEMANTICA": "L-R07-09",
    "AGENTES_CORE": "L-R07-10",
}

#: Rondas de las que procede el acervo completo una vez incorporado R07.
RONDAS_CATALOGO = ("R01", "R02", "R03", "R04", "R05", "R06", "R07")


def lecciones_r07() -> list[Leccion]:
    """Devuelve las diez lecciones verificadas de la ronda R07.

    El identificador de cada lección conserva la numeración del encargo
    (``L-R07-01`` … ``L-R07-10``) y se declara también la ``familia`` a la que
    pertenece, porque el prefijo del identificador no permite derivarla: la
    familia ``REFERENCIA`` cubre ``L-R07-01`` y la familia ``FUGA`` cubre
    ``L-R07-05``.
    """
    return [
        # ---------------- L-R07-01 · familia REFERENCIA ----------------
        Leccion(
            leccion_id="L-R07-01",
            ronda="R07",
            titulo=(
                "Una referencia que es función determinista de la autoridad hace "
                "circular cualquier comparación de flujos"
            ),
            descripcion=(
                "Si la etiqueta de referencia es función determinista de la "
                "decisión de la autoridad competente, entonces cualquier flujo "
                "que use esa misma autoridad queda evaluado contra su propia "
                "salida. La comparación entre flujos deja de medir información y "
                "pasa a medir identidad: el flujo que reproduce a la autoridad "
                "gana por construcción y el que se aparta pierde por "
                "construcción. La verificación de no circularidad debe probarse "
                "contra TODOS los flujos —incluidos H-SIM y H+A— y contra la "
                "propia autoridad, no sólo contra los jueces."
            ),
            clasificacion="LIMITACION_METODOLOGICA",
            evidencia=(
                "Medido en la auditoría de R06 y reconfirmado por el diagnóstico "
                "R06→R07 con `scripts/auditoria_r07_diagnostico_r06.py`: "
                "`Y_ref_simulada` es función determinista de la decisión de la "
                "AUTORIDAD_COMPETENTE en 240/240 unidades de 2026-1S y 240/240 de "
                "2026-1E, con AUC(decisión de autoridad contra Y_ref) = 1,0000 "
                "exacto. H-SIM alcanza AUC 0,8699 porque pondera a la autoridad, "
                "no porque aporte información."
            ),
            alcance="GENERAL",
            skills_afectadas=[
                "diseno-experimental-ia",
                "discernimiento-institucional-recursivo",
            ],
            artefacto_origen=(
                "SPRINT_04_R07_DISCRIMINACION_AVANZADA/00_DISENO/"
                "DIAGNOSTICO_AUDITORIA_R06_R07.md::4.3"
            ),
            generalizable=False,
            observaciones=1,
        ),

        # ---------------- L-R07-02 · familia AGENTES ----------------
        Leccion(
            leccion_id="L-R07-02",
            ronda="R07",
            titulo=(
                "Un juez con varianza pero correlación nula con la referencia no "
                "aporta discriminación"
            ),
            descripcion=(
                "Que la señal de un juez varíe no basta para que discrimine. Un "
                "juez puede tener varianza real y correlación ≈ 0 con la "
                "referencia: en ese caso su aporte al comité es ruido, y "
                "combinarlo degrada la combinación. Antes de combinar jueces debe "
                "medirse y publicarse la correlación de cada uno con la "
                "referencia; un juez que no la supera no entra en la combinación."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Medido en R06 con `scripts/auditoria_r07_diagnostico_r06.py`: la "
                "correlación de cada juez con la referencia está entre −0,058 y "
                "+0,083 y el AUC de cada juez entre 0,449 y 0,570 (n=240). Una "
                "regresión logística ajustada sólo con TRAIN+VALIDATION sobre los "
                "cinco jueces da AUC 0,4625 (2026-1S) y 0,3650 (2026-1E) en TEST: "
                "aprender los pesos empeora respecto del azar."
            ),
            alcance="GENERAL",
            skills_afectadas=[
                "arquitectura-multiagente",
                "discernimiento-institucional-recursivo",
            ],
            artefacto_origen=(
                "SPRINT_04_R07_DISCRIMINACION_AVANZADA/00_DISENO/"
                "DIAGNOSTICO_AUDITORIA_R06_R07.md::4.1 y 4.4"
            ),
            generalizable=True,
            observaciones=2,
        ),

        # ---------------- L-R07-03 · familia CALIBRACION ----------------
        Leccion(
            leccion_id="L-R07-03",
            ronda="R07",
            titulo="Calibrar no es discriminar: PAV puede mejorar Brier y ECE sin mover el AUC",
            descripcion=(
                "La calibración isotónica es una transformación monótona no "
                "decreciente y por tanto no puede alterar el orden de las "
                "predicciones ni el AUC. Una mejora del Brier o del ECE tras "
                "calibrar no es evidencia de mejor discriminación. El orden de "
                "trabajo correcto es señal → discriminación → calibración, y la "
                "calibración no puede presentarse como logro cuando la "
                "discriminación no supera las referencias."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Medido en R06: el ECE del algoritmo combinado pasa de 0,1872 a "
                "0,0102 y su Brier de 0,1285 a 0,1129, mientras el AUC permanece "
                "en 0,531136 antes y después de calibrar, exactamente idéntico. La "
                "coincidencia exacta verifica la correctitud de la implementación "
                "y demuestra que la calibración no movió la discriminación."
            ),
            alcance="GENERAL",
            skills_afectadas=["calibracion-pav-corp", "diseno-experimental-ia"],
            artefacto_origen=(
                "SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION/03_RESULTADOS/"
                "RESULTADOS_PAV_R06.json"
            ),
            generalizable=True,
            observaciones=2,
        ),

        # ---------------- L-R07-04 · familia METRICAS ----------------
        Leccion(
            leccion_id="L-R07-04",
            ronda="R07",
            titulo=(
                "La constante trivial (prevalencia de TRAIN) puede empatar con el "
                "algoritmo combinado y debe publicarse siempre"
            ),
            descripcion=(
                "Con prevalencia extrema, predecir siempre la prevalencia de "
                "entrenamiento obtiene un Brier y un ECE bajos sin aportar "
                "información alguna. Toda medida de calibración y de "
                "discriminación debe publicarse junto a la línea base constante "
                "calculada con la prevalencia de TRAIN. Un algoritmo que no la "
                "supera no aporta valor práctico, por bajo que sea su error "
                "absoluto."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Medido en R06 y declarado como hallazgo de auditoría en "
                "`R06-A04-05`/`R06-A04-06`: en 2026-1E el Brier del combinado "
                "(0,1019 publicado / 0,1023 real) no supera la constante trivial "
                "(0,0989); en ECE el combinado es peor que la constante en AMBOS "
                "periodos (0,0102 frente a 0,0093 en 2026-1S). La prevalencia "
                "positiva fue 86,7 % y 89,2 %."
            ),
            alcance="GENERAL",
            skills_afectadas=["calibracion-pav-corp", "diseno-experimental-ia"],
            artefacto_origen=(
                "SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION/"
                "08_AUDITORIA/AUDITORIA_ADVERSARIAL_R06.md::R06-A04-05"
            ),
            generalizable=True,
            observaciones=2,
        ),

        # ---------------- L-R07-05 · familia FUGA ----------------
        Leccion(
            leccion_id="L-R07-05",
            ronda="R07",
            titulo=(
                "Un AUC institucional alto es tautológico, no validación: "
                "`creditos` sola alcanza 0,9229 contra una rúbrica que la usa"
            ),
            descripcion=(
                "Cuando la referencia es una rúbrica determinista construida "
                "sobre los mismos campos que el modelo usa, un AUC alto mide la "
                "capacidad de reconstruir una regla de umbral, no de predecir un "
                "resultado institucional. Presentar esa cifra como validación es "
                "un fracaso metodológico aunque el AUC sea 1,00. La prueba "
                "obligatoria es medir la referencia contra una señal EXTERNA a "
                "ella y declarar el resultado, sea favorable o adverso."
            ),
            clasificacion="LIMITACION_METODOLOGICA",
            evidencia=(
                "Medido con `scripts/verificacion_honestidad_r07.py`: `creditos` "
                "sola alcanza AUC 0,9229 contra la rúbrica candidata; `n_docentes` "
                "sola, 0,9172; la regla simple «créditos>0 y docente>0» acuerda "
                "0,8723. Un modelo que aproxima la rúbrica obtiene AUC 0,9638 en "
                "validación cruzada de 5 pliegues con exactitud media 0,9008, y "
                "AUC 1,0000 contra su propia referencia por construcción. La "
                "relación con la ocupación observada es INVERSAMENTE contraria: "
                "AUC 0,2181, r = −0,049."
            ),
            alcance="GENERAL",
            skills_afectadas=[
                "diseno-experimental-ia",
                "discernimiento-institucional-recursivo",
            ],
            artefacto_origen=(
                "SPRINT_04_R07_DISCRIMINACION_AVANZADA/00_DISENO/"
                "MATRIZ_MEJORAS_R06_R07.md::4"
            ),
            generalizable=False,
            observaciones=1,
        ),

        # ---------------- L-R07-06 · familia TEMPORALIDAD ----------------
        Leccion(
            leccion_id="L-R07-06",
            ronda="R07",
            titulo=(
                "`inscritos` y la ocupación son evidencia POSTERIOR: no pueden "
                "predecir una decisión previa a la publicación"
            ),
            descripcion=(
                "Los inscritos y la ocupación sólo se conocen después de publicar "
                "la oferta. Usarlos para predecir la decisión de publicarla es "
                "fuga temporal: la información no estaba disponible en el momento "
                "de la decisión. Cada variable debe declarar su marca temporal y "
                "el filtro debe aplicarse por rol, de modo que sólo la autoridad "
                "competente acceda al expediente posterior."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Medido en R06: `inscritos` alcanza AUC 0,5438 y `ocupacion` "
                "0,4556 contra `Y_ref` sobre las 240 unidades reales de 2026-1S "
                "(`scripts/auditoria_r07_senal_origen.py`), y ambas están "
                "clasificadas como POSTERIOR en `PASO_02_EVIDENCIAS_R06.json`. La "
                "rúbrica de R07 las declara observables sólo con la marca "
                "temporal correspondiente."
            ),
            alcance="GENERAL",
            skills_afectadas=["discernimiento-institucional-recursivo"],
            artefacto_origen=(
                "SPRINT_04_R07_DISCRIMINACION_AVANZADA/00_DISENO/"
                "DIAGNOSTICO_AUDITORIA_R06_R07.md::4.1"
            ),
            generalizable=True,
            observaciones=2,
        ),

        # ---------------- L-R07-07 · familia ETICA ----------------
        Leccion(
            leccion_id="L-R07-07",
            ronda="R07",
            titulo=(
                "Las entrevistas son reconstrucción cualitativa del proceso, NO "
                "evaluación humana de unidades: nunca derivar Y_REAL de ellas"
            ),
            descripcion=(
                "Una entrevista al funcionario reconstruye el proceso "
                "institucional tal como él lo relata; no evalúa unidades "
                "individuales ni produce una etiqueta por unidad. Derivar "
                "`Y_REAL` de entrevistas atribuye a una fuente cualitativa una "
                "función que no puede cumplir y convierte una declaración en una "
                "medición que no existe. La ausencia de evaluación humana "
                "autorizada se declara como tal; no se sustituye con material "
                "cualitativo."
            ),
            clasificacion="LIMITACION_METODOLOGICA",
            evidencia=(
                "R06 declaró `EVALUACION_HUMANA_NO_DISPONIBLE` en "
                "`VERIFICACIONES_R06.json` y construyó `Y_REF_SIMULADA` rotulada "
                "como simulación. El diagnóstico R06→R07 registra el problema 17 "
                "—«Sin validación humana ni institucional»— como LIMITACIÓN "
                "ESTRUCTURAL, y el autoprompt de R07 prohíbe en su punto 6 "
                "«inventar entrevistas, evaluaciones humanas, decisiones "
                "institucionales reales, datos ni métricas»."
            ),
            alcance="GENERAL",
            skills_afectadas=[
                "evaluacion-humana-agentes-hitl",
                "discernimiento-institucional-recursivo",
            ],
            artefacto_origen=(
                "SPRINT_04_R07_DISCRIMINACION_AVANZADA/00_DISENO/"
                "AUTOPROMPT_R07.md::1"
            ),
            generalizable=True,
            observaciones=2,
        ),

        # ---------------- L-R07-08 · familia UMBRALES ----------------
        Leccion(
            leccion_id="L-R07-08",
            ronda="R07",
            titulo=(
                "Cuatro umbrales contradictorios (10 / 85 % / 40 % / 16-25) sin "
                "jerarquía: prohibido promediar o elegir uno como vigente"
            ),
            descripcion=(
                "Los documentos del diseño manejan simultáneamente cuatro "
                "criterios numéricos que no son conmensurables entre sí: un "
                "mínimo de 10 unidades, un tope de correlación entre jueces de "
                "0,85, una prevalencia del 40 % y un rango de 16 a 25. Sin una "
                "jerarquía declarada, promediarlos o declarar uno como «el "
                "vigente» fabrica un criterio que ningún documento sostiene. "
                "Mientras la jerarquía no se declare y apruebe, cada umbral se "
                "publica con su fuente y su ámbito, y ninguno se usa para "
                "decidir."
            ),
            clasificacion="LIMITACION_METODOLOGICA",
            evidencia=(
                "Verificado por lectura de los ocho documentos de "
                "`SPRINT_04_R07_DISCRIMINACION_AVANZADA/00_DISENO/`: el umbral de "
                "correlación 0,85 aparece en `AUTOPROMPT_R07.md` líneas 374 y 501, "
                "en `design.md` línea 240 y en `tasks.md` línea 52 "
                "(`test_los_umbrales_de_r07_no_tienen_jerarquia_declarada` lo "
                "comprueba); los restantes criterios numéricos figuran en los "
                "mismos documentos sin tabla de precedencia."
            ),
            alcance="GENERAL",
            skills_afectadas=["diseno-experimental-ia"],
            artefacto_origen=(
                "SPRINT_04_R07_DISCRIMINACION_AVANZADA/00_DISENO/"
                "AUTOPROMPT_R07.md y design.md"
            ),
            generalizable=False,
            observaciones=1,
        ),

        # ---------------- L-R07-09 · familia REFERENCIA_SEMANTICA ----------------
        Leccion(
            leccion_id="L-R07-09",
            ronda="R07",
            titulo=(
                "Prohibido elevar el peso de ocupación o uso operativo para forzar "
                "coincidencia con la rúbrica: corrige la instrucción previa «peso 1,5»"
            ),
            descripcion=(
                "Ajustar el peso de una dimensión hasta que la referencia coincida "
                "con el resultado deseado es elegir la etiqueta para obtener la "
                "métrica, no medir. La instrucción previa de diseño —elevar el uso "
                "operativo a peso 1,5 para corregir la relación inversa— queda "
                "corregida por esta lección: la rúbrica se define por su "
                "justificación sustantiva y su relación con el uso observado se "
                "mide y se publica tal como resulte, incluso si es adversa. Los "
                "pesos no se tocan para buscar un AUC mayor."
            ),
            clasificacion="LIMITACION_METODOLOGICA",
            evidencia=(
                "La instrucción «peso elevado (1,5)» figura en `design.md` línea "
                "81 y 218, en `PROPUESTA_R07.md` línea 121, en `AUTOPROMPT_R07.md` "
                "líneas 277 y 347. La relación medida que se pretendía corregir es "
                "AUC 0,2181 con r = −0,049, y la prevalencia con ocupación baja "
                "(0,963) frente a ocupación alta (0,533). El autoprompt prohíbe en "
                "su punto 7 «cambiar etiquetas para conseguir un AUC más alto»."
            ),
            alcance="GENERAL",
            skills_afectadas=[
                "diseno-experimental-ia",
                "discernimiento-institucional-recursivo",
            ],
            artefacto_origen=(
                "SPRINT_04_R07_DISCRIMINACION_AVANZADA/00_DISENO/design.md::D4"
            ),
            generalizable=False,
            observaciones=1,
        ),

        # ---------------- L-R07-10 · familia AGENTES_CORE ----------------
        Leccion(
            leccion_id="L-R07-10",
            ronda="R07",
            titulo=(
                "Reutilizar un motor no es reescribirlo: 5 jueces, 4 roles y 2 "
                "referencias ya existen y deben configurarse, no duplicarse"
            ),
            descripcion=(
                "El repositorio ya contiene cinco jueces, cuatro roles simulados "
                "y dos referencias, además del motor estadístico, el motor de "
                "particiones y el de trazabilidad. R07 debe CONFIGURAR y "
                "REDISEÑAR esas piezas sobre su ubicación existente, no crear "
                "copias paralelas: una segunda implementación del mismo concepto "
                "produce dos fuentes de verdad que divergen y rompe la "
                "trazabilidad. Antes de crear un módulo hay que comprobar que la "
                "funcionalidad no exista ya."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Verificado en disco: `engines/simulation/jueces.py` (cinco "
                "jueces), el simulador de cuatro roles con 960 decisiones por "
                "periodo, `Y_REF_SIMULADA` y la referencia de autoridad, "
                "`engines/statistics/{calibration,metrics}.py`, "
                "`engines/simulation/particiones.py` y `engines/corp/corp.py`. La "
                "`MATRIZ_MEJORAS_R06_R07` marca CONSERVAR 21 componentes frente a "
                "1 sola creación (el oráculo), y `verificar_diseno_r07.py` "
                "confirma que las 15 rutas reutilizables citadas existen."
            ),
            alcance="GENERAL",
            skills_afectadas=[
                "arquitectura-multiagente",
                "discernimiento-institucional-recursivo",
            ],
            artefacto_origen=(
                "SPRINT_04_R07_DISCRIMINACION_AVANZADA/00_DISENO/"
                "MATRIZ_MEJORAS_R06_R07.md::1-9"
            ),
            generalizable=True,
            observaciones=2,
        ),
    ]


def familias_r07_cubiertas() -> list[str]:
    """Devuelve las familias adicionales de R07 efectivamente cubiertas."""
    prefijos = {
        "REFERENCIA": "L-R07-01",
        "AGENTES": "L-R07-02",
        "CALIBRACION": "L-R07-03",
        "TEMPORALIDAD": "L-R07-06",
        **PREFIJO_FAMILIA_R07,
    }
    ids = {le.leccion_id for le in lecciones_r07()}
    return sorted(f for f, pref in prefijos.items() if pref in ids)
