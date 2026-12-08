# Protocolo de mejora recursiva del algoritmo de discernimiento

**Identificador:** `RECURSIVE_DISCERNMENT_IMPROVEMENT`

**Propósito.** Definir el ciclo controlado mediante el cual el ADI identifica sus debilidades, propone
cambios, los evalúa y conserva únicamente las mejoras demostradas.

**Regla central.** El criterio de aceptación se **congela antes** de examinar los resultados
reservados. La versión anterior **nunca se reemplaza**.

---

## 1. Los ocho ciclos

### Ciclo 1 — Línea base

Registrar la **versión actual** del algoritmo, los datos, los contratos, las configuraciones y las
métricas de partida.

| Se registra | Detalle |
|---|---|
| Versión del algoritmo | Identificador y hash |
| Versión del perfil | Identificador y hash |
| Datos y particiones | Fuente con hash, tamaños por partición |
| Contratos | Contrato de salida, estados, umbrales |
| Configuración | Roles, agentes, skills, modelos, reglas, workflows |
| Métricas | Todas, con su línea base constante |

### Ciclo 2 — Diagnóstico

Encontrar **debilidades** con la evidencia que las sustenta:

- Errores de interpretación.
- Evidencias insuficientes.
- Contradicciones no detectadas.
- Falsos positivos y falsos negativos.
- Exceso de confianza (sobreconfianza).
- Mala calibración.
- Fases innecesarias.
- Reglas contradictorias.
- Dependencia de variables particulares.
- Inconsistencias entre agentes.
- Problemas de trazabilidad.

**Se declaran también las categorías en las que NO se encontraron debilidades.** Una debilidad
conjeturada **sin evidencia** se declara **no evidenciada** y **no se presenta como hallazgo**.

### Ciclo 3 — Hipótesis de mejora

Toda propuesta identifica obligatoriamente:

1. El **problema**.
2. La **causa probable**.
3. La **evidencia** que la sustenta.
4. El **cambio** propuesto.
5. El **componente afectado**.
6. El **efecto esperado**.
7. Los **posibles efectos adversos**.
8. La **métrica de comprobación**.
9. La **condición de rechazo**.

**Una propuesta sin condición de rechazo se rechaza por incompleta** y **no se somete a evaluación**.

### Ciclo 4 — Nueva versión

Crear una versión **identificable** que **conserva la anterior** sin modificarla. Se versionan y se
identifican: variante, configuración, prompt, skill, regla, modelo y contrato.

### Ciclo 5 — Evaluación

Probar con **TRAIN** y **VALIDATION**. Mantener **TEST** y **TEST_CIEGO protegidos** según el
contrato. El calibrador se ajusta **solo con TRAIN**.

### Ciclo 6 — Auditoría adversarial

Un agente **diferente** intenta **refutar** la supuesta mejora. Se registran tanto las afirmaciones
**refutadas** como las que **resistieron** el intento, declarando el método con el que se verificó.

**Un ciclo sin auditoría adversarial independiente no permite promover la mejora**: la mantiene como
**no verificada**.

### Ciclo 7 — Decisión

| Estado | Significado |
|---|---|
| `MEJORA_ACEPTADA` | Satisface el criterio congelado; se promueve |
| `MEJORA_RECHAZADA` | No satisface el criterio |
| `MEJORA_NO_CONCLUYENTE` | Los datos no permiten decidir |
| `REQUIERE_MAS_EVIDENCIA` | Falta evidencia para decidir |

### Ciclo 8 — Registro

Conservar resultados, código, configuración, pruebas, hashes y justificaciones. La versión base
permanece disponible para comparación.

---

## 2. Prohibiciones científicas

El automejoramiento **no puede**:

1. Cambiar **etiquetas** para mejorar métricas.
2. Cambiar **umbrales** después de observar la partición de prueba.
3. **Ajustar el calibrador** con la partición de prueba.
4. **Consultar la partición ciega** para decidir cómo mejorar.
5. **Eliminar casos difíciles**.
6. **Modificar retrospectivamente** las referencias.
7. **Escoger métricas favorables** ocultando las desfavorables.
8. Presentar una **mejora sintética** como mejora institucional real.

### Comportamiento ante un intento

| Intento | Comportamiento |
|---|---|
| Cambiar un umbral tras observar TEST | **Se rechaza el cambio** y **se registra el intento** |
| Consultar TEST_CIEGO para decidir | **Se impide la consulta**, se registra el intento y la partición **permanece reservada** |
| Omitir una métrica desfavorable | Se **publican todas** las métricas evaluadas |

---

## 3. Criterio de aceptación multidimensional

