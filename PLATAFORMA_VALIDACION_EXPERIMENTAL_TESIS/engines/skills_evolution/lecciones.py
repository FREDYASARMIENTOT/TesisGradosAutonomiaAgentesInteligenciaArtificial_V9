"""Catálogo de lecciones aprendidas de R01–R06.

Cada lección se extrae de una **fuente documental o de una medición**, no de un
resumen de conversación. El campo ``evidencia`` cita el artefacto o la cifra que la
respalda; una lección sin evidencia no supera :func:`validar_leccion`.

Las diez familias que el enunciado del Sprint 03 exige están cubiertas y se
identifican con el prefijo de su familia.
"""

from __future__ import annotations

from .motor import CLASIFICACIONES, Leccion

#: Las diez familias de lecciones exigidas.
FAMILIAS: dict[str, str] = {
    "UNIDAD": "Unidad de análisis y granularidad",
    "EVIDENCIA": "Evidencia ausente frente a evidencia negativa",
    "REFERENCIA": "Referencias independientes y no circulares",
    "TEMPORALIDAD": "Temporalidad de las evidencias",
    "CALIBRACION": "Calibración probabilística",
    "PAV": "PAV, regresión isotónica y sus límites",
    "CORP": "CORP y métricas complementarias",
    "BOOTSTRAP": "Bootstrap y estructura de dependencia",
    "AGENTES": "Mejora y diversidad de agentes",
    "GENERALIZACION": "Generalidad estructural frente a generalización empírica",
}


