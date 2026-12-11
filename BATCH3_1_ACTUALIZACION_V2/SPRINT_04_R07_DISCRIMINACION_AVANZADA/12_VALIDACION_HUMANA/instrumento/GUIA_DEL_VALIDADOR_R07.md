# GUÍA DEL VALIDADOR — R07-HV1

**Actividad:** Validación humana experta prospectiva del proceso de oferta académica
**Instrumento:** `R07-HV1-INSTR-1.0.0`
**Versión:** 1.0 (borrador para revisión)
**Idioma:** español de Colombia (es-CO)

> Guía de acompañamiento para la persona que valida. **No** contiene respuestas
> esperadas. Su función es que usted sepa qué se le pide y qué no.

---

## 1. Qué se le pide

Dos bloques, en sesiones separadas.

| Bloque | Qué hace usted | Tiempo |
|---|---|---|
| **A** | Revisa la representación del proceso y dice si es correcta, parcialmente correcta o incorrecta | 25–35 min |
| **B** | Revisa entre 10 y 15 expedientes **anonimizados** de casos y emite un juicio sobre cada uno | 60–90 min |

---

## 2. Qué NO se le pide

1. **No** se le pide aprobar el sistema de inteligencia artificial.
2. **No** se le pide evaluar a personas ni a docentes.
3. **No** se le pide confirmar una respuesta del sistema: **usted nunca verá una**.
4. **No** se le pide elegir una regla oficial entre las que están en conflicto.
5. **No** se le pide pronunciarse fuera de su ámbito funcional.

---

## 3. Seis reglas de trabajo

**Regla 1 · Responda solo por su ámbito.**
Si un caso corresponde a Decanatura, Hábitat, Registro y Control o un comité y no
a su función, la respuesta correcta es `FUERA_DE_COMPETENCIA`. No es un fallo:
es información valiosa.

**Regla 2 · Abstenerse es una respuesta válida.**
Si la evidencia no le permite juzgar, use `INDETERMINADO`. **No elija positivo o
negativo por completar el formulario.** Una respuesta forzada contamina el estudio.

**Regla 3 · La ausencia de dato no es prueba de incumplimiento.**
Si un campo no está informado, eso **no** demuestra que algo esté mal. El
instrumento separa expresamente `AUSENCIA_DE_EVIDENCIA` de
`EVIDENCIA_DE_INCUMPLIMIENTO`.

**Regla 4 · Lea primero, opine después.**
En el Bloque B recibirá el **expediente completo** antes de cualquier pregunta. Léalo
con calma. No hay límite de tiempo por caso.

**Regla 5 · Su juicio es individual.**
Responda sin consultar a la otra coordinadora. Si después hay una reunión de
consenso, se registrará **aparte**; su juicio inicial se conserva tal como lo emitió.

**Regla 6 · Los umbrales en conflicto se presentan como tales.**
Verá cuatro valores incompatibles para la decisión de apertura. No se le pide
elegir uno como oficial. Si no puede jerarquizarlos, **dígalo**: es un hallazgo
del estudio.

---

## 4. Cómo leer un expediente

Cada expediente tiene estas secciones:

| Sección | Qué muestra |
|---|---|
| **Identificación** | `CASO_HV-###`, periodo, ámbito, programa y asignatura **seudonimizados** |
| **Evidencias disponibles** | Cada una con su tipo, su fuente y su **fecha de disponibilidad** |
| **Estado de cada evidencia** | Positiva · negativa · ausente · contradictoria · insuficiente · posterior |
| **Regla relacionada** | Código y **estatus**: `[R]` relatada · `[D]` documentada · `[P]` propuesta · `[?]` por confirmar |
| **Contradicciones** | Declaradas explícitamente, si existen |
| **Datos ausentes** | Declarados como ausentes, **no** como cero |
| **Justificación de inclusión** | Por qué este caso está en la muestra |

### Sobre la temporalidad

Una evidencia marcada **`POSTERIOR`** se produjo **después** de publicar la
oferta. No estaba disponible cuando se decidió. Si un caso depende solo de
evidencia posterior, no puede juzgarse como si la decisión hubiera podido
anticiparla.

### Sobre el estatus de las reglas

- **`[R]`** — relatada en una sesión. Es un testimonio, pendiente de verificación
  documental.
- **`[D]`** — documentada en un archivo verificable.
- **`[P]`** — propuesta por un documento, no necesariamente aprobada.
- **`[?]`** — por confirmar. **No debe tratarse como regla vigente.**

