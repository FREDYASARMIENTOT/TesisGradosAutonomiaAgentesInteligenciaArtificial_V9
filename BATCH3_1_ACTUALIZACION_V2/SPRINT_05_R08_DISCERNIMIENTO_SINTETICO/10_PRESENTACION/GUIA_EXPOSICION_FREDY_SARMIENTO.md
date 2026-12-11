# GUÍA DE EXPOSICIÓN — PRESENTACIÓN DE DISCERNIMIENTO INSTITUCIONAL

**Presentador:** Fredy Alejandro Sarmiento Torres
**Director de tesis de grado:** Fabián Sánchez Salazar
**Duración objetivo:** 40–45 minutos (35 de exposición + 10 de discusión)
**Fecha:** 2026-12-11 · **Idioma:** español de Colombia (es-CO)

---

> **ADVERTENCIA QUE GOBIERNA ESTA GUÍA (corrección de 2026-12-11).** Una versión previa de
> esta guía presentaba el objetivo del 75 % como **alcanzado** (BA 0,7919). Esa cifra medía la
> señal **cruda**, no la cadena declarada. Corregido el defecto `p_decision ≠ p_calibrada`,
> **el objetivo NO se alcanza** (BA 0,7030). Las cifras de esta guía son las corregidas.
>
> **Esto no debilita la exposición: la fortalece.** Un trabajo que detecta su propio defecto
> metodológico, lo corrige, pierde el resultado favorable y lo publica, es más defendible que
> uno que conserva un número bonito obtenido midiendo la señal equivocada.

---

## 0. Advertencias que deben repetirse

Estas cuatro frases deben decirse en voz alta al menos una vez. No son formalismos:
protegen la tesis de una crítica legítima.

1. **Los resultados numéricos provienen de un mundo experimental sintético**, con supuestos
   generadores declarados. No son datos institucionales reales.
2. **No hubo evaluación humana.** La referencia usada es sintética. La referencia humana real
   requiere evaluadores autorizados y consentimiento, y todavía no existe.
3. **El sistema produce recomendaciones trazables, no aprobaciones.** La decisión
   institucional sigue siendo competencia de la autoridad correspondiente.
4. **El objetivo del 75 % no se alcanza con la cadena corregida.** Se declara abiertamente y
   se explica por qué: calibrar y discriminar entran en conflicto en esta señal.

---

## 1. Mapa de tiempos y foco

| Diap. | Tema | Tiempo | Foco |
|---|---|---:|---|
| 1 | Portada | 1 min | Encuadre y advertencia inicial |
| 2 | ¿Qué problema resolvemos? | 2 min | Registro ≠ contenido interpretado |
| 3 | Resultado que buscamos | 2 min | Discernimiento ≠ aprobación |
| 4 | Condiciones previas | 2 min | Documentado · relatado · no confirmado |
| 5 | Unidad de análisis | 3 min | Una unidad no es una fila |
| 6 | Proceso humano | 2 min | Cuatro actividades distintas |
| 7 | Vista de los diez pasos | 2 min | Diagrama de conjunto |
| **8** | **Flujo de técnicas, bucles y métricas** | **3 min** | **Los tres tipos de bucle** |
| **9** | **Técnicas y bucles internos por paso** | **3 min** | **Qué algoritmo opera en cada paso** |
| 10 | Flujos comparados | 3 min | A-IA 0,7941 · H-SIM 0,5000 |
| 11 | Cinco etapas: ejecutado y propuesto | 3 min | Paralelo hoy, encadenado propuesto |
| 12 | Paso 3 · Referencia | 3 min | Por qué sin referencia no hay medida |
| **13** | **Paso 4 · Los cinco jueces** | **3 min** | **Petición expresa del director** |
| **14** | **Paso 5 · Cadena probabilística** | **6 min** | **Diapositiva central** |
| **15** | **Cadena, CORP y Bootstrap** | **4 min** | **El hallazgo: PAV sube ECE y baja AUC** |
| 16 | Pasos 6 y 7 · PAV | 3 min | Calibrar ≠ discriminar |
| 17 | Para qué calibrar y qué es la incertidumbre | 4 min | Conceptos y su papel en la tesis |
| 18 | Paso 8 · CORP | 3 min | Correspondencia probabilidad–frecuencia |
| 19 | Paso 9 · Bootstrap | 3 min | Agrupado, no por filas |
| 20 | Paso 10 · Decisión | 3 min | Umbral → acción |
| **21** | **Cómo se llega al resultado** | **4 min** | **PAV → LOO → CORP → Bootstrap → decisión** |
| **22** | **Arquitectura de los artefactos** | **4 min** | **El discernimiento al centro y sus componentes** |
| **23** | **Qué aporta cada familia de métodos** | **2 min** | **Ningún método se usa sin explicarlo antes** |
| **24** | **Breve historia de los métodos** | **2 min** | **Nacieron en problemas y épocas distintas** |
| **25** | **AUC-ROC: qué mide** | **3 min** | **Ordena casos; NO mide calibración** |
| **26** | **ECE: confianza vs. observado** | **3 min** | **Error de calibración esperado** |
| **27** | **Brier Score y su descomposición** | **3 min** | **MCB − DSC + UNC** |
| **28** | **PAV: cómo funciona** | **4 min** | **Antes de usarlo en el paso 7** |
| **29** | **CORP: diagramas estables** | **3 min** | **Antes de usarlo en el paso 8** |
| **30** | **Bootstrap: cuánto varía** | **3 min** | **Antes de usarlo en el paso 9** |
| **31** | **LOO: dejando uno fuera** | **3 min** | **Documentado, sin cifras propias** |
| **32** | **Cómo se conectan los cuatro** | **3 min** | **Cuatro preguntas complementarias** |
| **33** | **Fuentes fundacionales** | **1 min** | **Referencias verificables** |
| 34 | Qué demuestra y qué falta | 3 min | Factibilidad ≠ validación |
| 35 | Preguntas para el director | 3 min | Abrir discusión |

**Principio de orden (el más importante de esta guía).** Los conceptos aparecen **antes** de
usarse. El bloque de **diapositivas 23 a 33 (MÉTODOS Y EVALUACIÓN)** explica qué es cada
técnica antes de que se mencione su resultado:

- **PAV** se explica en la **28**, y su resultado aparece en la 16 y la 21.
- **CORP** se explica en la **29**, y su resultado en la 18.
- **Bootstrap** se explica en la **30**, y su resultado en la 19.
- **AUC-ROC, ECE y Brier** se explican en las **25, 26 y 27**, antes de las métricas.

Si alguien pregunta «¿qué es PAV?» cuando se menciona en la diapositiva 16, la respuesta
completa está en la 28. **Nunca uses un término técnico antes de haberlo explicado.**

**Regla de oro:** las diapositivas **13, 14, 15, 21, 22 y 28–32** son las que el director
pidió explicar. Si el tiempo aprieta, recortar de las diapositivas 2, 4, 6 y 24 — **nunca**
de la 13, la 14, la 15, la 21, la 22 ni del bloque 28–32.

---

## 2. Guion por diapositiva

### Diapositiva 1 · Portada — 1 min

**Texto sugerido:**
> «Buenos días, profesor Fabián. Voy a explicarle cómo pretendo construir
> un algoritmo que examine contenido institucional, relacione evidencias, aplique reglas y
> estime la confiabilidad de sus propios juicios.
>
> Antes de empezar quiero hacer una advertencia: los números que verán provienen de un mundo
> experimental sintético. Los supuestos de ese mundo están declarados y el experimento es
> reproducible, pero no son datos de la Universidad ni evaluación humana real. Prefiero
> decirlo yo antes de que ustedes tengan que preguntarlo.»

