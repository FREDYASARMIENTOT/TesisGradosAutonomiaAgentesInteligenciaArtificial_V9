# PROTOCOLO ÉTICO — VALIDACIÓN HUMANA R07-HV1

**Actividad:** `R07-HV1` · Validación humana experta prospectiva
**Sprint:** `SPRINT_04_R07_DISCRIMINACION_AVANZADA`
**Versión:** 1.0 (borrador para revisión)
**Estado:** `PROTOCOLO_VALIDACION_HUMANA_PREPARADO` · `EVALUACION_HUMANA_NO_EJECUTADA`
**Idioma:** español de Colombia (es-CO)

> **Este documento es un borrador.** No constituye un protocolo aprobado por
> comité de ética. Debe someterse a la instancia competente antes de recoger
> cualquier respuesta.

---

## 1. Situación ética de partida

### 1.1 Lo que el expediente demuestra

| Hecho | Estado | Fuente |
|---|---|---|
| Existen dos sesiones de reconstrucción con acta | Documentado | Acta QM v0.3 · Registro §6 |
| El instrumento de consolidación identifica la necesidad de registrar consentimiento | Documentado | `Set_Preguntas_Consolidacion.md` §5.1 [E] |
| El levantamiento se declaró a sí mismo como **no evaluativo de personas** | Documentado | Acta QM, ficha de sesión |
| Las entrevistas son **reconstrucción cualitativa**, no evaluación de casos | Documentado | Insumo §6.2 |

### 1.2 Lo que el expediente NO demuestra

| Ausencia | Consecuencia |
|---|---|
| **No hay consentimiento** para esta nueva actividad | No se pueden recoger respuestas |
| **No hay autorización ética** para usar respuestas como datos de investigación | No se pueden usar respuestas |
| **No hay autorización de tratamiento de datos** de las personas nombradas | No se pueden citar correos ni comentarios atribuibles |

**La pregunta 5.1 del set de consolidación —«¿Cómo se registra el consentimiento
de las coordinadoras que actúan como humanas del ciclo?»— está listada como
**abierta**. Eso confirma que el consentimiento no existe.**

### 1.3 Regla que gobierna este protocolo

> Una participación anterior **no** implica consentimiento para una finalidad nueva.
> El levantamiento de octubre de 2026 buscaba reconstruir el proceso. `R07-HV1`
> busca obtener juicios expertos como datos de investigación. Son finalidades
> distintas y requieren decisiones distintas.

---

## 2. Principios aplicables

| # | Principio | Cómo se aplica |
|---|---|---|
| 1 | **Autonomía** | Participación voluntaria, con retiro sin consecuencia |
| 2 | **No maleficencia** | No se evalúa desempeño; no se expone a la persona |
| 3 | **Beneficencia** | La participación mejora la fidelidad de la representación |
| 4 | **Justicia** | Todos los validadores reciben el mismo trato y la misma información |
| 5 | **Minimización** | Se recogen solo los datos necesarios para la investigación |
| 6 | **Confidencialidad** | Identificadores funcionales en todos los análisis |
| 7 | **Transparencia** | Se declara el sesgo de incorporación y el tamaño del panel |
| 8 | **Honestidad epistémica** | No se afirma validación humana sin respuestas reales |

---

## 3. Datos personales: minimización y anonimización

### 3.1 Qué se recoge y dónde vive

| Dato | ¿Se recoge? | Dónde vive | ¿Entra en artefactos públicos? |
|---|---|---|---|
| Nombre del validador | Sí, para gestionar la invitación | Archivo de acceso restringido | **No** |
| Correo del validador | Sí, para gestionar la invitación | Archivo de acceso restringido | **No** |
| Identificador funcional | Sí | Datasets y resultados | Sí (`VAL_...`) |
| Ámbito funcional | Sí | Datasets y resultados | Sí |
| Contenido de sus juicios | Sí | Resultados de investigación | Sí, **agregado** |
| Comentarios textuales | Solo con autorización expresa | Resultados | Solo si autorizó |
| Nombres de docentes/estudiantes | **No** | — | **No** |

