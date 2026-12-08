# Protocolo de Bootstrap — remuestreo con estructura de dependencia

**Propósito.** Definir cómo se calculan intervalos de confianza por remuestreo cuando las unidades no
son independientes, y qué puede y qué no puede afirmarse con ellos.

**Regla central.** **El bootstrap no es validación externa.** Ejecutar miles de remuestreos no
convierte un resultado en evidencia de generalización.

---

## 1. Elección de la unidad de remuestreo

La unidad de remuestreo se elige según la **estructura de dependencia** de los datos, no por
comodidad.

| Estructura de los datos | Unidad de remuestreo |
|---|---|
| Unidades independientes | La unidad |
| Unidades agrupadas por asignatura, docente, grupo o expediente | **El grupo completo** |
| Unidades con componente conectado | **El componente** |
| Medidas repetidas de la misma unidad | **La unidad**, con todas sus medidas |

**Nunca se remuestrea por filas cuando hay agrupamiento.** Hacerlo subestima la varianza y produce
intervalos falsamente estrechos.

> **Lección medida:** se calcularon intervalos sobre unidades dependientes y hubo rondas con la
> unidad de remuestreo `NO_DOCUMENTADO`.

---

## 2. Procedimiento

1. **Identificar la estructura de dependencia** y declararla.
2. **Elegir la unidad de remuestreo** conforme a la tabla anterior.
3. **Fijar la semilla** y registrarla.
4. **Fijar el número de réplicas** (por ejemplo, 2.000) y registrarlo.
5. **Remuestrear con reemplazo** sobre la unidad elegida.
6. **Recalcular la métrica** en cada réplica.
7. **Construir la distribución** de resultados.
8. **Calcular el intervalo** y declarar el método (percentil, BCa, etc.).
9. **Registrar** todos los parámetros del procedimiento.
10. **Declarar el número de grupos independientes** involucrados.

---

## 3. Registro obligatorio

| Campo | Contenido |
|---|---|
| `semilla` | Semilla empleada |
| `n_replicas` | Número de réplicas |
| `unidad_remuestreo` | `unidad` · `grupo` · `componente` |
| `n_grupos_independientes` | Grupos involucrados |
| `metrica` | Métrica remuestreada |
| `particion` | Partición evaluada |
| `distribucion` | Resultados de las réplicas |
| `intervalo` | Intervalo resultante |
| `metodo_intervalo` | Percentil, BCa, etc. |
| `procedimiento` | Descripción reproducible |

**Sin semilla registrada, el remuestreo no es reproducible** y sus intervalos no son verificables.

---

## 4. Qué se puede y qué no se puede afirmar

| Afirmación | ¿Válida? |
|---|---|
| «El intervalo refleja la variabilidad por remuestreo sobre esta muestra» | **Sí** |
| «El intervalo acota la incertidumbre de la estimación» | **Sí, con las salvedades declaradas** |
| «El resultado está validado externamente» | **No** |
| «El resultado generaliza a otros datos» | **No** |
| «La métrica es estadísticamente significativa frente a otra» | **Solo con una prueba declarada** |
| «Miles de réplicas demuestran solidez» | **No** |

**Distinción clave:** el bootstrap caracteriza la **variabilidad dentro de la muestra disponible**.
La **validación externa** exige datos independientes que el diseño no posee por el solo hecho de
remuestrear.

---

## 5. Errores frecuentes

| Error | Consecuencia | Corrección |
|---|---|---|
| Remuestrear filas con datos agrupados | Intervalo demasiado estrecho | Remuestrear por grupo |
| No registrar la semilla | Resultado no reproducible | Registrar semilla siempre |
| No declarar la unidad de remuestreo | Intervalo no interpretable | Declararla explícitamente |
| Presentar el intervalo como validación externa | Afirmación científica falsa | Declarar que no lo es |
| Remuestrear sobre TEST_CIEGO para decidir | Destruye la reserva de la partición | No consultar TEST_CIEGO |
| Comparar intervalos de particiones distintas como si fueran la misma | Comparación inválida | Declarar la partición de cada uno |

---

## 6. Intervalos y comparación de versiones

Al comparar dos versiones del algoritmo:

1. Se comparan sobre **particiones comparables**.
2. Se presentan **ambas métricas con sus intervalos**.
3. Se declara **si el diseño permite atribuir** la diferencia.
4. Una diferencia dentro de los intervalos **no se declara superioridad**.
5. `SUPERIORIDAD_DE_UN_FLUJO` requiere evidencia atribuible.

---

## 7. Checklist

- [ ] La estructura de dependencia está identificada y declarada.
- [ ] La unidad de remuestreo corresponde a esa estructura.
- [ ] Con agrupamiento, se remuestreó **por grupos**, no por filas.
- [ ] La semilla está registrada.
- [ ] El número de réplicas está registrado.
- [ ] Se declaró el número de grupos independientes.
- [ ] La distribución y el método del intervalo están registrados.
- [ ] No se afirma validación externa por el remuestreo.
- [ ] No se consultó TEST_CIEGO para remuestrear decisiones de mejora.
- [ ] Las comparaciones declaran si el diseño permite atribuir la diferencia.

**Fin del documento.**