**Concepto a transmitir:** encuadre honesto desde el inicio. Establece credibilidad.

---

### Diapositiva 2 · ¿Qué problema queremos resolver? — 2 min

**Texto sugerido:**
> «La Universidad no guarda solamente datos. Guarda decisiones respaldadas por evidencia y
> reglas. Cuando yo leo "Cálculo I, grupo 01, 3 créditos, aula 302", eso como fila no me dice
> nada. Pero si sé cuál es el plan, quién es el responsable, qué reglas aplican y qué
> evidencia lo respalda, entonces puedo decir si esa oferta es coherente o no.
>
> El propósito es reconstruir ese criterio funcional — no la personalidad de un directivo —
> para que un sistema inteligente pueda analizar contenido institucional.»

**Concepto:** la diferencia entre dato y contenido interpretado.

**Si preguntan «¿esto no es una base de datos bien hecha?»:** no. Una base de datos recupera
registros; el discernimiento evalúa si el conjunto de registros es coherente con las reglas.

---

### Diapositiva 3 · Resultado que buscamos — 2 min

**Texto sugerido:**
> «La salida es una trayectoria: contenido, evidencias, relaciones, reglas, juicio,
> probabilidad, calibración y decisión. Cada flecha es una transformación con insumos y
> productos identificables.
>
> Y quiero ser muy claro en esta distinción: el sistema puede decir "esta oferta es
> inconsistente y aquí está la evidencia". No puede decir "esta oferta queda aprobada". La
> aprobación requiere autoridad, y la autoridad no se delega a un algoritmo.»

**Concepto:** discernimiento como capacidad funcional ≠ aprobación institucional.

---

### Diapositiva 4 · Condiciones previas — 2 min

**Texto sugerido:**
> «Antes de ejecutar los diez pasos hacen falta estos insumos. Y hay un punto que quiero
> subrayar: la información no toda tiene la misma fuerza. Hay información documentada, que
> es verificable; información relatada, que es un indicio; y suposiciones no confirmadas.
>
> La distinción crítica está en la franja roja: reconstruir el proceso me da el mapa funcional
> y las reglas candidatas. Eso NO equivale a tener etiquetas humanas independientes para cada
> unidad con la que después voy a calibrar probabilidades. Son dos cosas distintas y
> confundirlas sería un error grave.»

**Concepto:** tres estados de información; reconstrucción ≠ etiquetas humanas.

---

### Diapositiva 5 · Unidad de análisis — 3 min

**Texto sugerido:**
> «La unidad de análisis es la tripleta periodo, asignatura, grupo. Es la unidad sobre la que
> una autoridad decide.
>
> El ejemplo es real, tomado de la ejecución: quince registros de diez circuitos de
> información distintos producen una sola unidad. Dos campos estaban ausentes y se conservaron
> ausentes — no se rellenaron con cero. Un docente quedó registrado como relación, no como un
> número.
>
> Y la advertencia de abajo: las inscripciones y la ocupación ocurren DESPUÉS de publicar la
> oferta. No pueden usarse como si hubieran estado disponibles antes de decidir.»

**Concepto:** una unidad analítica no es una fila; hay una guarda temporal.

**Si preguntan cómo se garantiza:** hay una guarda automática que se ejecuta en cada corrida,
clasifica cada evidencia como previa o posterior, y publica su veredicto.

---

### Diapositiva 6 · Proceso humano — 2 min

**Texto sugerido:**
> «Reconstruí la secuencia administrativa: coordinación, secretaría académica, registro y
> control, autoridad académica. No afirmo que todos los procesos usen exactamente esta
> secuencia.
>
> De la reconstrucción salen cinco productos: el mapa de actividades, los responsables, los
> documentos, las reglas candidatas y los puntos de control.
>
> Y hay cuatro actividades que quiero distinguir, porque son cuatro cosas diferentes:
> reconstruir el proceso, identificar las reglas, evaluar unidades concretas con personas, y
> validar formalmente con la institución. De esas cuatro, hoy están hechas las dos primeras.»

**Concepto:** separación de actividades metodológicas.

---

### Diapositiva 7 · Vista de los diez pasos — 2 min

**Texto sugerido:**
> «Estos son los diez pasos. No los voy a leer. Lo que quiero que vean es que están agrupados:
> los pasos 1 y 2 preparan los insumos; los 3, 4 y 5 construyen el juicio; los 6 y 7 protegen
> el experimento y calibran; los 8, 9 y 10 evalúan, cuantifican incertidumbre y deciden.
>
> Debajo de cada número hay una salida concreta. No son etapas administrativas: cada paso
> produce un objeto verificable que alimenta al siguiente.
>
> Ahora voy a detenerme en los pasos 3, 4 y sobre todo el 5, que es donde está la parte
> matemática.»

**Concepto:** los diez pasos son un pipeline, no una lista.

---

### Diapositiva 8 · Flujo de técnicas, bucles y métricas — 3 min

**Texto sugerido:**
> «Esta es la vista de conjunto: los diez pasos con sus técnicas y, sobre todo, con sus
> bucles.
>
> Lo primero es distinguir tres tipos de bucle, porque no son lo mismo. Los **bucles de
> procesamiento** recorren unidades, registros y agentes: son los pasos 1 a 5. Los **bucles de
> aprendizaje** comparan alternativas y ajustan: la selección del ensemble y la calibración
> PAV. Y los **bucles de evaluación** miden la calidad y la estabilidad del resultado: CORP y
> bootstrap.
>
> Quiero subrayar algo de estos últimos: CORP y bootstrap **no cambian la probabilidad de
> ninguna unidad**. Sirven para juzgar si el resultado merece confianza.
>
> La franja roja es una advertencia: esa flecha discontinua representa el ciclo de mejora, y
> **no todas esas mejoras se han ejecutado**. El rediseño de dos jueces, la reducción del
> colapso de bloques y la corrección del HITL siguen siendo trabajo futuro. No quiero que se
> lea como si ya estuvieran hechas.
>
> La idea que quiero que quede: los diez pasos no son diez operaciones aisladas. Forman un
> ciclo.»

**Concepto:** tres tipos de bucle; el ciclo de mejora está declarado, no ejecutado.

---

### Diapositiva 9 · Técnicas y bucles internos por paso — 3 min

**Texto sugerido:**
> «Esta diapositiva responde «¿qué técnica exactamente usa cada paso?». Y quiero mostrar que
> cada uno tiene un algoritmo identificable, no una caja negra: claves compuestas y
> deduplicación en el 1; linaje y reglas temporales en el 2; roles y adjudicación en el 3;
> oráculo con estados latentes en el 4; sistemas basados en reglas y evidencia en el 5;
> partición por grupos en el 6; regresión isotónica en el 7; fiabilidad y descomposición del
> Brier en el 8; remuestreo agrupado en el 9; umbrales y HITL en el 10.
>
> La columna de bucles es la que responde «¿dónde itera esto?». Hay seis bucles internos, no
> uno.
>
> Y me detengo en dos. El **bucle D**, la selección del ensemble: se prueban cinco métodos de
> combinación **solo con datos de desarrollo**, se selecciona uno, se congelan los pesos y no
> se consulta el conjunto de prueba. Ese «no consultar TEST» es lo que hace válida la
> evaluación. Y el **bucle E**, PAV: se itera fusionando bloques adyacentes hasta alcanzar
> monotonía, con promedio ponderado por tamaño. Quedaron 19 bloques.»

**Concepto:** cada paso tiene un algoritmo identificable y bucles propios.

---

### Diapositiva 10 · Los flujos comparados — 3 min