### 3.2 Separación obligatoria de archivos

```
ACCESO RESTRINGIDO (fuera de Git, fuera de artefactos publicos)
  MAPA_VALIDADORES_RESTRINGIDO.json
    -> vincula id_funcional <-> nombre <-> correo

ARTEFACTOS PUBLICOS (en el repositorio)
  12_VALIDACION_HUMANA/
    -> solo identificadores funcionales
```

**El archivo restringido NO se publica en Git.** Está excluido por `.gitignore` y
por convención del protocolo.

### 3.3 Riesgo de identificación indirecta

El panel es de **dos a cinco personas**, y las coordinaciones de la ECI son
pocas y públicamente conocidas dentro de la Universidad. Por tanto:

- Un identificador funcional como `VAL_COORD_CLAUSTRO` es **reidentificable** por
  quien conozca la estructura de la ECI.
- **Mitigación:** no se publican respuestas individuales atribuibles; los
  resultados se presentan agregados; se declara el tamaño del panel en toda
  publicación; se evita publicar juicios textuales que permitan atribución.

**Este riesgo se declara y no se elimina.** No es posible anonimizar por completo
un panel de dos coordinadoras identificables.

---

## 4. Distinción de validaciones (control epistémico)

| | Naturaleza | ¿Otorga autoridad institucional? |
|---|---|---|
| **V1** Validación de contenido del proceso | Juicio experto sobre la representación | **No** |
| **V2** Validación de casos | Juicio funcional sobre expedientes | **No** |
| **V3** Validación institucional formal | Aprobación por autoridad competente | Sí, y **no se deriva de V1 ni V2** |

El documento de consentimiento declara explícitamente a la persona que su
participación **no** constituye aprobación institucional. Esto protege tanto a la
persona como a la validez de la investigación.

---

## 5. Secuencia obligatoria antes de recoger respuestas

| # | Paso | Responsable | Estado |
|---|---|---|---|
| 1 | Revisar este protocolo y el consentimiento | Investigador | **PENDIENTE** |
| 2 | Someter a la instancia ética competente | Investigador | **PENDIENTE** |
| 3 | Obtener la autorización ética documentada | Instancia ética | **PENDIENTE** |
| 4 | Definir el subconjunto común de casos | Investigador | **PENDIENTE** |
| 5 | Construir y anonimizar los expedientes | Investigador | **PENDIENTE** |
| 6 | Probar el formulario con casos sintéticos | Investigador | **PENDIENTE** |
| 7 | Invitar formalmente y registrar el consentimiento | Investigador | **PENDIENTE** |
| 8 | Verificar consentimiento y autorización por participante | Sistema `R07-HV1` | Automático |
| 9 | Aplicar el instrumento | Investigador | **PENDIENTE** |
| 10 | Registrar el estado de ejecución | Sistema `R07-HV1` | Automático |

**Mientras los pasos 1–3 no estén cerrados, no se solicita ni se usa ninguna
evaluación humana.**

---

## 6. Control automático en el software

El módulo `engines/r07/validacion_humana.py` implementa la barrera en código, no
solo en la documentación:

```python
@property
def es_evidencia_utilizable(self) -> bool:
    return (
        self.origen_respuesta == ORIGEN_HUMANA_REAL
        and self.estado_consentimiento == CONS_OTORGADO
        and self.estado_autorizacion_etica == CONS_OTORGADO
    )
```

Consecuencias verificadas por prueba:

1. Una respuesta **simulada** nunca es evidencia utilizable.
2. Una respuesta **sin consentimiento otorgado** nunca es evidencia utilizable.
3. Una respuesta **sin autorización ética** nunca es evidencia utilizable.
4. El módulo de estadística devuelve `NO_CALCULABLE` cuando no hay respuestas
   utilizables, en lugar de un cero.

