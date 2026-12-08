# PROBLEMA DE INVESTIGACIÓN

## Formulación

La construcción de la oferta académica institucional no es un acto de un solo
agente: es un **ciclo** en el que intervienen varios roles con **criterios
distintos**.

Un coordinador académico propone la oferta. La Secretaría Académica la revisa desde
la **coherencia académica**. La Jefatura de Registro y Control la revisa desde la
**viabilidad operativa de inscripción**. Cuando alguno encuentra una novedad, la
oferta **se devuelve**, el coordinador **ajusta**, y la oferta **vuelve a revisión**.
El ciclo puede repetirse. Incluso después del cierre pueden aparecer **enmiendas**
que obligan a garantizar que lo publicado coincida con lo que los estudiantes van a
inscribir.

El problema científico es que **ese ciclo no es observable en el registro final**.
Una oferta publicada no revela cuántas veces fue devuelta, qué se corrigió, qué
novedad reapareció ni por qué un caso escaló. La fotografía no contiene la película.

## Pregunta central

**¿Cómo se comporta un ciclo de construcción, revisión, devolución y corrección de
la oferta académica cuando los roles revisores aplican criterios distintos, y puede
una arquitectura de agentes de inteligencia artificial medir ese comportamiento de
forma calibrada y trazable?**

## Subproblemas

1. **Divergencia de criterio.** ¿La diferencia de juicio entre revisores proviene de
   sus perspectivas o de ruido? ¿Es medible y explicable?
2. **Ciclo de vida.** ¿Cómo se propaga o se resuelve un defecto inicial a lo largo de
   ciclos sucesivos de corrección?
3. **Convergencia.** ¿El ciclo resuelve las novedades o produce un núcleo duro que
   no se resuelve y exige escalamiento?
4. **Predictibilidad.** ¿Qué se puede predecir desde la evaluación inicial y qué no?
5. **Incertidumbre y calibración.** ¿Las probabilidades declaradas corresponden a las
   frecuencias observadas?

## Lo que el problema NO es

No es un problema de clasificación de documentos. La **unidad de observación** no es
solo la unidad de oferta: es el **expediente de gestión con sus versiones**. Y la
variable de interés no es solo "¿tiene una novedad?", sino "¿el ciclo la resuelve?".

Esta distinción produce un resultado que un diseño de una sola capa no podría ver:
**la publicabilidad final no es predecible desde la detección inicial**, porque
depende del desenlace del ciclo y no de la señal de entrada.

## Advertencia de alcance

Los roles se **simulan**. El problema que se estudia es el **comportamiento del
diseño del ciclo ante criterios diferenciados**, no el comportamiento de personas
reales ni el procedimiento efectivo de ninguna institución.