**Texto sugerido:**
> «Antes de entrar en los pasos, quiero que quede claro contra qué se compara el algoritmo.
>
> Comparo dos flujos de trabajo sobre **exactamente las mismas 764 unidades de prueba**, con
> el mismo contenido de entrada y la misma referencia independiente.
>
> El flujo **A-IA** son los cinco agentes especializados con el motor de discernimiento. El
> flujo **H-SIM** son los cuatro roles institucionales simulados.
>
> El resultado, medido en el conjunto de prueba: A-IA obtiene AUC 0,79 y H-SIM obtiene
> **0,50 exacto**. Un AUC de 0,5 significa que el flujo ordena los casos exactamente como el
> azar: **no discrimina nada**.
>
> Lo digo sin atenuación porque es un resultado negativo: los roles simulados, tal como están
> construidos hoy, no aportan capacidad discriminativa. No declaro superioridad de ningún
> flujo; solo reporto lo medido sobre las mismas unidades.»

**Concepto:** la comparación es limpia y el resultado es incómodo.

**Si preguntan por qué se conservan los roles:** porque cumplen otra función —producen las
decisiones trazables y la justificación que exige el proceso— aunque su probabilidad no
discrimine.

---

### Diapositiva 11 · Cinco etapas: ejecutado y propuesto — 3 min

**Texto sugerido:**
> «Aquí quiero ser muy preciso, porque es fácil confundir dos cosas.
>
> **Lo que está implementado y medido:** los cinco agentes se ejecutan **en paralelo**. Cada
> uno recibe la misma evidencia de la unidad y ninguno ve la salida de los demás. Después sus
> cinco probabilidades se combinan con pesos aprendidos. Eso es lo que produce el AUC 0,79 de
> la diapositiva anterior.
>
> **Lo que propongo como evolución:** encadenarlos. Cada etapa recibiría además la salida de
> la etapa anterior, de modo que la trayectoria acumule contexto. La ventaja esperada es que
> F3 pueda contrastar lo que F1 identificó y F2 verificó, y que F5 detecte contradicciones
> usando todo lo anterior.
>
> No presento el encadenamiento como si ya estuviera medido. Hoy la evidencia disponible es la
> del paralelo.
>
> Y en ambas variantes la unidad de análisis es la misma: la agrupación de registros en
> periodo, asignatura y grupo, que produce una sola decisión por unidad.»

**Concepto:** distinguir con claridad lo ejecutado de lo propuesto.

**Si preguntan por qué no se encadenó desde el principio:** porque en paralelo se puede medir
la contribución **individual** de cada agente por ablación, cosa que en cascada es mucho más
difícil. Primero se verifica quién aporta; después se encadena. Y esa medición reveló que solo
dos de los cinco aportan señal, información que necesito antes de decidir cómo encadenar.

---

### Diapositiva 12 · Paso 3: la referencia — 3 min

**Texto sugerido:**
> «Para saber si el juicio del sistema es correcto necesito una referencia. El diseño es con
> dos evaluadores humanos independientes: evalúan la misma unidad, reciben las mismas
> evidencias, no ven la predicción de la IA y no conocen la decisión del otro. De ahí se
> analizan los desacuerdos.
>
> Hay cinco categorías, y dos de ellas —indeterminado y fuera de competencia— nunca se
> convierten en negativos. Salen del cálculo y se cuentan como abstención.
>
> Y aquí quiero ser explícito: los números que presento hoy usan una referencia SINTÉTICA,
> construida por el simulador desde estados latentes. No es una evaluación humana. La
> referencia humana real requiere evaluadores autorizados y consentimiento, y no la tengo
> todavía.»

**Concepto:** sin referencia independiente no hay medida; `Y_ref_sintética ≠ Y_ref_humana_real`.

**Si preguntan por qué no se usó referencia humana:** porque no hay autorización ni
consentimiento, y no voy a presentar una simulación como si lo fuera.

---

### Diapositiva 13 · Paso 4: los cinco jueces — 3 min

**Texto sugerido:**
> «Cada juez tiene una especialidad distinta y lee evidencia distinta.
>
> F1 identifica qué objeto se está evaluando. F2 examina de dónde procede cada dato: fuente,
> versión, fecha, integridad. F3 contrasta las relaciones entre asignatura, plan, grupo,
> docente, horario y espacios, buscando contradicciones. F4 examina las reglas y condiciones
> documentadas — y no inventa reglas. F5 presenta por separado la evidencia de uso posterior
> y la evidencia de intervención de una autoridad.
>
> Cada juez entrega ocho cosas: resultado, probabilidad, justificación, evidencias
> consultadas, reglas aplicadas, incertidumbre, recomendación y motivo de abstención.
>
> Ahora, la precisión más importante de esta diapositiva: los cinco jueces se especializan en
> aspectos distintos, pero para poder combinar sus probabilidades estadísticamente tienen que
> apuntar al MISMO evento. No se pueden promediar probabilidades que se refieren a cosas
> diferentes. En esta arquitectura todos predicen lo mismo: si la unidad cumple los criterios
> de consistencia. Lo que cambia es la evidencia con la que cada uno lo estima.
>
> Y una advertencia sobre F5: el uso posterior no se interpreta automáticamente como calidad.
> Una asignatura muy demandada no es más coherente, y una con poca demanda no es defectuosa.»

**Concepto:** cinco especialidades sobre un mismo evento objetivo.

**Pregunta probable — «¿por qué cinco y no uno?»:** porque el proceso evalúa aspectos
distintos; un solo juez tendría que hacer las cinco cosas a la vez. Dicho eso, debo reconocer
que en la medición **solo tres de los cinco aportan señal al conjunto**; lo estoy revisando.

**Pregunta probable — «¿cómo sabe que los jueces no son el mismo juez con cinco nombres?»:**
porque se mide. Cada juez debe producir más de un valor distinto, y se mide la correlación
entre ellos y su contribución marginal. En una ronda anterior dos jueces resultaron ser
exactamente la misma constante; por eso ahora esa verificación es obligatoria.

---

### Diapositiva 14 · Paso 5: la cadena probabilística — 6 min ⭐

**Esta es la diapositiva central. No apurar.**

**Texto sugerido (recorrer las cuatro cajas):**

> «Aquí está la cadena completa: p_raw, p_modelo, p_calibrada, p_decisión. Voy una por una.
>
> **p_raw** es la probabilidad original de cada juez. Como hay cinco, es un vector de cinco
> valores. Punto clave: las cinco deben referirse al mismo evento, si la unidad cumple los
> criterios de consistencia. Si un juez midiera otra cosa, no se podrían combinar.
>
> **p_modelo** es la combinación. La fórmula es una combinación convexa: los pesos son no
> negativos y suman uno. Y aquí está lo importante: **los pesos no se eligen a mano, ni para
> obtener una métrica favorable**. Se aprenden con datos de desarrollo, comparando cinco
> métodos distintos, y el conjunto de prueba nunca participa en esa estimación.
>
> **p_calibrada** es la corrección. Responde a una pregunta concreta: si el modelo anuncia
> 80 por ciento, ¿ocurre en el 80 por ciento de los casos comparables? En el ejemplo que voy a
> mostrar, el modelo anunciaba 0,718 y la frecuencia real era 0,52: estaba sobreconfiado. La
> calibración PAV lo corrige.
>
> **p_decisión** es la probabilidad que usa la gobernanza. Y aquí hay una decisión de diseño
> que quiero defender: p_decisión es igual a p_calibrada. No se inventa una cuarta
> transformación estadística. El umbral **no es una probabilidad**: convierte una probabilidad
> en una acción.»

**Recorrer las siete filas del ejemplo:**

