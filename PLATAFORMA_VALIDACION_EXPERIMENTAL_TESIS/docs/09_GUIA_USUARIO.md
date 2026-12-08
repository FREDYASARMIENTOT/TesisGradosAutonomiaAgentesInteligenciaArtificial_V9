# 09 — Guía de usuario

**Plataforma de Validación Experimental de Tesis** · versión 0.1.0

Esta guía recorre el uso completo de la plataforma, en el orden en que la
interfaz lo presenta. Al terminar habrá ejecutado un experimento reproducible de
extremo a extremo.

---

## Antes de empezar

### Arrancar la plataforma

```powershell
python -m pip install -r requirements.txt
python -m uvicorn app.backend.main:app --host 127.0.0.1 --port 8077
```

Abra **http://127.0.0.1:8077**.

### Qué verá

- Un aviso permanente que recuerda que los datos son **sintéticos**.
- Un menú de ocho secciones numeradas.
- Un indicador de estado en la esquina superior derecha.

---

## 1. Panel de investigación

Muestra el estado del proyecto: cuántos experimentos hay, cuántas predicciones,
cuántas evaluaciones humanas y cuántos eventos de auditoría.

**Lo más importante de esta pantalla** es la tabla **«Condiciones metodológicas
incumplidas»**. La plataforma no avanza si una condición crítica falta. Esta
tabla dice exactamente cuál falta y por qué.

> Si la tabla está vacía, no es que «todo esté bien»: es que no hay condiciones
> pendientes **en el estado actual**. Al avanzar aparecerán las siguientes.

---

## 2. Proyectos y experimentos

### Crear un proyecto

Rellene el identificador y el nombre. El **modo de datos** por defecto es
`SYNTHETIC_ONLY`, que es el correcto para la demostración.

> **`REAL_AUTORIZADO` exige autorización explícita.** Si intenta usarlo sin
> marcar la autorización, la plataforma rechaza la operación con un mensaje que
> explica la regla. No es un obstáculo burocrático: usar datos personales reales
> exige una base legal que la plataforma no puede suplir (`REQ-01`).

### Crear un experimento

Indique el objetivo. Las **claves de bloqueo** (`asignatura,docente` por
defecto) son las entidades que transportan información entre unidades; de ellas
depende que las particiones sean realmente independientes.

### Ciclo de vida y puertas de aceptación

Elija el experimento y el estado destino, y pulse **Solicitar transición**.

Verá una tabla con cada condición de aceptación: código, descripción, si se
cumple y un detalle explicativo. Las condiciones típicas son:

| Código | Qué exige |
|---|---|
| G-01 | Que el experimento declare un objetivo |
| G-02 | Que la unidad de análisis esté definida |
| G-04 | Que exista al menos un flujo configurado |
| G-07 | Que las cuatro particiones estén construidas |
| G-08 | Que no haya fuga entre particiones |
| G-09 | Que el banco no sea decidible por construcción |
| G-16 | Que no se declare validación humana sin evaluadores reales |

> **La transición se rechaza con explicación, no con un error opaco.** Si el
> sistema no avanza, siempre dice qué falta.

---

## 3. Contenidos y datos

### Generar un banco sintético

Elija el experimento, el número de unidades y la semilla. Cada asignatura agrupa
varias unidades y tiene un docente, lo que reproduce la estructura de
agrupamiento que hace fallar las particiones ingenuas.

Tras generar, verá:

- La **distribución de categorías**.
- La **verificación del generador**: el valor de
  `I(clase;fenotipo|evidencia)`, que debe ser ≤ 0,05 bits para que el banco sea
  válido.

### El banco decidible: una prueba del control

Marque la casilla **«Generar banco decidible»**. La plataforma construirá un
banco **inválido a propósito**, en el que la categoría es función determinista
del fenotipo observable.

**Para qué sirve.** Un control que nunca falla no es un control. Al generar este
banco y ejecutar el informe adversarial (sección 6), verá que **bloquea la
congelación**. Así se demuestra que el control funciona.

### Verificar la compuerta de privacidad

Pulse **«Ejecutar caso positivo de PII»**. La plataforma enviará datos
personales deliberados (un nombre y un documento) y **debe bloquearlos**.

> Si esta prueba **no** bloqueara, la compuerta estaría rota. Es un caso
> positivo: se prueba que el control detecta, no que los datos están limpios.

---

## 4. Flujos de trabajo

Pulse **«Sembrar flujos y roles iniciales»**. Se crean cuatro flujos, cada uno
publicado con un hash que lo hace inmutable:

| Flujo | Modalidad | Composición |
|---|---|---|
| `FLUJO_A_HUMANO` | HUMANO | Evaluador A, evaluador B independiente, adjudicador C |
| `FLUJO_B_AGENTICO` | AGENTICO | Coordinador, fases especializadas, agregación |
| `FLUJO_C_HIBRIDO` | HIBRIDO | Propuesta agéntica revisada por una persona |
| `FLUJO_D_MULTIAGENTE` | MULTIAGENTE | Roles especializados con auditor independiente |

También se crean los roles **F1–F5** como **plantilla configurable**. Ningún
flujo está obligado a usar los cinco: la plantilla es un punto de partida.

### Verificar la ceguera

Pulse **«Verificar ceguera»**. La plataforma comprueba que los evaluadores A y B
no puedan consultar:

- la predicción del agente,
- el voto del otro evaluador,
- la adjudicación del evaluador C,
- la categoría de referencia.

> La ceguera no es una convención: si un nodo ciego tiene acceso a un campo
> prohibido, la verificación **falla** y lo indica con el nodo y el campo
> exactos.

---

## 5. Particiones y congelación

### Construir particiones

Elija el experimento y pulse **«Construir y verificar»**.