def lecciones_r01_r06() -> list[Leccion]:
    """Devuelve el catálogo de lecciones extraídas de R01 a R06."""
    return [
        # ---------------- Familia UNIDAD ----------------
        Leccion(
            leccion_id="L-UNIDAD-001",
            ronda="R01-R06",
            titulo="La unidad de análisis se define antes de calcular métricas",
            descripcion=(
                "Las filas de un archivo exportado no son unidades independientes. "
                "En oferta académica la unidad es (Periodo, Id. Asignatura, Grupo). "
                "Confundir filas con unidades infla el tamaño de muestra y produce "
                "pseudorreplicación."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Medido en R06: 31.946 filas de 2026-1S corresponden a 4.274 "
                "unidades; 7.027 filas de 2026-1E a 2.123 unidades. La inflación "
                "nominal es de 7,5x y 3,3x respectivamente."
            ),
            alcance="GENERAL",
            skills_afectadas=["discernimiento-institucional-recursivo"],
            artefacto_origen=(
                "SPRINT_03_R06.../03_RESULTADOS/PASO_01_UNIDAD_ANALITICA_R06.json"
            ),
            generalizable=True,
            observaciones=6,
        ),
        Leccion(
            leccion_id="L-UNIDAD-002",
            ronda="R06",
            titulo="El tamaño efectivo se declara junto al tamaño nominal",
            descripcion=(
                "Cuando varias filas pertenecen a la misma unidad, el tamaño "
                "efectivo de la muestra es el número de unidades, no el de filas. "
                "Publicar sólo el nominal induce a confiar en una precisión que no "
                "existe."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "R06 declara tamaño efectivo por partición y advierte que si la "
                "inflación supera 1,0 los intervalos deben calcularse con bootstrap "
                "por grupos."
            ),
            alcance="GENERAL",
            skills_afectadas=[
                "discernimiento-institucional-recursivo", "estadistica-bootstrap"
            ],
            artefacto_origen="engines/statistics/metrics.py::tamano_efectivo",
            generalizable=True,
            observaciones=2,
        ),

        # ---------------- Familia EVIDENCIA ----------------
        Leccion(
            leccion_id="L-EVIDENCIA-001",
            ronda="R01-R06",
            titulo="La ausencia de un dato no es evidencia negativa",
            descripcion=(
                "Que la fuente no informe un campo no demuestra incumplimiento. "
                "Debe distinguirse evidencia positiva, negativa, ausente, "
                "contradictoria, insuficiente y no verificable. Un cero donde no "
                "hay dato es una afirmación falsa."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Medido en R06: 40,27 % de las unidades de 2026-1S y 60,86 % de "
                "2026-1E no declaran docente. R05 ya había corregido el defecto de "
                "tratar la ausencia como incumplimiento."
            ),
            alcance="GENERAL",
            skills_afectadas=["discernimiento-institucional-recursivo"],
            artefacto_origen=(
                "PLATAFORMA.../app/services/r05_ejecutor.py::_extraer_evidencias"
            ),
            generalizable=True,
            observaciones=6,
        ),
        Leccion(
            leccion_id="L-EVIDENCIA-002",
            ronda="R06",
            titulo="Los componentes de evidencia deben tener varianza",
            descripcion=(
                "Un juez construido sobre indicadores binarios casi constantes "
                "produce una señal sin varianza: no discrimina y además destruye la "
                "calibración. Antes de calibrar hay que verificar que la señal "
                "varíe entre unidades."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Medido en R06 sobre 240 unidades reales: `area_presente` 100 % "
                "verdadero, `creditos_presentes` 100 %, `capacidad_presente` 100 %, "
                "`tiene_aula` 100 % falso, `sobrecupo` 100 % falso. Tres de los "
                "cinco jueces producían sólo 2 valores distintos. Tras incorporar "
                "evidencia continua pasaron a 38, 22, 72, 29 y 65 valores distintos."
            ),
            alcance="GENERAL",
            skills_afectadas=[
                "discernimiento-institucional-recursivo", "calibracion-pav-corp"
            ],
            artefacto_origen=(
                "SPRINT_03_R06.../03_RESULTADOS/RESULTADOS_JUECES_R06.json"
            ),
            generalizable=True,
            observaciones=2,
        ),

        # ---------------- Familia REFERENCIA ----------------
        Leccion(
            leccion_id="L-REFERENCIA-001",
            ronda="R01-R05",
            titulo="La referencia no puede depender de las predicciones evaluadas",
            descripcion=(
                "Si la etiqueta de referencia se construye desde las predicciones "
                "del algoritmo que se evalúa, la evaluación es circular y el "
                "resultado, vacío. La independencia debe verificarse por prueba "
                "automatizada, no por declaración."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "R06 implementa `verificar_no_circularidad`, que reconstruye la "
                "referencia sin acceso a los jueces y comprueba que coincide. "
                "Resultado publicado: PASA."
            ),
            alcance="GENERAL",
            skills_afectadas=["discernimiento-institucional-recursivo"],
            artefacto_origen=(
                "SPRINT_03_R06.../03_RESULTADOS/VERIFICACIONES_R06.json"
            ),
            generalizable=True,
            observaciones=6,
        ),
        Leccion(
            leccion_id="L-REFERENCIA-002",
            ronda="R05-R06",
            titulo="Una simulación no es validación humana y debe rotularse",
            descripcion=(
                "Cuando no existen evaluadores humanos autorizados, la salida "
                "honesta es declarar la carencia y, si se simula, rotular la "
                "simulación en cada artefacto. Presentar una simulación como "
                "evaluación de funcionarios reales es una declaración falsa."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "R05 declaró EVALUACION_HUMANA_NO_DISPONIBLE. R06 construyó "
                "Y_REF_SIMULADA y exige `es_simulacion = true` en cada decisión, "
                "con `validar_trazabilidad` verificándolo."
            ),
            alcance="GENERAL",
            skills_afectadas=[
                "discernimiento-institucional-recursivo",
                "evaluacion-humana-agentes-hitl",
            ],
            artefacto_origen="engines/simulation/contratos.py",
            generalizable=True,
            observaciones=2,
        ),

        # ---------------- Familia REFERENCIA ----------------
        Leccion(
            leccion_id="L-REFERENCIA-003",
            ronda="R06",
            titulo="Una referencia derivada de un rol hace circular la comparación de flujos",
            descripcion=(
                "Si la etiqueta de referencia es función determinista de la decisión "
                "de un rol, entonces cualquier flujo que use ese mismo rol queda "
                "evaluado contra su propia salida. La comparación de flujos deja de "
                "ser informativa: el flujo que reproduce al rol gana por "
                "construcción, y el que se aparta de él pierde por construcción."
            ),
            clasificacion="LIMITACION_METODOLOGICA",
            evidencia=(
                "Medido en R06 y confirmado por auditoría adversarial: "
                "`Y_ref_simulada` es función determinista de la decisión de la "
                "AUTORIDAD_COMPETENTE en 240/240 unidades de 2026-1S y 240/240 de "
                "2026-1E. H-SIM pondera la probabilidad de la autoridad con peso "
                "0,35 y H+A la sustituye directamente al remitir. La comparación de "
                "los tres flujos está por tanto predeterminada por construcción, y "
                "el orden se invierte entre periodos."
            ),
            alcance="GENERAL",
            skills_afectadas=[
                "diseno-experimental-ia",
                "discernimiento-institucional-recursivo",
            ],
            artefacto_origen=(
                "08_AUDITORIA/AUDITORIA_ADVERSARIAL_R06.md::R06-A12-06"
            ),
            generalizable=True,
            observaciones=2,
        ),
        Leccion(
            leccion_id="L-REFERENCIA-004",
            ronda="R06",
            titulo="Un calibrador degenerado no produce azar: produce colapso",
            descripcion=(
                "Un AUC exactamente igual a 0,5 acompañado de una interpretación de "
                "'discriminación equivalente al azar' es indistinguible de un "
                "calibrador que colapsó a una constante. Debe distinguirse el azar "
                "genuino del colapso, y un calibrador degenerado debe declararse "
                "NO_CALIBRABLE y publicar la discriminación sobre la señal cruda."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Hallazgo crítico de auditoría `R06-A04-07-2026-1E-J4`: el "
                "calibrador de J4 en 2026-1E quedó en un único bloque constante que "
                "asignó la misma probabilidad a 45/45 unidades, y el informe publicó "
                "AUC = 0,5 con la interpretación de azar."
            ),
            alcance="GENERAL",
            skills_afectadas=["calibracion-pav-corp", "evaluacion-adversarial"],
            artefacto_origen=(
                "08_AUDITORIA/AUDITORIA_ADVERSARIAL_R06.md::R06-A04-07"
            ),
            generalizable=True,
            observaciones=2,
        ),
        Leccion(
            leccion_id="L-REFERENCIA-005",
            ronda="R06",
            titulo="El AUC no puede cambiar bajo una transformación monótona",
            descripcion=(
                "La calibración isotónica es monótona no decreciente, de modo que no "
                "puede alterar el orden de las predicciones y, por tanto, no puede "
                "cambiar el AUC. Una variación apreciable del AUC tras calibrar "
                "señala un defecto de implementación, no una mejora."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Hallazgo de auditoría `R06-A06-01-2026-1E-J1`: el AUC de J1 pasó de "
                "0,315 a 0,385 tras la calibración (Δ=0,07), lo que es "
                "matemáticamente imposible bajo una transformación estrictamente "
                "monótona y delata empates introducidos por la escalera. En 2026-1S "
                "el combinado sí cumple la invariancia (0,531136 en ambos casos)."
            ),
            alcance="GENERAL",
            skills_afectadas=["calibracion-pav-corp", "evaluacion-adversarial"],
            artefacto_origen=(
                "08_AUDITORIA/AUDITORIA_ADVERSARIAL_R06.md::R06-A06-01"
            ),
            generalizable=True,
            observaciones=2,
        ),
        Leccion(
            leccion_id="L-REFERENCIA-006",
            ronda="R06",
            titulo="La regularización declarada debe ser operante, no sólo publicada",
            descripcion=(
                "Declarar una regularización que en la práctica no actúa es peor que "
                "no declararla: crea la impresión de un control que no existe. Debe "
                "publicarse cuántas veces actuó y, si nunca actuó, declararlo como "
                "parámetro inoperante en esa muestra."
            ),
            clasificacion="ERROR_DE_IMPLEMENTACION",
            evidencia=(
                "Hallazgo de auditoría `R06-A11-04`: en ambos periodos "
                "`n_min_bloque` se seleccionó como 0 y `fusiones = 0`, de modo que la "
                "regularización por tamaño mínimo de bloque **nunca actuó**. La "
                "corrección que sí operó fue la acotación de Laplace (4 niveles en "
                "2026-1S, 8 en 2026-1E)."
            ),
            alcance="GENERAL",
            skills_afectadas=["calibracion-pav-corp", "evaluacion-adversarial"],
            artefacto_origen=(
                "08_AUDITORIA/AUDITORIA_ADVERSARIAL_R06.md::R06-A11-04"
            ),
            generalizable=True,
            observaciones=2,
        ),
        Leccion(
            leccion_id="L-REFERENCIA-007",
            ronda="R06",
            titulo="El criterio de aceptación no puede evaluarse sobre la partición reservada",
            descripcion=(
                "Si la decisión de aceptar o rechazar una mejora se toma usando la "
                "misma partición sobre la que se mide, esa partición deja de estar "
                "reservada. El criterio debe resolverse sobre VALIDATION y reservar "
                "TEST para la verificación final, publicada como tal."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Hallazgo de auditoría `R06-A03-07`: la aceptación de R06A se decide "
                "sobre el Brier y el ECE de TEST, de modo que TEST participa en la "
                "decisión de promoción. R06A y R06 se comparan legítimamente, pero la "
                "promoción consume la reserva."
            ),
            alcance="GENERAL",
            skills_afectadas=["diseno-experimental-ia", "calibracion-pav-corp"],
            artefacto_origen=(
                "08_AUDITORIA/AUDITORIA_ADVERSARIAL_R06.md::R06-A03-07"
            ),
            generalizable=True,
            observaciones=2,
        ),
        Leccion(
            leccion_id="L-REFERENCIA-008",
            ronda="R06",
            titulo="Superar la línea base constante es la condición mínima de utilidad",
            descripcion=(
                "Con prevalencia extrema, la constante trivial es un predictor "
                "fuerte. Un algoritmo que no la supera en calibración no aporta "
                "valor práctico, por muy bajo que sea su ECE absoluto."
            ),
            clasificacion="LIMITACION_METODOLOGICA",
            evidencia=(
                "Hallazgos de auditoría `R06-A04-05` y `R06-A04-06`: en 2026-1E el "
                "Brier del combinado (0,1019) no supera la constante trivial "
                "(0,0989), y el ECE es peor que el de la constante **en ambos "
                "periodos** (0,0102 frente a 0,0093 en 2026-1S)."
            ),
            alcance="GENERAL",
            skills_afectadas=["calibracion-pav-corp", "diseno-experimental-ia"],
            artefacto_origen=(
                "08_AUDITORIA/AUDITORIA_ADVERSARIAL_R06.md::R06-A04-05"
            ),
            generalizable=True,
            observaciones=2,
        ),
        Leccion(
            leccion_id="L-REFERENCIA-009",
            ronda="R06",
            titulo="El árbol de trabajo debe congelarse durante la auditoría",
            descripcion=(
                "Regenerar artefactos mientras se auditan impide distinguir un "
                "hallazgo real de un artefacto de una corrida obsoleta, y hace "
                "irreproducible el veredicto del auditor."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Advertencia de auditoría de R06: los resultados de 2026-1S se "
                "regeneraron durante la auditoría (77 KB a 258 KB; Brier 0,1578 a "
                "0,1498) y la ruta de 2026-1E se aplanó en paralelo."
            ),
            alcance="GENERAL",
            skills_afectadas=["evaluacion-adversarial", "trazabilidad-evidencias-institucionales"],
            artefacto_origen=(
                "08_AUDITORIA/AUDITORIA_ADVERSARIAL_R06.md (advertencia al lead)"
            ),
            generalizable=True,
            observaciones=2,
        ),
        Leccion(
            leccion_id="L-REFERENCIA-010",
            ronda="R06",
            titulo="Una prueba que no reproduce el defecto no demuestra la corrección",
            descripcion=(
                "Declarar un defecto como corregido exige una prueba de regresión "
                "que falle si el defecto reaparece. La prueba debe construirse sobre "
                "el mecanismo del defecto, no sobre el resultado agregado."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Hallazgo de auditoría: el PAV puro, ejecutado sobre los datos "
                "actuales, **sí** vuelve a emitir un nivel de probabilidad 1,0, de "
                "modo que la prueba de regresión de la acotación de Laplace debe "
                "verificar el mecanismo (la escalera no emite 0 ni 1) y no sólo el "
                "Log Loss agregado."
            ),
            alcance="GENERAL",
            skills_afectadas=["evaluacion-adversarial"],
            artefacto_origen=(
                "08_AUDITORIA/AUDITORIA_ADVERSARIAL_R06.md (prueba de regresión)"
            ),
            generalizable=True,
            observaciones=2,
        ),

        Leccion(
            leccion_id="L-REFERENCIA-011",
            ronda="R06",
            titulo="Colapso del calibrador y rango estrecho son cosas distintas",
            descripcion=(
                "Un calibrador puede ser degenerado de dos maneras que exigen "
                "respuestas opuestas: **colapso** (un único nivel, o demasiado pocos "
                "bloques) no aporta nada y debe sustituirse por la señal cruda; "
                "**rango estrecho** sí calibra correctamente dentro del rango que la "
                "señal permite, pero no puede separar unidades que la señal de "
                "entrada no separa. Confundirlos lleva a descartar un calibrador "
                "válido o a aceptar uno vacío."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Medido en R06 (2026-1S): el calibrador del algoritmo combinado "
                "cubre un rango de sólo 0,076 (niveles de 0,8125 a 0,8889) y sin "
                "embargo **mejora el ECE de 0,1872 a 0,0102**. Declararlo "
                "`NO_CALIBRABLE` habría descartado un calibrador que funciona; "
                "declararlo `CALIBRABLE` sin más habría ocultado que el algoritmo no "
                "puede discriminar más de lo que su señal permite."
            ),
            alcance="GENERAL",
            skills_afectadas=["calibracion-pav-corp"],
            artefacto_origen=(
                "03_RESULTADOS/RESULTADOS_PAV_R06.json::degeneracion.tipo"
            ),
            generalizable=True,
            observaciones=2,
        ),
        Leccion(
            leccion_id="L-REFERENCIA-012",
            ronda="R06",
            titulo="La reconstrucción de bloques debe agrupar por nivel, no por x",
            descripcion=(
                "La escalera de PAV tiene varios puntos de x con el mismo nivel de "
                "y: un bloque isotónico abarca un rango de probabilidad cruda, no un "
                "punto. Además, `transformar` interpola linealmente, de modo que casi "
                "ningún valor calibrado coincide exactamente con un nivel. Agrupar "
                "por x o comparar con tolerancia produce tablas que no suman el total "
                "y frecuencias no monótonas imposibles en PAV."
            ),
            clasificacion="ERROR_DE_IMPLEMENTACION",
            evidencia=(
                "Medido en R06: con una escalera de 18 niveles, la reconstrucción "
                "por comparación exacta asignaba **9 de 400** observaciones y la "
                "agrupación por x publicaba niveles duplicados y frecuencias "
                "invertidas (0,2222 seguido de 0,1667). Tras agrupar por nivel, los "
                "bloques cubren 46/46 y 147/147 observaciones sin residuo."
            ),
            alcance="GENERAL",
            skills_afectadas=["calibracion-pav-corp", "evaluacion-adversarial"],
            artefacto_origen=(
                "app/services/r06_calibracion.py::bloques_isotonicos"
            ),
            generalizable=True,
            observaciones=2,
        ),

        # ---------------- Familia TEMPORALIDAD ----------------
        Leccion(
            leccion_id="L-TEMPORAL-001",
            ronda="R06",
            titulo="La evidencia posterior no puede usarse como si fuera previa",
            descripcion=(
                "Los inscritos se conocen después de publicar la oferta. Usarlos "
                "como información disponible al construirla es fuga temporal. Debe "
                "separarse evidencia anterior, contemporánea y posterior, y "
                "filtrarla por rol."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "R06 clasifica cada evidencia como PREVIA, POSTERIOR, AUSENTE o "
                "INFERIDA, y el motor filtra por rol: sólo la autoridad competente "
                "puede ver el expediente posterior."
            ),
            alcance="GENERAL",
            skills_afectadas=["discernimiento-institucional-recursivo"],
            artefacto_origen=(
                "SPRINT_03_R06.../03_RESULTADOS/PASO_02_EVIDENCIAS_R06.json"
            ),
            generalizable=True,
            observaciones=2,
        ),
        Leccion(
            leccion_id="L-TEMPORAL-002",
            ronda="R06",
            titulo="La inscripción es evidencia de uso, no de calidad ni aprobación",
            descripcion=(
                "Que los estudiantes se inscriban demuestra que la oferta tuvo uso "
                "operativo. No demuestra calidad ni constituye aprobación "
                "institucional. Las notas serían evidencia posterior de actividad "
                "académica, no una decisión administrativa."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "R06 registra la respuesta de estudiantes como "
                "`es_evidencia_posterior = true` con la interpretación declarada, y "
                "el juez J5 puntúa uso operativo sin convertirlo en calidad."
            ),
            alcance="GENERAL",
            skills_afectadas=["discernimiento-institucional-recursivo"],
            artefacto_origen="app/services/r06_adaptador_oferta.py",
            generalizable=True,
            observaciones=2,
        ),

        # ---------------- Familia CALIBRACION ----------------
        Leccion(
            leccion_id="L-CALIBRACION-001",
            ronda="R05",
            titulo="Calibración y discriminación son propiedades distintas",
            descripcion=(
                "Una mejora del ECE o del Brier no implica mejora del AUC. La "
                "calibración isotónica es una transformación monótona y no puede "
                "cambiar el orden de las predicciones. Ambas se publican por "
                "separado."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Medido en R06: el AUC del algoritmo combinado es 0,531136 antes y "
                "0,531136 después de calibrar, exactamente idéntico, mientras el "
                "ECE pasa de 0,1872 a 0,0102. La coincidencia exacta verifica la "
                "correctitud de la implementación."
            ),
            alcance="GENERAL",
            skills_afectadas=["calibracion-pav-corp", "estadistica-bootstrap"],
            artefacto_origen=(
                "SPRINT_03_R06.../03_RESULTADOS/RESULTADOS_PAV_R06.json"
            ),
            generalizable=True,
            observaciones=2,
        ),
        Leccion(
            leccion_id="L-CALIBRACION-002",
            ronda="R06",
            titulo="Toda medida de calibración se publica con su línea base constante",
            descripcion=(
                "Con prevalencia extrema, predecir siempre la prevalencia obtiene "
                "un Brier bajo sin aportar información. Sin la línea base constante "
                "al lado, un Brier bajo parece un logro cuando puede no serlo."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Medido en R06 (2026-1S, TEST): el algoritmo calibrado obtiene "
                "Brier 0,1285 y la constante trivial 0,1291; en ECE el algoritmo "
                "obtiene 0,0116 y la constante 0,0093. El algoritmo NO supera la "
                "constante en ECE. Se publica."
            ),
            alcance="GENERAL",
            skills_afectadas=["calibracion-pav-corp"],
            artefacto_origen=(
                "SPRINT_03_R06.../03_RESULTADOS/RESULTADOS_CORP_R06.json"
            ),
            generalizable=True,
            observaciones=2,
        ),

        # ---------------- Familia PAV ----------------
        Leccion(
            leccion_id="L-PAV-001",
            ronda="R05-R06",
            titulo="PAV se ajusta exclusivamente con TRAIN y se congela",
            descripcion=(
                "Ajustar el calibrador con la partición de evaluación invalida la "
                "evaluación fuera de muestra. La restricción debe imponerse en el "
                "código, no confiarse a la disciplina del analista."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "`ajustar_pav` lanza ErrorDeContrato si la partición no es TRAIN o "
                "VALIDATION. R06 añade `verificar_test_reservado`, que comprueba "
                "que ninguna unidad de TEST participó en el ajuste: PASA."
            ),
            alcance="GENERAL",
            skills_afectadas=["calibracion-pav-corp"],
            artefacto_origen="engines/statistics/calibration.py::ajustar_pav",
            generalizable=True,
            observaciones=2,
        ),
        Leccion(
            leccion_id="L-PAV-002",
            ronda="R06",
            titulo="PAV no garantiza mejorar fuera de muestra",
            descripcion=(
                "Un calibrador isotónico ajustado con pocos datos puede producir "
                "bloques que memorizan el ruido y empeorar el resultado en TEST. La "
                "calibración no es una mejora automática."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Medido en R06, primera ejecución: el Brier del combinado en TEST "
                "empeoró de 0,1346 a 0,2110 y el Log Loss de 0,4428 a 4,1156, "
                "porque el calibrador produjo un bloque con n=2 mapeado a 0,955."
            ),
            alcance="GENERAL",
            skills_afectadas=["calibracion-pav-corp"],
            artefacto_origen=(
                "SPRINT_03_R06.../03_RESULTADOS/RESULTADOS_PAV_R06.json"
                "::comparacion_pav_puro_vs_regularizado"
            ),
            generalizable=True,
            observaciones=2,
        ),
        Leccion(
            leccion_id="L-PAV-003",
            ronda="R06",
            titulo="El calibrador no debe emitir probabilidades 0 ni 1",
            descripcion=(
                "Una probabilidad de 0 o 1 afirma certeza absoluta que ninguna "
                "evidencia finita sostiene, y su tratamiento numérico produce "
                "errores extremos fuera de muestra. Debe acotarse con un suavizado "
                "declarado, derivado del tamaño del bloque de ajuste."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Medido en R06: un nivel de 1,0 con una sola observación negativa "
                "llevó el Log Loss de J5 de 0,4681 a 3,1769 y el de J4 de 0,4734 a "
                "1,1255. Con el suavizado de Laplace (k+1)/(n+2) quedaron en 0,5809 "
                "y 0,4610. En 2026-1E la comparación directa da Log Loss 1,7818 "
                "(PAV puro) frente a 0,3649 (regularizado)."
            ),
            alcance="GENERAL",
            skills_afectadas=["calibracion-pav-corp"],
            artefacto_origen=(
                "SPRINT_03_R06.../03_RESULTADOS_2026_1E/RESULTADOS_PAV_R06.json"
            ),
            generalizable=True,
            observaciones=2,
        ),
        Leccion(
            leccion_id="L-PAV-004",
            ronda="R06",
            titulo="Los bloques pequeños se identifican, no se ocultan",
            descripcion=(
                "Un bloque isotónico con pocas observaciones produce una frecuencia "
                "observada inestable. Ocultarlo hace creer que la calibración es "
                "más fina de lo que la evidencia sostiene."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "R06 publica `bloque_pequeno` cuando n < 5 y lo advierte en las "
                "advertencias del informe. En la primera ejecución el calibrador "
                "del combinado tuvo 2 de 5 bloques pequeños."
            ),
            alcance="GENERAL",
            skills_afectadas=["calibracion-pav-corp"],
            artefacto_origen="app/services/r06_calibracion.py::bloques_isotonicos",
            generalizable=True,
            observaciones=2,
        ),

        # ---------------- Familia CORP ----------------
        Leccion(
            leccion_id="L-CORP-001",
            ronda="R05-R06",
            titulo="No llamar CORP a una curva de confiabilidad genérica",
            descripcion=(
                "CORP exige el procedimiento correspondiente: tabla de "
                "confiabilidad, descomposición del Brier, resolución, incertidumbre "
                "y línea base. Una curva sin descomposición no es CORP."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "R06 publica tabla de confiabilidad por bloque, descomposición de "
                "Murphy con su término de agrupamiento, y la línea base constante. "
                "La identidad se verifica: residuo publicado por juez."
            ),
            alcance="GENERAL",
            skills_afectadas=["calibracion-pav-corp"],
            artefacto_origen="engines/corp/corp.py",
            generalizable=True,
            observaciones=2,
        ),
        Leccion(
            leccion_id="L-CORP-002",
            ronda="R06",
            titulo="Una métrica no aplicable se declara, nunca se publica como cero",
            descripcion=(
                "El AUC exige ambas clases. Con una sola clase presente no está "
                "definido: debe declararse no aplicable con su motivo. Publicar un "
                "cero o un 0,5 en su lugar es una afirmación falsa."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "`auc_con_aplicabilidad` devuelve `aplicable=False` y "
                "`motivo_no_aplicable` con el recuento de clases. En R06 ambas "
                "clases estuvieron presentes en TEST de ambos periodos, por lo que "
                "el AUC sí se calculó (0,5311 en 2026-1S)."
            ),
            alcance="GENERAL",
            skills_afectadas=["calibracion-pav-corp", "estadistica-bootstrap"],
            artefacto_origen="app/services/r06_calibracion.py::auc_con_aplicabilidad",
            generalizable=True,
            observaciones=2,
        ),

        # ---------------- Familia BOOTSTRAP ----------------
        Leccion(
            leccion_id="L-BOOTSTRAP-001",
            ronda="R05-R06",
            titulo="El bootstrap respeta la unidad de remuestreo",
            descripcion=(
                "Remuestrear filas relacionadas como si fueran independientes "
                "produce intervalos demasiado estrechos. Con estructura agrupada "
                "debe usarse bootstrap agrupado por la unidad de análisis."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "R06 remuestrea unidades analíticas completas: 46 grupos "
                "independientes en 2026-1S con 1.000 réplicas. El módulo advierte "
                "cuando hay menos de 30 grupos."
            ),
            alcance="GENERAL",
            skills_afectadas=["estadistica-bootstrap"],
            artefacto_origen="app/services/r06_bootstrap.py::bootstrap_agrupado",
            generalizable=True,
            observaciones=2,
        ),
        Leccion(
            leccion_id="L-BOOTSTRAP-002",
            ronda="R06",
            titulo="Un intervalo que contiene el cero declara la mejora inconclusa",
            descripcion=(
                "Una mejora en el valor puntual no basta. Si el intervalo de "
                "confianza de la diferencia contiene el cero, la mejora no es "
                "distinguible del ruido y debe declararse no concluyente."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Medido en R06 (2026-1S): la mejora de R06A tiene Brier puntual "
                "0,1578→0,1360 con IC de la diferencia [−0,0505 · +0,0104], que "
                "contiene el cero. Decisión: MEJORA_RECHAZADA, conservando R06. En "
                "2026-1E el mismo criterio da MEJORA_ACEPTADA."
            ),
            alcance="GENERAL",
            skills_afectadas=["estadistica-bootstrap", "diseno-experimental-ia"],
            artefacto_origen=(
                "SPRINT_03_R06.../03_RESULTADOS/PASO_10_MEJORA_R06A.json"
            ),
            generalizable=True,
            observaciones=2,
        ),

        # ---------------- Familia AGENTES ----------------
        Leccion(
            leccion_id="L-AGENTES-001",
            ronda="R06",
            titulo="Cinco jueces que coinciden no aportan cinco juicios",
            descripcion=(
                "Una colección de agentes que produce prácticamente la misma "
                "probabilidad no aporta mayor discernimiento que uno solo. Debe "
                "verificarse la variabilidad, la correlación, el aporte individual y "
                "la saturación antes de tratar el conjunto como un comité."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "Medido en R06: tres de los cinco jueces producían sólo 2 valores "
                "distintos y 240 de 240 unidades como FAVORABLE; J5 saturaba en "
                "0,95 en 207 de 240 unidades. Tras el rediseño la varianza y la "
                "distribución de decisión difieren entre jueces."
            ),
            alcance="GENERAL",
            skills_afectadas=[
                "arquitectura-multiagente",
                "discernimiento-institucional-recursivo",
            ],
            artefacto_origen=(
                "SPRINT_03_R06.../03_RESULTADOS/RESULTADOS_JUECES_R06.json"
            ),
            generalizable=True,
            observaciones=2,
        ),
        Leccion(
            leccion_id="L-AGENTES-002",
            ronda="R06",
            titulo="Ninguna decisión se registra sin reglas que la sostengan",
            descripcion=(
                "Una decisión sin reglas aplicadas es una decisión sin "
                "justificación auditable. La obligación debe imponerse en el motor, "
                "no confiarse a la revisión manual."
            ),
            clasificacion="ERROR_DE_IMPLEMENTACION",
            evidencia=(
                "Medido en R06: `validar_trazabilidad` devolvió NO_CUMPLE con 1 "
                "decisión sin reglas de 960 (unidad 11210150::1, Secretaría "
                "Académica, rama de créditos iguales a cero). Se añadieron "
                "SIM-SA-005 y SIM-SA-006 y una guarda en el simulador. Tras la "
                "corrección: PASA."
            ),
            alcance="GENERAL",
            skills_afectadas=["arquitectura-multiagente"],
            artefacto_origen=(
                "SPRINT_03_R06.../03_RESULTADOS/VERIFICACIONES_R06.json"
            ),
            # Se observó UNA sola vez: la lección no se declara generalizable,
            # porque generalizar desde una única observación es precisamente el
            # error que el contrato de lecciones prohíbe. Queda como error de
            # implementación corregido y verificado, y podrá generalizarse cuando
            # se observe de nuevo en otra ronda.
            generalizable=False,
            observaciones=1,
        ),
        Leccion(
            leccion_id="L-AGENTES-003",
            ronda="R06",
            titulo="Proponer mejoras puede ser automático; aprobarlas no",
            descripcion=(
                "El motor puede generar propuestas de mejora sin intervención, pero "
                "la promoción de instrucciones metodológicas críticas exige "
                "aprobación humana explícita. Un cambio no es una mejora por estar "
                "implementado."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "El motor RIE declara `TIPOS_CRITICOS` y exige aprobación del "
                "investigador; `transicionar` rechaza la promoción a APROBADA sin "
                "pruebas, sin auditoría o sin aprobación cuando el tipo es crítico."
            ),
            alcance="GENERAL",
            skills_afectadas=["evaluacion-adversarial"],
            artefacto_origen="engines/skills_evolution/motor.py::transicionar",
            generalizable=True,
            observaciones=2,
        ),

        # ---------------- Familia GENERALIZACION ----------------
        Leccion(
            leccion_id="L-GENERALIZACION-001",
            ronda="R05-R06",
            titulo="Generalidad estructural no es generalización empírica",
            descripcion=(
                "Que un núcleo se ejecute sin el perfil de un dominio demuestra "
                "separación arquitectónica, no que el algoritmo funcione en otro "
                "dominio. Eso exigiría datos reales de un segundo dominio "
                "autorizado."
            ),
            clasificacion="REGLA_GENERALIZABLE",
            evidencia=(
                "R06 mantiene el núcleo en `engines/simulation` sin importar "
                "`app.services` ni `domain`, y declara explícitamente que sólo "
                "demuestra generalidad estructural."
            ),
            alcance="GENERAL",
            skills_afectadas=["discernimiento-institucional-recursivo"],
            artefacto_origen="engines/simulation/ (sin dependencias de dominio)",
            generalizable=True,
            observaciones=2,
        ),

        # ---------------- Lecciones específicas de dominio ----------------
        Leccion(
            leccion_id="L-DOMINIO-001",
            ronda="R05-R06",
            titulo="El nivel académico no existe como columna fiable en la oferta",
            descripcion=(
                "La fuente de oferta no provee una columna de nivel académico. El "
                "nivel se deriva de Nombre Area y la mayoría de las unidades queda "
                "INDETERMINADO. Cualquier partición por nivel debe declarar esa "
                "limitación."
            ),
            clasificacion="LIMITACION_METODOLOGICA",
            evidencia=(
                "Medido en R06: en 2026-1S, 4.030 de 4.274 unidades quedan "
                "INDETERMINADO (94,3 %), 241 PREGRADO y 3 MIXTO. En 2026-1E, 1.992 "
                "de 2.123 son POSGRADO y 123 INDETERMINADO."
            ),
            alcance="DOMINIO_OFERTA_ACADEMICA",
            skills_afectadas=["discernimiento-institucional-recursivo"],
            artefacto_origen=(
                "SPRINT_03_R06.../03_RESULTADOS/PASO_01_UNIDAD_ANALITICA_R06.json"
            ),
            generalizable=False,
            observaciones=2,
        ),
        Leccion(
            leccion_id="L-DOMINIO-002",
            ronda="R06",
            titulo="El sobrecupo se detecta fila a fila, no suma contra máximo",
            descripcion=(
                "Comparar la suma de inscritos de una unidad contra su capacidad "
                "máxima produce contradicciones espurias. La comparación correcta es "
                "fila a fila, que es como la fuente lo reporta."
            ),
            clasificacion="ERROR_DE_IMPLEMENTACION",
            evidencia=(
                "R05 corrigió el defecto tras generar 2.436 contradicciones "
                "espurias en 2026-1S cuando el informe oficial del CRM reporta 5 "
                "filas con inscritos sobre capacidad. R06 mide 5 filas, en línea "
                "con el informe oficial."
            ),
            alcance="DOMINIO_OFERTA_ACADEMICA",
            skills_afectadas=["discernimiento-institucional-recursivo"],
            artefacto_origen=(
                "PLATAFORMA.../app/services/r05_ejecutor.py::_detectar_contradiccion"
            ),
            generalizable=False,
            observaciones=2,
        ),
    ]