> «Este es el cálculo completo sobre una unidad real de la ejecución, no un ejemplo inventado.
>
> Uno: las cinco probabilidades originales.
> Dos: los pesos, que suman exactamente uno.
> Tres: la combinación da 0,71628.
> Cuatro: PAV es una función **escalonada**. El bloque que contiene ese valor agrupa 1.685
> casos y su frecuencia observada es 0,27181.
> Cinco: la probabilidad calibrada es 0,27181.
> Seis: el umbral es 0,4476, seleccionado en el conjunto de entrenamiento.
> Siete: 0,27 es menor que 0,45, entonces la decisión es NO CONSISTENTE y se devuelve para
> ajuste.
>
> Fíjense en lo que pasó: el modelo decía 0,716 y la probabilidad honesta es 0,272. El modelo
> estaba **muy sobreconfiado**. Y la unidad cambia de clase según qué señal se use para
> decidir: con la cruda habría caído por encima del umbral, con la calibrada cae por debajo.
> Por eso la cadena tiene que estar declarada de forma explícita y coherente.»

**Si preguntan por qué el umbral es 0,4476 y no 0,5:**
> «Porque la combinación convexa comprime las probabilidades, y ahora la señal de decisión es
> la calibrada, que tiene otra escala. El umbral se seleccionó en entrenamiento maximizando
> Balanced Accuracy sobre la misma señal que decide.»

**Si preguntan de dónde salen los pesos:**
> «Se compararon cinco métodos: pesos uniformes como línea base, regresión logística
> regularizada, stacking, optimización restringida y ponderación por rendimiento fuera de
> muestra. Todo con datos de desarrollo, nunca con el conjunto de prueba.»

---

### Diapositiva 15 · Cadena de probabilidades, CORP y Bootstrap — 4 min

**Texto sugerido:**
> «Esta diapositiva cierra la parte estadística y contiene el hallazgo más importante del
> trabajo.
>
> La cadena: las probabilidades originales de los cinco jueces; la combinación ponderada del
> ensemble, con pesos que suman uno y se aprenden fuera del conjunto de prueba; la calibración
> isotónica, que ajusta la probabilidad para que corresponda a la frecuencia observada; y la
> probabilidad de decisión, que es la calibrada.
>
> Y una precisión importante, en la franja gris: **CORP y bootstrap no cambian la probabilidad
> de ninguna unidad**. Sirven para juzgar si el resultado merece confianza.
>
> Publico las tres medidas de calibración con su meta al lado, y digo cuál se alcanza: el ECE
> sí; Brier y Log Loss no. Y los cinco intervalos al 95 % del bootstrap agrupado, con la
> advertencia de que estiman la variabilidad bajo este diseño, **no la validez externa**.
>
> Y el hallazgo central, en la franja roja: **PAV mejoró el ECE de 0,2382 a 0,0281 y redujo el
> AUC de 0,7941 a 0,7174**. La causa es que al fusionar valores en bloques grandes genera
> empates, y los empates cuestan AUC.
>
> La lección: **una buena calibración no garantiza una mejor clasificación.** Son dos
> propiedades distintas, y en este caso entran en conflicto.»

**Concepto:** el hallazgo central del trabajo, sin adornos.

**Si preguntan si el modelo «funciona»:** la arquitectura opera y discrimina mejor que el
azar, pero no alcanza el umbral del 75 % y su banda de abstención no se activa. Ambas cosas
están declaradas.

---

### Diapositiva 16 · Pasos 6 y 7: separación y PAV — 3 min

**Texto sugerido:**
> «Si evalúo con los mismos datos con los que ajusté, el resultado está inflado. Por eso
> separo: 60 por ciento entrenamiento, 20 validación, 20 prueba. Los pesos y el calibrador se
> aprenden en entrenamiento; el umbral se selecciona en validación; y el conjunto de prueba se
> evalúa **una sola vez**, con el modelo congelado.
>
> PAV es regresión isotónica. El procedimiento: ordena las predicciones, compara las
> frecuencias observadas, detecta bloques donde la frecuencia decrece —eso viola la
> monotonía—, fusiona bloques adyacentes y calcula promedios **ponderados por tamaño**. El
> promedio tiene que ser ponderado: dos bloques de 500 y 5 casos no pueden pesar igual.
>
> Sobre la validación dejando uno fuera: se deja una observación fuera, se construye el ajuste
> con las restantes, y se repite. Pero atención: si hay unidades relacionadas por asignatura o
> docente, dejar uno fuera **por filas no es suficiente**, porque las observaciones no son
> independientes. En ese caso hace falta una variante por grupos.
>
> Y hay tres cosas que no son lo mismo: ajustar el calibrador, validar el ajuste, y evaluar
> definitivamente su rendimiento.
>
> Miren la franja de abajo, porque aquí está el hallazgo más importante del experimento: el
> ECE baja de 0,2382 a 0,0281 —una mejora enorme, y la única meta que se alcanza— **y el AUC
> cae de 0,7941 a 0,7174**.
>
> Yo había escrito antes que "PAV no puede cambiar el AUC porque es monótono". **Eso es falso
> tal como está enunciado.** La afirmación correcta exige que la transformación sea
> **inyectiva**, y PAV no lo es: es una función escalonada que asigna el mismo valor a todo un
> bloque. Cuando dos unidades con etiquetas distintas reciben la misma probabilidad, ese par
> deja de ser concordante y pasa a ser empatado.
>
> El mecanismo está medido: un bloque colapsa 200 valores crudos en una constante y arrastra
> 555 de las 764 unidades. El cálculo predice una caída de AUC de −0,076641 y la medición da
> exactamente −0,076641. No es un error: es matemática.»

**Concepto:** separación de datos; PAV calibra y **puede degradar** la discriminación.

---

### Diapositiva 17 · Para qué calibrar y qué es la incertidumbre — 4 min

**Texto sugerido:**
> «Estos son dos conceptos que se confunden con frecuencia y que cumplen papeles distintos en
> la tesis.
>
> **Calibración.** La pregunta concreta es: si el sistema dice 80 por ciento, ¿ocurre el 80 por
> ciento de las veces? Eso es todo lo que mide. No mide si acierta más ni si ordena mejor:
> mide si la probabilidad que declara corresponde a la realidad.
>
> Para qué sirve: la gobernanza decide aplicando un umbral a la probabilidad. Si esa
> probabilidad está inflada, el umbral se aplica sobre una creencia falsa. En la medición el
> ECE pasó de 0,2382 a 0,0281: el error de calibración se redujo 8,5 veces.
>
> **Incertidumbre.** Aquí hay que distinguir dos cosas. La incertidumbre **del juez** es cuán
> seguro está un agente de su propio juicio, según cuánta evidencia tuvo. La incertidumbre
> **de la métrica** es cuánto variaría el resultado si la muestra fuera otra; se estima con
> bootstrap agrupado.
>
> Para qué sirve: impide afirmar un resultado a partir de un solo número. Es la diferencia
> entre decir "obtuve 0,703" y decir "obtuve 0,703 con intervalo [0,674 · 0,733]".
>
> Y la idea que quiero que quede: **ninguna de las dos mejora la discriminación**. La
> calibración no hace que el sistema acierte más; la incertidumbre no lo hace más preciso. Una
> dice si la probabilidad es honesta; la otra, si la conclusión es estable.»

**Concepto:** calibrar ≠ discriminar; incertidumbre del juez ≠ incertidumbre de la métrica.

**Si preguntan qué pasa cuando la incertidumbre es alta:** debería remitirse a revisión humana.
Y hay que reconocer la limitación: en esta ejecución la banda quedó inoperante porque la señal
calibrada es discreta.

---

### Diapositiva 18 · Paso 8: CORP — 3 min