---

## 7. Manejo de desacuerdos y retiro

| Situación | Procedimiento |
|---|---|
| Una persona se retira | Sus respuestas se eliminan si lo solicita; se registra el retiro sin identificar el motivo |
| Una persona se abstiene de un caso | Se registra `INDETERMINADO`; **no** se imputa respuesta |
| Dos personas discrepan | Se **conserva el desacuerdo**; no se fuerza consenso |
| Un caso queda fuera de competencia | Se remite; **no** se fuerza una evaluación |
| Se descubre un error en un expediente | Se documenta; el caso se marca y se decide si se excluye |

**El desacuerdo es un resultado, no un problema a resolver.** Los juicios
individuales se conservan aunque exista una reunión de consenso posterior.

---

## 8. Declaraciones que este protocolo prohíbe

| Declaración | Motivo de la prohibición |
|---|---|
| `VALIDACION_HUMANA_REAL` | Exige respuestas reales con consentimiento y trazabilidad |
| `VALIDACION_INSTITUCIONAL_REAL` | Exige aprobación de autoridad competente, no de expertos |
| `INSTITUCIONALIZADO_VERIFICADO` | No hay verificación institucional autorizada |
| `GENERALIZACION_EMPIRICA_ENTRE_DOMINIOS` | Un panel de dos personas no generaliza |
| `SUPERIORIDAD_DE_UN_FLUJO` | El diseño no permite atribuir superioridad |
| `R07_VALIDADO` | R07 no está validado |

---

## 9. Declaración de sesgo de incorporación

Los validadores **participaron en la reconstrucción del proceso** y pudieron
contribuir a definir criterios que el estudio utiliza.

**Consecuencia:** sus juicios **no son una referencia completamente independiente**
del conocimiento usado en el diseño.

| Lo que sus respuestas SÍ pueden aportar | Lo que NO pueden aportar |
|---|---|
| Validez de contenido del proceso | Independencia absoluta del oráculo |
| Consistencia interpretativa | Validación institucional |
| Evaluación experta prospectiva | Confirmación de que el sistema «funciona» |

Este sesgo se declara en toda publicación derivada.

---

## 10. Matriz de tratamiento de datos

| Dato | Finalidad | Base | Acceso | Conservación | Publicación |
|---|---|---|---|---|---|
| Nombre del validador | Gestionar invitación | Consentimiento | Investigador | Durante la tesis | **Nunca** |
| Correo | Gestionar invitación | Consentimiento | Investigador | Durante la tesis | **Nunca** |
| Identificador funcional | Trazabilidad | Consentimiento | Investigador | Permanente | Sí |
| Juicio emitido | Análisis | Consentimiento | Investigador | Permanente | Agregado |
| Justificación textual | Análisis | Consentimiento + autorización | Investigador | Permanente | Solo si autorizó |
| Comentarios libres | Análisis | Autorización expresa | Investigador | Permanente | Solo si autorizó |
| Grabación de audio | Análisis | Autorización expresa | Investigador | Hasta transcripción | **Nunca** |
| Datos de docentes/estudiantes | — | — | — | — | **No se recogen** |

---

## 11. Estado actual

| Aspecto | Estado |
|---|---|
| Protocolo redactado | **Sí** |
| Consentimiento redactado | **Sí** |
| Matriz de tratamiento | **Sí** |
| Revisión del investigador | **PENDIENTE** |
| Aprobación ética | **PENDIENTE** |
| Personas contactadas | **Ninguna** |
| Respuestas recogidas | **Ninguna** |
| Estado | `PROTOCOLO_VALIDACION_HUMANA_PREPARADO` · `EVALUACION_HUMANA_NO_EJECUTADA` |

**El paquete está listo para que el investigador gestione la aprobación ética y
la participación. No se ha ejecutado ninguna evaluación humana y no se afirma
que exista.**