def verificar_catalogo() -> dict[str, object]:
    """Verifica que el catálogo cumpla el contrato de lecciones.

    La comprobación de familias usa un prefijo declarado por familia en lugar de
    derivarlo del identificador: ``L-TEMPORAL-001`` pertenece a la familia
    ``TEMPORALIDAD``, y derivarlo por texto daría un falso negativo. Un verificador
    que produce falsos negativos es tan dañino como uno que produce falsos
    positivos.
    """
    from .motor import validar_leccion

    #: Prefijo del identificador que corresponde a cada familia declarada.
    prefijo_de_familia = {
        "UNIDAD": "L-UNIDAD-",
        "EVIDENCIA": "L-EVIDENCIA-",
        "REFERENCIA": "L-REFERENCIA-",
        "TEMPORALIDAD": "L-TEMPORAL-",
        "CALIBRACION": "L-CALIBRACION-",
        "PAV": "L-PAV-",
        "CORP": "L-CORP-",
        "BOOTSTRAP": "L-BOOTSTRAP-",
        "AGENTES": "L-AGENTES-",
        "GENERALIZACION": "L-GENERALIZACION-",
    }

    lecciones = lecciones_r01_r06()
    resultados = [validar_leccion(le) for le in lecciones]
    invalidas = [r for r in resultados if not r["valida"]]

    cubiertas = {
        familia
        for familia, prefijo in prefijo_de_familia.items()
        if any(le.leccion_id.startswith(prefijo) for le in lecciones)
    }
    return {
        "n_lecciones": len(lecciones),
        "n_validas": len(lecciones) - len(invalidas),
        "n_invalidas": len(invalidas),
        "detalle_invalidas": invalidas,
        "familias_declaradas": sorted(FAMILIAS),
        "familias_cubiertas": sorted(cubiertas),
        "familias_faltantes": sorted(set(FAMILIAS) - cubiertas),
        "lecciones_por_familia": {
            familia: sum(
                1 for le in lecciones if le.leccion_id.startswith(prefijo)
            )
            for familia, prefijo in sorted(prefijo_de_familia.items())
        },
        "veredicto": (
            "PASA"
            if not invalidas and not (set(FAMILIAS) - cubiertas)
            else "NO_CUMPLE"
        ),
    }