**Texto sugerido:**
> «CORP no es una gráfica de confiabilidad con ese nombre. Es un procedimiento con versión,
> partición declarada, supuestos y línea base.
>
> En la gráfica, el eje horizontal es la probabilidad que anuncia el modelo y el vertical es
> la frecuencia con la que el evento ocurrió. La diagonal es la calibración perfecta. Las
> barras son las brechas y las barras de error son intervalos de confianza por bin.
>
> La descomposición de Brier es: Brier igual a MCB menos DSC más UNC. MCB es la
> descalibración: cuánto se aparta lo anunciado de lo observado; se quiere baja. DSC es la
> resolución: cuánto se apartan las frecuencias observadas de la prevalencia global; se quiere
> alta. UNC es la incertidumbre inherente a la prevalencia y no depende del modelo.
>
> Es importante entender que un Brier bajo puede lograrse por buena calibración o por mala
> resolución. Por eso publico los tres componentes y no solo el Brier.
>
> Y la advertencia final: una buena curva CORP no demuestra que el sistema comprenda el
> contenido institucional. Demuestra correspondencia contra esta referencia.»

**Concepto:** fiabilidad probabilística ≠ capacidad discriminativa.

---

### Diapositiva 19 · Paso 9: Bootstrap — 3 min

**Texto sugerido:**
> «Una métrica obtenida en una muestra es una realización, no el valor verdadero. El bootstrap
> estima cuánto variaría.
>
> El punto crítico es la unidad de remuestreo. Si dos unidades comparten asignatura, **no son
> independientes**. Remuestrear filas rompe esa estructura y produce intervalos demasiado
> estrechos: falsa precisión. Por eso se remuestrean **grupos completos**.
>
> Y quiero mostrarles que el agrupamiento es real y no nominal. En la ronda anterior había 73
> grupos, y solo 6 tenían más de una unidad: la comparación entre filas y grupos no
> demostraba nada. Ahora hay 584 grupos, de los cuales 180 tienen más de una unidad, y los dos
> métodos sí difieren.
>
> Los resultados: AUC 0,7172 con intervalo [0,6888 · 0,7478]; Balanced Accuracy 0,7027 con
> intervalo [0,6736 · 0,7330].
>
> Fíjense en cómo se lee un intervalo: para afirmar que el rendimiento supera el 75 por
> ciento, no basta con que el valor puntual lo supere. Tiene que superarlo también el límite
> inferior. Aquí **ningún límite inferior lo supera**, y eso es coherente con el valor
> puntual: la conclusión es inequívoca, el objetivo no se alcanza.
>
> Y una advertencia: el bootstrap no es validación externa. Mide la variabilidad del estimador
> sobre esta misma muestra. Mil remuestreos de 764 casos no son 764.000 casos nuevos.»

**Concepto:** bootstrap agrupado; lectura correcta de intervalos.

---

### Diapositiva 20 · Paso 10: decisión — 3 min

**Texto sugerido:**
> «La decisión es la parte más sencilla de todo el sistema, y eso es deliberado: la
> complejidad está en producir una probabilidad honesta y trazable, no en aplicar el umbral.
>
> Estas son las cinco acciones. La banda de indiferencia merece explicación: entre 0,3831 y
> 0,5122 el sistema remite a revisión humana.
>
> Y aquí tengo que reconocer una limitación importante: **en esta ejecución la banda quedó
> inoperante**. La señal calibrada es discreta —solo 7 valores distintos— y ninguno cae dentro
> de la banda, así que la remisión fue del 0 por ciento. **Eso no es un control de
> incertidumbre eficaz: es un artefacto de construcción.** Una regla de banda continua no es
> aplicable a una salida discreta. El sistema lo declara en `gobernanza_operativa = false` y
> queda como trabajo futuro.
>
> La salida completa incluye el juicio, las evidencias, la probabilidad, la calibración, la
> incertidumbre, las reglas aplicadas, la acción recomendada y la trazabilidad.»

**Concepto:** la probabilidad no otorga autoridad; y una gobernanza que no se activa debe
declararse, no presentarse como control.

---

### Diapositiva 21 · Cómo se llega al resultado de discernimiento — 4 min

**Texto sugerido:**
> «Esta diapositiva cierra el recorrido metodológico: cómo se pasa de la probabilidad
> combinada a un resultado de discernimiento. Son cuatro eslabones y cada uno responde una
> pregunta distinta.
>
> **PAV calibra.** Responde "¿es honesta la probabilidad?". Ajusta la probabilidad para que
> corresponda a la frecuencia observada. El ECE baja de 0,2382 a 0,0281.
>
> **LOO valida.** Responde "¿el ajuste resiste fuera de muestra?". Deja una observación fuera,
> ajusta con las restantes y repite. Aquí debo ser preciso: es un método **descrito** en el
> anexo técnico, y **no tiene cifra propia publicada**. La validación efectiva de este
> experimento se hizo con separación entrenamiento/validación/prueba y con bootstrap agrupado.
>
> **CORP evalúa.** Responde "¿qué tan lejos están las probabilidades de las frecuencias?".
> Publica ECE, descomposición del Brier, intervalos por bin y la línea base constante.
>
> **Bootstrap acota.** Responde "¿cuánto variaría esto con otra muestra?". Remuestrea grupos
> completos de asignatura, no filas, y da el intervalo.
>
> Después de los cuatro, el motor produce una decisión por unidad con su justificación. Y el
> resultado **emula el criterio declarado del escenario sintético**, no el criterio
> institucional real.
>
> Quiero cerrar con la advertencia que no quiero que se pierda: por muy sofisticados que sean
> PAV, LOO, CORP y bootstrap, **ninguno sustituye una referencia humana válida**. Si la
> referencia está mal, los cuatro producirán números precisos sobre una verdad falsa. Y en
> este caso, además, el umbral no se alcanza.»

**Concepto:** la secuencia completa y su límite.

**Si preguntan si LOO tiene resultados:** la respuesta honesta es que no. Está descrito como
procedimiento y queda pendiente de ejecutar con variante por grupos.

---

### Diapositiva 22 · Arquitectura de los artefactos — 4 min

**Texto sugerido:**
> «Esta es la arquitectura completa. Voy a recorrerla, no leerla.
>
> En el centro está el **discernimiento de contenido**. Todo lo demás existe para alimentarlo
> o para controlarlo. La salida es una decisión trazable por unidad, no una aprobación.
>
> **A la izquierda, los insumos.** El mundo sintético produce 62.297 registros de diez
> circuitos distintos. El agregador los consolida en 4.000 unidades analíticas. Y la capa de
> evidencias reconstruye lo que cada unidad declara, aplicando la guarda temporal que excluye
> la información posterior.
>
> **Arriba, el juicio.** Los cinco agentes leen la misma evidencia y emiten sus probabilidades
> originales. El ensemble las combina con pesos aprendidos. Esas flechas verdes son el corazón
> del cálculo.
>
> **A la derecha, el control experimental.** El oráculo independiente construye la referencia
> desde estados latentes. Las particiones separan los datos y el acta impide reutilizar el
> conjunto de prueba. Y el bloque de PAV, CORP y bootstrap calibra, evalúa y acota.
>
> **Abajo, la gobernanza.** Las cinco decisiones posibles y la remisión a revisión humana.
> Incluyo también los roles simulados con su resultado real: AUC 0,50, es decir, no
> discriminan. Lo pongo en rojo a propósito, porque es un resultado negativo y debe verse.
>
> Y quiero terminar en la frase de abajo, que es la más importante de toda la exposición:
> **la referencia independiente evalúa todo el flujo y NO lo alimenta**. Si la referencia
> alimentara al algoritmo, la evaluación sería circular. Esa separación es lo que hace válido
> el experimento.»

**Concepto:** la arquitectura completa y por qué la separación referencia/algoritmo es la
condición de validez.