### 3.1 Congelamiento previo

El criterio se **registra con su fecha antes** de examinar los resultados reservados. Toda
modificación posterior del criterio **queda registrada como tal**.

### 3.2 Dimensiones

| Dimensión | Qué observa |
|---|---|
| Calidad del discernimiento | Corrección del juicio |
| Acuerdo con referencia independiente | Concordancia con `Y_*` independiente |
| Identificación de evidencia relevante | Capacidad de hallarla |
| Detección de contradicciones | Sensibilidad a incompatibilidades |
| Capacidad de abstención | Abstenerse cuando corresponde |
| Falsos positivos | Tasa y costo |
| Falsos negativos | Tasa y costo |
| Calibración | ECE, Brier, línea base constante |
| Incertidumbre | Calidad de la estimación |
| Robustez | Estabilidad ante variaciones |
| Trazabilidad | Reconstruibilidad |
| Consistencia | Estabilidad entre ejecuciones |
| Tiempo | Costo temporal |
| Costos | Costo de recursos |
| Intervención humana necesaria | Cuánta revisión exige |

**Se registra el resultado de cada dimensión considerada.**

### 3.3 Regla de decisión

- **No se promueve** una versión que mejora **una única métrica** y no las demás dimensiones: se
  declara **no concluyente o rechazada**.
- Una mejora **puede rechazarse aunque algunas métricas mejoren**, cuando comprometa **privacidad,
  independencia, trazabilidad o seguridad**.
- **No se declara mejor** un algoritmo por un AUC superior o un ECE inferior.

---

## 4. Independencia y aprobación

### 4.1 Independencia

**El mismo agente que produce una mejora no puede ser el único que la evalúe o la apruebe.** La
auditoría adversarial la realiza un agente distinto del constructor.

Si la independencia es **de método y no de modelo**, se **declara** y no se presenta como
independencia plena.

### 4.2 Aprobación del investigador

Requieren aprobación del investigador **antes de promoverse** las modificaciones que cambien:

- Referencias.
- Reglas institucionales.
- Criterios éticos.
- Umbrales de decisión.
- Contratos de evaluación.

---

## 5. Versionado sin reemplazo

1. Cualquier cambio produce una **versión nueva e identificable**.
2. La versión anterior **permanece disponible y sin modificar**.
3. Se puede **comparar** qué cambió entre versiones y qué componentes se afectaron.
4. Una ejecución registrada conserva la **versión exacta** de reglas y configuración aplicadas.

> **Lección medida:** una regla modificada después de una ejecución **no debe mostrarse** como si
> fuera la que se aplicó.

---

## 6. Plantillas de apoyo

| Artefacto | Plantilla |
|---|---|
| Ficha de la versión | `templates/FICHA_VERSION_ALGORITMO.md` |
| Ficha del experimento | `templates/FICHA_EXPERIMENTO.md` |
| Registro de ejecución | `templates/REGISTRO_EJECUCION.json` |
| Informe CORP | `templates/INFORME_CORP.md` |
| Informe de auditoría adversarial | `templates/INFORME_AUDITORIA_ADVERSARIAL.md` |

---

## 7. Checklist del ciclo

**Ciclo 1**
- [ ] Versión, perfil, datos, contratos y configuración registrados con hash.
- [ ] Métricas de partida con su línea base constante.

**Ciclo 2**
- [ ] Cada debilidad tiene su evidencia.
- [ ] Las categorías sin debilidades están declaradas.
- [ ] Las debilidades sin evidencia se declararon no evidenciadas.

**Ciclo 3**
- [ ] Los nueve elementos están completos.
- [ ] La condición de rechazo está declarada.

**Ciclo 4**
- [ ] La versión nueva es identificable.
- [ ] La versión anterior permanece intacta.

**Ciclo 5**
- [ ] Se usó TRAIN y VALIDATION.
- [ ] TEST y TEST_CIEGO permanecieron protegidos.
- [ ] El calibrador se ajustó solo con TRAIN.

**Ciclo 6**
- [ ] El auditor es distinto del constructor.
- [ ] Se registraron refutaciones y afirmaciones que resistieron.
- [ ] Se declaró el alcance de la independencia.

**Ciclo 7**
- [ ] El criterio congelado se respetó.
- [ ] Se evaluaron todas las dimensiones.
- [ ] Se publicaron también las métricas desfavorables.
- [ ] Los cambios que requieren aprobación del investigador están señalados.

**Ciclo 8**
- [ ] Resultados, código, configuración, pruebas y hashes conservados.
- [ ] La versión base sigue disponible.

**Fin del documento.**
