# JUSTIFICACIÓN

## Por qué el ciclo institucional es el objeto correcto

La mayoría de los estudios sobre agentes de inteligencia artificial aplicados a
procesos administrativos tratan el proceso como una **clasificación**: entra un
documento, sale una etiqueta. Esa simplificación omite lo que hace que el proceso sea
institucional: **la revisión por roles distintos, la devolución, la corrección y la
revalidación**.

Una oferta académica publicada no revela cuántas veces fue devuelta, qué se corrigió,
qué novedad reapareció ni por qué un caso escaló. **La fotografía no contiene la
película.** Por eso el reintento mueve la unidad de observación del documento al
**expediente de gestión con sus versiones**.

## Por qué la divergencia entre roles es una variable, no un error

Si dos revisores con criterios distintos evaluaran siempre igual, uno de los dos
sobraría. La divergencia es **información**: indica que "requiere devolución" no es
una propiedad objetiva del expediente, sino que depende de la perspectiva de quien
revisa.

El diseño lo hace **falsable**: si la divergencia proviene del criterio, la asimetría
debe ser **invertida** entre dimensiones —Registro y Control severo en lo operativo,
Secretaría Académica severa en lo académico—. Si proviniera de ruido, sería simétrica.
La asimetría observada **coincide** con las sensibilidades declaradas.

## Por qué se corrigió el criterio de hipótesis nula

R04 comparaba el valor observado contra **el máximo** de las réplicas nulas. El máximo
es un estadístico de orden extremo que **crece con el número de réplicas**: duplicar
el cómputo volvía el resultado **más difícil de rechazar**. La inferencia estaba
invertida.

El reintento lo sustituye por un contraste con **valor-p empírico**, réplicas fijadas
antes del análisis y **vector nulo crudo publicado**, de modo que un auditor
independiente pueda recalcular el valor-p sin depender del resumen del constructor.

## Por qué se documentan los errores propios

Durante el reintento se detectaron **seis defectos propios**, dos de ellos graves:

- El sesgo de sensibilidad se aplicaba **incluso a expedientes sin novedad**, de modo
  que una oferta con score 1,0 y cero hallazgos recibía `p_dev = 0,475`, superaba el
  umbral de 0,45 y **era devuelta**. Es decir: el sistema rechazaba ofertas impecables.
- El PAV **colapsaba a un bloque** con señales discretas, produciendo un AUC de 0,5000
  que se publicó como "resultado negativo genuino" cuando era un **artefacto**.

Ninguno de los dos era visible en un informe que solo mostrara resultados. Ambos son
visibles porque el reintento **conserva el rastro de sus propias correcciones** y
porque un **auditor independiente** los buscó deliberadamente.

> Un experimento que no puede exhibir sus errores no puede demostrar que los corrigió.

## Por qué el auditor es independiente y puede bloquear

El equipo constructor tiene un incentivo estructural a declarar éxito. La auditoría
adversarial es la única defensa contra ese incentivo.

En este reintento el auditor **bloqueó** con cuatro hallazgos críticos, todos
verificados y corregidos. Ese bloqueo es la evidencia más fuerte de que el mecanismo
funciona: **un auditor que nunca bloquea no está auditando.**

## Aporte esperado

1. Un **modelo de dos niveles** —oferta y expediente— que permite observar la
   propagación de un defecto a lo largo de un ciclo de revisión.
2. Un **diseño de divergencia falsable**, donde las rúbricas predicen la asimetría
   observada.
3. Un **CORP completo** con dos eventos separados, por rol y por flujo, con
   calibración que generaliza fuera de muestra.
4. Una **corrección metodológica** del contraste de hipótesis nula, con evidencia
   reproducible.
5. Un **resultado honesto**: el evento de publicabilidad es mucho menos predecible que
   el de devolución, por una razón estructural documentada y **no optimizada**.

## Lo que este trabajo NO demuestra

No demuestra que los agentes superen a los humanos: **no hay humanos**. No demuestra
que el proceso ocurra así en la institución: **los ciclos son simulados**. No demuestra
institucionalización efectiva: **la fuente no la contiene**. Cada una de esas
afirmaciones se declara como limitación, no se aproxima.