**Si preguntan cuál es el vínculo con la tesis:** esta es la arquitectura que la tesis propone.
Los porcentajes medidos son del mundo sintético; el diseño de los artefactos y sus relaciones
es lo que se traslada al dominio institucional.

---

### Diapositiva 23 · Qué aporta cada familia de métodos — 2 min

**Texto sugerido:**
> «Antes de entrar en los resultados quiero ordenar el vocabulario. Ninguno de los métodos
> que voy a usar aparece sin haberlo explicado antes.
>
> Hay cuatro familias y responden preguntas distintas. **Preparación y estructura** responde
> qué estamos evaluando y cuál es la unidad. **Juicio y combinación** responde qué señal
> produce cada componente y cómo se combinan. **Validación y calibración** responde si la
> probabilidad se sostiene fuera de la muestra. **Evaluación e incertidumbre** responde cómo
> se comporta la señal y cuánta incertidumbre tiene.
>
> Y lo que quiero dejar fijo: **discriminación, calibración, incertidumbre y autoridad para
> decidir son cuatro cosas distintas.** Confundirlas es el error más frecuente al presentar
> un sistema como este.»

**Concepto:** mapa del vocabulario antes de usarlo.

---

### Diapositiva 24 · Breve historia de los métodos — 2 min

**Texto sugerido:**
> «Estos métodos no surgieron juntos. Setenta años separan el Brier Score de CORP.
>
> Brier, 1950, nació en meteorología, para verificar pronósticos del tiempo. Ayer y colegas
> publicaron en 1955 el procedimiento que hoy llamamos PAV. Murphy descompuso el Brier en
> 1973. Stone formalizó la validación cruzada en 1974. Efron introdujo el Bootstrap en 1979.
> Hanley y McNeil explicaron el AUC en 1982. Guo y colegas estudiaron la calibración de
> redes neuronales en 2017. Y CORP es de 2021.
>
> Cada pieza entró para resolver un problema concreto. La metodología no es un paquete
> único.»

**Concepto:** procedencia histórica; cada método resolvió un problema distinto.

---

### Diapositivas 25 a 27 · AUC-ROC, ECE y Brier — 9 min (3 min cada una)

**Texto sugerido para la 25 (AUC):**
> «El AUC se interpreta como la probabilidad de que un caso positivo elegido al azar reciba
> mayor puntuación que uno negativo también al azar. 0,50 es el azar, no cero.
>
> Nació en la detección por radar en los años cuarenta, y Hanley y McNeil le dieron su
> interpretación probabilística en 1982.
>
> Lo importante aquí: el AUC **no** dice si una probabilidad del 80 % ocurre en el 80 % de
> los casos. Y en nuestro trabajo el AUC cambió al calibrar, de 0,7941 a 0,7174: eso refuta
> la idea de que una transformación monótona nunca altera el AUC.»

**Texto sugerido para la 26 (ECE):**
> «El ECE responde: si el sistema dice 80 por ciento, ¿ocurre el 80 por ciento de las veces?
>
> Se calcula agrupando las predicciones en bins y comparando, en cada uno, la confianza
> media anunciada con la frecuencia observada.
>
> Y una advertencia honesta: en nuestro caso la constante trivial tiene **mejor** ECE que el
> modelo. Eso demuestra que el ECE aislado no basta como criterio, y por eso publico Brier y
> Log Loss junto a él.»

**Texto sugerido para la 27 (Brier):**
> «El Brier es el error cuadrático medio de las probabilidades: se resta la probabilidad del
> resultado y se eleva al cuadrado.
>
> Murphy lo descompuso en 1973 en tres partes: MCB es la descalibración, que se quiere baja;
> DSC es la resolución, que se quiere alta; y UNC es la incertidumbre inherente a la
> prevalencia, que no depende del modelo.
>
> Y por eso publico los tres componentes: un Brier bajo puede venir de buena calibración o de
> mala resolución, que son caminos opuestos al mismo número.»

**Concepto:** cada métrica mide algo distinto; ninguna sustituye a otra.

---

### Diapositiva 28 · PAV: cómo funciona — 4 min

**Texto sugerido:**
> «PAV son las siglas de Pool-Adjacent-Violators, y es una técnica no paramétrica que impone
> una relación monótona.
>
> **Los tres pasos.** Primero se ordenan las predicciones y se forman bloques. Segundo, se
> detectan las violaciones: si un bloque con predicción más alta tiene frecuencia observada
> más baja que el anterior, hay una inversión. Tercero, se fusionan los bloques adyacentes
> con promedio **ponderado** por número de observaciones, hasta recuperar la monotonía.
>
> En el ejemplo de abajo el bloque A tiene frecuencia 0,70 y el B tiene 0,40, así que se
> fusionan. El promedio pondera por tamaño: eso es lo que hace correcto al algoritmo.
>
> Es de 1955, de Ayer y colegas.
>
> Y la precaución, que es la parte más importante: PAV genera una función **escalonada**. Al
> fusionar, valores que antes eran distintos pasan a compartir la misma probabilidad: se
> crean empates. En nuestra ejecución un bloque de 1.685 casos colapsó 200 valores distintos
> en una constante y arrastró 555 de las 764 unidades de prueba. Eso redujo el AUC de 0,7941
> a 0,7174.»

**Concepto:** el mecanismo de PAV y por qué degrada el AUC.

---

### Diapositiva 29 · CORP — 3 min

**Texto sugerido:**
> «CORP es el método más reciente de todos, de 2021, y responde a un problema muy concreto:
> los diagramas de fiabilidad clásicos dependen de cómo se elijan los bins. Si elijo diez
> obtengo una curva, si elijo cinco obtengo otra. Es una decisión arbitraria.
>
> La solución de CORP es derivar los intervalos del propio ajuste isotónico. Así el diagrama
> es estable, óptimo, reproducible y admite intervalos de incertidumbre.
>
> Y una relación que suele confundirse: **CORP no sustituye a PAV, lo usa.** CORP emplea PAV
> para estimar las probabilidades condicionales y construir los segmentos. Por eso aquí PAV
> calibra y CORP evalúa.
>
> Pero una buena curva CORP no demuestra que el sistema comprenda el contenido institucional.»

**Concepto:** qué es CORP, de dónde viene y su relación con PAV.

---

### Diapositiva 30 · Bootstrap — 3 min

**Texto sugerido:**
> «El bootstrap responde: si la muestra hubiera sido otra, ¿cuánto habría cambiado la
> métrica?
>
> Efron lo propuso en 1979: en lugar de suponer una distribución teórica, usa los propios
> datos, remuestreando con reemplazo.
>
> El procedimiento tiene cinco pasos: agrupar por la unidad de dependencia, remuestrear
> grupos completos, recalcular, repetir mil veces, y obtener la distribución y sus
> percentiles.
>
> El segundo paso es el crítico: si dos unidades comparten asignatura **no son
> independientes**. Remuestrearlas por separado produce intervalos demasiado estrechos, es
> decir, falsa precisión. Por eso remuestreo grupos completos.
>
> Y el bootstrap **no es validación externa**: mil remuestreos de 764 casos no son 764.000
> casos nuevos.»

**Concepto:** remuestreo agrupado; su límite.

---

### Diapositiva 31 · LOO — 3 min

**Texto sugerido:**
> «LOO es la validación dejando uno fuera: con n unidades, se ajusta n veces. En cada
> repetición se deja una fuera, se ajusta con las demás y se evalúa la excluida.
>
> Es de Stone, 1974.
>
> Su limitación es la misma que la del bootstrap y está en la caja roja: si varias unidades
> comparten asignatura o docente, retirar una sola deja a sus vecinas dentro del ajuste, y
> entonces la evaluación ya no es fuera de muestra. La variante correcta es LOO por grupos.
>
> Y quiero ser explícito: **LOO está documentado, pero no tiene cifras propias en esta
> ronda.** La validación efectiva se hizo con TRAIN/VALIDATION/TEST y bootstrap agrupado.»