La plataforma agrupa las unidades por **componentes conectados** sobre las
claves de bloqueo y asigna cada grupo completo a una sola partición. Verá:

- El número de **componentes de bloqueo**.
- La **contaminación máxima**: debe ser 0,0.
- La distribución por partición con su desviación respecto al objetivo.
- Los hallazgos, si los hay.

> **Por qué componentes conectados.** En el proyecto de origen se comprobó que
> la disjunción por `unidad_id` era correcta **y aun así el 49,6 % de las
> unidades de entrenamiento estaba contaminado** por asignaturas compartidas. La
> relación es transitiva: si A comparte asignatura con B y B comparte docente con
> C, las tres deben caer juntas.

### Ejecutar y congelar

1. Elija la modalidad (HUMANO, AGENTICO, HIBRIDO, MULTIAGENTE).
2. Pulse **«Ejecutar flujo»**. Se registran las predicciones con su `run_id`.
3. Pulse **«Congelar predicciones»**.

> **El orden importa.** La plataforma **no permite leer las etiquetas de
> referencia antes de congelar las predicciones**. Si intenta hacerlo, la
> operación se rechaza. Y una vez congeladas, el motor de base de datos rechaza
> cualquier `UPDATE` o `DELETE`: la inmutabilidad es estructural, no una
> promesa.

---

## 6. Auditoría adversarial

Pulse **«Ejecutar informe adversarial completo»**. La plataforma ejecuta todos
los controles disponibles:

| Control | Qué detecta |
|---|---|
| Decidibilidad | Que la firma observable determine la clase |
| Circularidad | Que la referencia dependa del fenotipo |
| Fuga entre particiones | Que las claves de bloqueo se crucen |
| Degeneración | Métricas sospechosamente perfectas |

El veredicto puede ser `PASA`, `NO_CUMPLE` o `BLOQUEA`. **Sólo `PASA` permite
congelar.**

Cada hallazgo incluye: código, severidad, descripción, riesgo, corrección
propuesta y **prueba de aceptación** — es decir, cómo demostrar que quedó
resuelto.

### Control negativo por permutación

Pulse **«Ejecutar permutación»**. Se permutan las etiquetas 400 veces y se
compara el AUC real contra el percentil 95 de la distribución nula.

> Si el AUC real **no supera** el percentil 95 del nulo, el desempeño observado
> es **indistinguible del azar** y no puede presentarse como capacidad de
> discernimiento.

---

## 7. Estadística y CORP

### Calcular métricas

Elija el experimento y la partición, y pulse **«Calcular métricas y CORP»**.

La tabla muestra cada métrica **con su cobertura**: cuántas unidades se
evaluaron, cuántas se excluyeron y por qué.

> **Ninguna métrica binaria se reporta sin su cobertura.** En el proyecto de
> origen se reportó una kappa de 1,0 que coexistía con 204 discrepancias en
> categorías excluidas: el número era correcto y el contexto, engañoso.

Verá además:

- El **diagrama de confiabilidad** (probabilidad media frente a frecuencia
  observada por bin).
- La **descomposición de Brier** (fiabilidad, resolución, incertidumbre).
- El **intervalo de confianza del AUC**, calculado por grupos si el diseño tiene
  agrupamiento.

> **La calibración no es el desempeño de clasificación.** Un AUC alto no
> demuestra calibración, y un ECE bajo no demuestra capacidad de discernimiento.
> La plataforma lo advierte en cada informe.

### Comparar flujos

Indique dos modalidades y pulse **«Comparar»**.

Si los flujos no comparten unidades o usan referencias distintas, la plataforma
**no declara ganador**: informa que el diseño no permite la comparación.

Si comparten unidades, verá la diferencia con su **intervalo de confianza**. Si
ese intervalo **incluye el cero**, la interpretación es explícita: los datos no
permiten afirmar una diferencia.

---

## 8. Construcción de tesis

Pulse **«Construir documento»**. La plataforma genera el documento a partir del
estado verificable del experimento.

**Lo que verá:**

- El **estado del título**: siempre `PROVISIONAL` hasta que usted lo apruebe.
- Los **títulos candidatos**, cada uno con el alcance que representa y una nota
  sobre si la evidencia actual lo sostiene.
- Las **afirmaciones sin soporte**, marcadas como `PENDIENTE_DE_SOPORTE`.
- Los **vacíos de evidencia**: qué falta para poder afirmar más.
- El **documento en Markdown**.

**Lo que la plataforma NO hace:**

- No inventa bibliografía, autores, citas ni cifras.
- No convierte un resultado sintético en una afirmación empírica.
- No declara el título definitivo: eso es su decisión.

---

## Preguntas frecuentes

**¿Por qué no avanza mi experimento?**
Consulte la tabla de condiciones incumplidas del panel o el resultado de la
transición. La plataforma siempre indica qué falta.

**¿Por qué el AUC de la demostración es bajo?**
Porque el banco sintético es deliberadamente independiente del fenotipo. Un AUC
cercano a 0,5 en la demostración **no es un defecto del sistema**: es la
consecuencia esperada de no haber inducido señal. Las cifras de la demostración
no son estimaciones de nada.

**¿Puedo usar datos reales?**
Sí, pero requiere autorización explícita registrada (`REQ-01`) y el nombramiento
de evaluadores humanos reales (`REQ-02`). La plataforma no puede tomar esas
decisiones.

**¿Por qué no puedo editar el experimento?**
Porque está congelado. La configuración de un experimento congelado es inmutable
para garantizar la reproducibilidad. Para cambiar algo, cree una variante.

**¿Dónde está la evidencia de que funciona?**
En `artifacts/audit/resultado_demostracion.json` y en las 301 pruebas
automatizadas. Consulte la sección «Verificación» del README.