Si la regla que usted aplicaría tiene estatus `[R]` o `[?]`, indíquelo. Que una
regla no esté documentada es un hallazgo, no un error suyo.

---

## 5. Las cinco clasificaciones

| Código | Cuándo usarlo |
|---|---|
| `CONSISTENTE` | La evidencia **respalda** la coherencia del caso en el ámbito evaluado |
| `NO_CONSISTENTE` | Hay evidencia **suficiente** de contradicción o incumplimiento aplicable |
| `INDETERMINADO` | La evidencia **no permite** emitir juicio |
| `CONTRADICTORIO` | Las fuentes **sostienen afirmaciones incompatibles** entre sí |
| `FUERA_DE_COMPETENCIA` | El caso requiere **otra instancia o especialidad** |

**Diferencia clave entre `INDETERMINADO` y `CONTRADICTORIO`:**

- `INDETERMINADO` → *no hay información suficiente*.
- `CONTRADICTORIO` → *hay información, pero se contradice*.

---

## 6. Sobre los constructos

El estudio distingue tres cosas y **solo le pedirá juzgar las dos primeras**:

| | Qué es | ¿Se le pide juzgar? |
|---|---|---|
| **C1** | Cumplimiento y consistencia normativa | **Sí** |
| **C2** | Coherencia del contenido institucional | **Sí** |
| **C3** | Uso operativo posterior (ocupación, inscripción) | **No** |

**¿Por qué C3 no se juzga?** Porque el uso posterior no es sinónimo de calidad.
Una asignatura con alta ocupación no es necesariamente más coherente, y una con
baja ocupación no es automáticamente defectuosa. Mezclar uso con calidad sería un
error metodológico, y el estudio lo evita deliberadamente.

---

## 7. Antes de empezar: casos de capacitación

Antes del bloque real resolverá **12 casos sintéticos**. Sirven para que usted se
familiarice con el instrumento.

Están marcados `CASO_SINTETICO_DE_CAPACITACION_NO_EVALUABLE` porque:

- Son **inventados** para practicar, no son casos reales.
- **Sus respuestas a ellos no cuentan como datos del estudio.**
- No tienen respuesta correcta predeterminada: sirven para calibrar el uso del
  instrumento, no para evaluarle.

---

## 8. Qué pasa con sus respuestas

| Aspecto | Compromiso |
|---|---|
| Aparecerá como | Identificador funcional (`VAL_...`), nunca por su nombre |
| Uso | Académico, para la tesis |
| Desacuerdos | Se **conservan**, no se promedian ni se eliminan |
| Retiro | Puede retirarse en cualquier momento sin consecuencia |
| Grabación | Solo si autorizó expresamente |
| Citas textuales | Solo si autorizó expresamente |

---

## 9. Limitación que debe conocer

Usted participó en la reconstrucción del proceso y pudo haber aportado criterios
que el estudio utiliza. Por eso su juicio **no es completamente independiente**
del conocimiento que se usó para diseñar el estudio.

Esto **no invalida** su aporte: su juicio es valioso como evidencia de validez de
contenido y consistencia interpretativa. Pero se declara como **sesgo de
incorporación** y limita lo que el estudio puede concluir.

---

## 10. Preguntas frecuentes

**¿Tengo que responder todo?**
No. Puede abstenerse en cualquier pregunta. En el Bloque B, `INDETERMINADO` y
`FUERA_DE_COMPETENCIA` son respuestas válidas y frecuentemente correctas.

**¿Qué pasa si no estoy de acuerdo con la representación del proceso?**
Ese es exactamente el propósito del Bloque A. Señale qué es incorrecto y por qué.
La representación proviene de un borrador (PR-I v0.8) que **espera** su validación.

**¿Esto evalúa mi trabajo?**
No. No se usa para evaluar desempeño ni se comunica a sus superiores con ese fin.

**¿Esto aprueba el sistema de la Universidad?**
No. Su validación es experta, no institucional. La aprobación formal es una
decisión de la autoridad competente y es independiente de esta actividad.

**¿Puedo ver cómo quedaron los resultados?**
Sí. Puede solicitar los resultados agregados al investigador.

**¿Qué hago si un caso no es de mi competencia?**
Marque `FUERA_DE_COMPETENCIA` e indique a qué instancia debería remitirse. Eso
ayuda a mapear correctamente las responsabilidades del proceso.