**Concepto:** el procedimiento y su estado real.

---

### Diapositiva 32 · Cómo se conectan los cuatro — 3 min

**Texto sugerido:**
> «PAV ajusta la probabilidad. LOO valida con exclusión iterativa. CORP diagnostica la
> fiabilidad. Bootstrap cuantifica la incertidumbre.
>
> Y una precisión: **no son una cadena en la que uno dependa matemáticamente del otro.** Se
> organizan así porque cada uno responde una pregunta complementaria. La única relación real
> es entre PAV y CORP: CORP usa PAV como insumo.
>
> Y aquí declaro qué se ejecutó: PAV, CORP y Bootstrap agrupado tienen resultado. LOO no.
> Prefiero presentarlo como trabajo pendiente que inventar una cifra.»

**Concepto:** cuatro preguntas complementarias; estado real de cada una.

---

### Diapositiva 33 · Fuentes fundacionales — 1 min

**Texto sugerido:**
> «Aquí están los trabajos fundacionales con su referencia completa. No hace falta leerlos:
> basta señalar que la metodología combina meteorología, estadística no paramétrica,
> validación predictiva y aprendizaje automático.»

**Concepto:** trazabilidad bibliográfica verificable.

---

### Diapositiva 34 · Qué demuestran los resultados y qué falta — 3 min

**Texto sugerido:**
> «En el escenario sintético, con la cadena corregida: AUC 0,7174 sobre la señal de decisión,
> Balanced Accuracy 0,7030, Macro-F1 0,7031. **Ninguno alcanza el 75 por ciento, y ningún
> intervalo de confianza tiene su límite inferior por encima del umbral.**
>
> Quiero ser muy claro con esto porque es el resultado del trabajo: **el objetivo no se
> alcanza.** Y la razón es interesante: calibrar y discriminar entran en conflicto en esta
> señal. La calibración mejora muchísimo —el ECE baja de 0,24 a 0,028, la única meta que
> alcanzo— y al hacerlo colapsa valores distintos en bloques constantes, lo que cuesta 0,077
> de AUC.
>
> Los tres escenarios: ideal 0,7030, realista 0,6368, adversarial 0,5776. Se publican
> completos y no se promedian.
>
> Y estos son los siete requisitos para la evaluación real. El más importante es el tercero:
> decisiones humanas independientes y cegadas. Sin eso no hay referencia válida, y sin
> referencia válida ninguna métrica significa nada.
>
> Alcanzar el 75 por ciento con datos sintéticos habría demostrado factibilidad técnica bajo
> estas condiciones. No lo alcancé, y lo que eso me dice es que la arquitectura necesita
> rediseño antes de pensar en datos institucionales — no que deba ocultar el número.»

**Concepto:** alcance exacto de lo demostrado, dicho sin adornos.

**Nota para Fredy:** este es el momento de mayor riesgo y de mayor credibilidad de la
exposición. No intentes compensar el número. El profesor evalúa coherencia metodológica,
y un resultado negativo explicado con precisión demuestra más competencia que un positivo
frágil. Si alguien pregunta «¿entonces no funcionó?», la respuesta es: «funciona la
arquitectura; no alcanza el umbral, y sé exactamente por qué».

---

### Diapositiva 35 · Preguntas para el director de tesis — 3 min

**Texto sugerido:**
> «El aporte es una arquitectura que articula el proceso humano, un modelo funcional, agentes
> especializados, probabilidades, calibración, incertidumbre y una decisión trazable.
>
> Y quiero cerrar pidiéndoles su criterio sobre seis puntos. Especialmente sobre el segundo y
> el sexto, porque son los que no puedo resolver solo: cómo debería construirse la referencia
> humana independiente, y qué condiciones de evidencia serían necesarias antes de evaluar con
> datos institucionales.
>
> El objetivo de esta exposición es ajustar el método antes de avanzar. Quedo atento a sus
> observaciones.»

---

## 3. Preguntas probables y respuestas defendibles

### Sobre el alcance

**«¿Esto ya funciona con datos reales?»**
> No. Está construido y probado sobre un mundo sintético con supuestos declarados. La
> arquitectura opera; la evaluación institucional está pendiente de autorización y datos.

**«¿Esto reemplaza a las coordinadoras?»**
> No. Produce una recomendación trazable y se abstiene cuando no tiene evidencia. La decisión
> institucional sigue siendo de la autoridad competente. De hecho, el 57 por ciento de los
> casos se remiten a revisión humana.

**«¿Cuál es la novedad frente a un sistema de reglas?»**
> Dos cosas. Primero, la capacidad de relacionar evidencias heterogéneas y declarar cuándo son
> insuficientes. Segundo, la cuantificación de la confiabilidad del propio juicio mediante
> calibración y estimación de incertidumbre.

### Sobre la metodología

**«¿Cómo sé que no está sobreajustado?»**
> Porque hay separación de datos por grupos de dependencia, el conjunto de prueba se consume
> una sola vez con un acta que impide el segundo consumo, los pesos y el umbral se estiman
> solo en desarrollo, y todo el proceso es reproducible con una semilla publicada.

**«¿Por qué cinco jueces y no uno?»**
> Porque el proceso evalúa aspectos distintos. Dicho eso, debo reconocer que en la medición
> solo tres de los cinco aportan señal al conjunto: uno contribuye cero y otro reduce el
> rendimiento. Lo estoy revisando, y lo publico como limitación.

**«¿Los cinco jueces no son simplemente el mismo juez cinco veces?»**
> Se verifica y se mide: cada juez debe producir más de un valor distinto, y se mide su
> correlación y su contribución marginal. En una ronda anterior dos jueces resultaron ser la
> misma constante; por eso la verificación ahora es obligatoria.

**«¿Por qué agrupa el bootstrap en lugar de remuestrear por filas?»**
> Porque dos unidades de la misma asignatura no son independientes. Remuestrear filas produce
> intervalos demasiado estrechos. Y hay evidencia de que el agrupamiento es efectivo: 180 de
> 584 grupos tienen más de una unidad.

**«¿PAV mejora el resultado?»**
> Calibra, y en este caso **degrada la discriminación**. El ECE baja de 0,2382 a 0,0281 y el
> AUC cae 0,0766. Yo había afirmado que una transformación monótona no puede cambiar el AUC;
> eso es falso tal como está enunciado, porque PAV es escalonado y no inyectivo. El mecanismo
> está medido y reproducido exactamente.

**«¿Por qué el resultado empeoró respecto de lo que tenía antes?»**
> Porque antes medía la señal equivocada. El pipeline declaraba la cadena
> `p_raw → p_modelo → p_calibrada → p_decision` pero decidía sobre `p_modelo`. Al restaurar la
> cadena, el objetivo se pierde. Prefiero un resultado negativo correcto a uno positivo que no
> resiste una revisión.

**«¿Cómo detectó el defecto?»**
> Lo detectó una auditoría adversarial independiente y lo confirmé yo mismo antes de
> corregirlo. Esa auditoría también encontró que el experimento no era reproducible entre
> procesos: usaba `hash()` de Python, que se aleatoriza en cada arranque. Está corregido y
> cubierto por una prueba que ejecuta el pipeline en subprocesos.

### Sobre los flujos y las etapas

**«¿El algoritmo es mejor que las personas?»**
> No se puede afirmar eso, y no lo afirmo. Comparé dos flujos sobre las mismas 764 unidades:
> el de agentes especializados obtuvo AUC 0,79 y el de roles simulados 0,50 exacto, es decir,
> ninguno. Pero el flujo de roles es una **simulación**, no personas reales. Comparar contra
> personas exige el instrumento de validación humana, que no se ha ejecutado.

**«¿Por qué el flujo de roles simulados no discrimina?»**
> Porque sus decisiones se derivan de umbrales de competencia que, agregados, no separan los
> casos. Es un hallazgo sobre ese componente y lo publico como resultado negativo.

**«¿Los cinco agentes van en cadena?»**
> Hoy van **en paralelo**: cada uno ve la misma evidencia y ninguno ve la salida de los otros.
> El encadenamiento es la evolución que propongo, y lo presento claramente como propuesto, no
> como medido. Primero medí la contribución individual de cada agente; después decidiré cómo
> encadenarlos.

**«¿Qué papel cumple la calibración en su tesis?»**
> Responde si la probabilidad declarada es honesta. Sin calibrar, el umbral de gobernanza se
> aplica sobre una creencia inflada. En la medición el ECE bajó de 0,2382 a 0,0281. Pero
> quiero ser claro: **calibrar no mejora la discriminación**, y de hecho aquí la empeora.

**«¿Y la incertidumbre?»**
> Son dos cosas distintas. La del juez mide cuán seguro está de su propio juicio. La de la
> métrica mide cuánto variaría el resultado con otra muestra, y se estima con bootstrap
> agrupado. Su papel es impedir que afirme un resultado a partir de un único número.

**«¿LOO tiene resultados?»**
> No. Está descrito como procedimiento en el anexo técnico, pero **no tiene cifra propia
> publicada**. La validación efectiva se hizo con separación entrenamiento/validación/prueba y
> con bootstrap agrupado. LOO con variante por grupos queda pendiente.

**«¿Entonces el algoritmo emula el criterio institucional?»**
> Emula el criterio **declarado del escenario sintético**: reproduce las reglas que el mundo
> experimental define. No emula el criterio institucional real, porque ese no se ha medido.

### Sobre la referencia y la validación

**«¿La referencia sintética no es circular?»**
> Es la pregunta correcta y es la que más trabajé. La etiqueta se genera desde estados
> latentes del mundo, antes de que existan los registros que los jueces leen. Se verifica por
> prueba: forzar todas las salidas de los jueces y del algoritmo a un valor constante altera
> cero unidades de la referencia. Y ningún juez individual reconstruye la etiqueta con AUC
> cercano a 1: el máximo es 0,76.

**«¿Por qué no usa datos institucionales?»**
> Porque para evaluar necesito una referencia válida, y eso requiere decisiones humanas
> independientes con autorización y consentimiento. Sin referencia válida, cualquier métrica
> sobre datos reales sería un número preciso sobre una verdad desconocida.

**«¿Qué falta para la validación real?»**
> Cuatro cosas: autorización institucional, consentimiento informado real, evaluadores
> independientes y cegados, y suficientes unidades comparables para calibrar.

### Sobre las limitaciones

**«¿Qué es lo más débil de la propuesta?»**
> Cinco cosas, y las declaro todas: primero, **el objetivo del 75 % no se alcanza** con la
> cadena corregida; segundo, solo tres de cinco jueces aportan señal; tercero, la banda de
> gobernanza quedó inoperante porque la señal calibrada es discreta; cuarto, las metas de
> Brier y Log Loss no se alcanzan; quinto, el resultado es muy sensible al umbral. Ninguna
> invalida lo aprendido, pero todas delimitan el alcance.

---

## 4. Limitaciones que deben reconocerse si se preguntan

| Limitación | Cómo declararla |
|---|---|
| **El objetivo del 75 % no se alcanza** | «BA 0,7030 con la cadena corregida. Ningún IC95 supera 0,75.» |
| **Calibrar degrada la discriminación** | «ECE mejora 8,5×; AUC cae 0,0766, reproducible por conteo de pares.» |
| **La banda HITL quedó inoperante** | «0 % de remisión por discontinuidad de la señal, no por seguridad.» |
| Datos sintéticos | «Los resultados miden factibilidad técnica, no comportamiento institucional.» |
| Sin evaluación humana | «La referencia es sintética. La humana requiere autorización y consentimiento.» |
| Solo 3 de 5 jueces aportan | «J3 contribuye cero y J5 reduce el AUC. Lo publico y lo estoy revisando.» |
| Metas de Brier y Log Loss no alcanzadas | «Brier 0,1881 frente a meta 0,15; Log Loss 0,5840 frente a 0,50.» |
| Resultado sensible al umbral | «El 40,8 % del TEST está a ±0,01 del umbral; el IC95 no incorpora esa varianza.» |
| Docentes compartidos entre particiones | «379 docentes se comparten. Hay una partición de sensibilidad que lo reduce a 85.» |
| Sin revisión por pares | «La auditoría es independiente de método, no de modelo.» |

---

## 5. Lista de verificación antes de exponer

- [ ] Verificar que el PPTX abre en PowerPoint sin errores.
- [ ] Verificar que la diapositiva 10 se lee completa y sin texto cortado.
- [ ] Verificar que las gráficas de las diapositivas 11, 12 y 13 se ven con claridad.
- [ ] Practicar el guion de la diapositiva 10 en voz alta, cronometrado (6 min).
- [ ] Tener a mano el ejemplo numérico impreso o abierto.
- [ ] Verificar que las notas del presentador son visibles en la vista de presentador.
- [ ] Tener preparadas las tres advertencias de la sección 0.
- [ ] Confirmar que el PDF coincide con el PPTX (16 diapositivas).

---

## 6. Archivos de apoyo

| Archivo | Uso |
|---|---|
| `PRESENTACION_DISCERNIMIENTO_INSTITUCIONAL.pptx` | Presentación editable con notas |
| `PRESENTACION_DISCERNIMIENTO_INSTITUCIONAL.pdf` | Versión para consulta y respaldo |
| `GUIA_EXPOSICION_FREDY_SARMIENTO.md` | Este documento |
| `EJEMPLO_NUMERICO_CADENA_PROBABILISTICA.md` | Cálculo completo paso a paso |
| `ANEXO_TECNICO_CALIBRACION_CORP_BOOTSTRAP.md` | Profundización en PAV, LOO, CORP y bootstrap |
| `EJEMPLO_NUMERICO_R08.json` | Salida verificable del ejemplo |

---

## 7. Cifras corregidas respecto del material de partida

El material original del flujo de técnicas se contrastó contra el JSON de la ejecución.
**Tres cifras estaban desactualizadas** y se corrigieron antes de incorporarlas:

| Dato | Material original | Valor medido | Corrección aplicada |
|---|---|---|---|
| AUC de desarrollo del ensemble | 0,8320 | **0,8208** (método seleccionado) | El 0,8320 corresponde a rendimiento out-of-fold, que **no** fue el método elegido. El seleccionado fue regresión logística, AUC 0,8208. |
| Desacuerdo entre roles | 17,8 % | **17,3 %** | Recalculado: 693 de 4.000 unidades |
| Bloques isotónicos | 19 | **19** | Coincide |
| Brier / ECE / Log Loss tras PAV | 0,1881 / 0,0281 / 0,5840 | **Coinciden** | Sin cambio |
| Intervalos IC95 y grupos de bootstrap | — | **Coinciden** | Sin cambio |
| 62.297 registros · 4.000 unidades · 16.000 decisiones · 20.000 juicios | — | **Coinciden** | Sin cambio |

**Nota sobre el AUC:** en la diapositiva 8 se cita «desacuerdo 17,3 %» y en la 9 «19
bloques». Si alguien pregunta por el AUC de desarrollo del ensemble, la cifra correcta es
**0,8208** para el método seleccionado, y 0,8320 para rendimiento out-of-fold, que fue uno de
los cinco candidatos evaluados.
