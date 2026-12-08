# Design — r04-reproducibility-and-security-remediation

> Este documento contiene **decisiones arquitectónicas y técnicas**. Los requisitos de
> comportamiento viven en `specs/`. Aquí se explica *cómo* se satisfacen.

## 1. Contexto y restricciones

| Restricción | Origen | Consecuencia de diseño |
|---|---|---|
| V9 es el proyecto principal; no se crea V10 ni otro repositorio | Instrucción del investigador | Todo el código nuevo vive en `PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/` |
| La fuente Excel y la bóveda de seudonimización no se modifican | Regla de protección | La guarda las **lee** en memoria; nunca las escribe |
| No se hacen commits ni push sin autorización | Regla de protección | Este cambio deja el trabajo en el árbol; la publicación es una decisión aparte |
| No se altera el historial sin autorización | Regla de protección | La limpieza histórica se **documenta**, no se ejecuta |
| No se sobrescriben los informes de auditoría de R04 | Instrucción del investigador | El cierre es un documento nuevo (enmienda), no una edición |
| R04 no se modifica ni se reescribe | Instrucción del investigador | Las correcciones se aplican a V9 y al cierre documental |
| Todo en español (es-CO) | `openspec/config.yaml` | Encabezados y palabras clave SHALL/MUST en inglés |

## 2. Privacidad: rediseño de la guarda

### 2.1 El defecto de diseño, con precisión

La guarda actual busca valores **conocidos** porque los tiene escritos. Ese diseño
tiene tres fallas encadenadas:

1. **Porta lo que vigila.** Para buscar un nombre hay que escribirlo. El archivo que
   existe para impedir la fuga es la fuga.
2. **Se reescribe a sí misma.** `main()` hace `ruta.write_text(contenido)` sobre
   cualquier archivo versionado que contenga un valor de `SUSTITUCIONES` — incluido
   ella misma. Ejecutarla produce `M scripts/verificar_sin_datos_reales.py` en
   `git status`.
3. **Se autodestruye.** Al sustituir sus propios literales, la tupla queda como
   `("PERSONA SINTETICA DE PRUEBA", "PERSONA SINTETICA DE PRUEBA")`. La sustitución se
   vuelve una identidad y la verificación posterior pierde su referencia. La guarda
   funciona **una sola vez**, y sólo por accidente.

**Evidencia reproducida** (verificada durante el diagnóstico): la ejecución devuelve
`EXIT=1` con `RESULTADO: NO_CUMPLE — quedan datos reales` señalando el propio archivo de
la guarda, y deja ese archivo modificado en el árbol de trabajo (`git status` lo reporta).
Es decir: la guarda **sí detecta** la PII, y la detecta **porque la contiene**. El valor
concreto no se reproduce aquí, conforme a la regla de no exposición.

### 2.2 Diseño propuesto

```
FUENTES AUTORIZADAS (solo lectura, en memoria)
  ├── bóveda de seudonimización  (si está disponible)
  └── archivo fuente autorizado  (si está disponible)
              │
              ▼  extracción en memoria, nunca persistida
      ┌───────────────────────────────┐
      │  Conjunto de identificadores  │  ← nunca se imprime ni se escribe
      └───────────────────────────────┘
              │
              ▼
  ESCÁNER (solo lectura sobre el árbol versionado)
    ├── fuentes dinámicas  → identificadores reales, en memoria
    ├── patrones genéricos → formas de dato (documento, correo, teléfono)
    └── control positivo   → dato sintético plantado debe detectarse
              │
              ▼
  VEREDICTO + código de salida  (sin exponer ningún valor)
```

**Decisión: la guarda deja de sustituir y pasa a sólo detectar.** La sustitución
automática es lo que la obligaba a conocer los valores y a escribir en el repositorio.
Separar "detectar" de "corregir" elimina las tres fallas a la vez: sin literales, sin
escritura, sin autodestrucción. La corrección pasa a ser una acción humana deliberada.

**Decisión: comparación por huella, no por valor.** Cuando la fuente autorizada está
disponible, la guarda calcula una **huella** (HMAC con clavija de proceso) de cada
identificador y de cada token del texto candidato, y compara huellas. Así el valor
nunca entra en la salida ni en memoria de forma reidentificable por terceros. Si la
fuente no está disponible, opera en **modo degradado** con patrones genéricos y lo
declara.

**Decisión: binarios por intento de lectura.** Se conserva la lógica actual (intentar
leer como UTF-8 y descartar el fallo) porque es más robusta que una lista de
extensiones, que fue exactamente el defecto que dejó pasar el JavaScript de la interfaz
según registra el `CHANGELOG`.

### 2.3 Alternativas descartadas

| Alternativa | Por qué se descarta |
|---|---|
| Guardar los valores **hasheados** en la guarda | Un hash de un nombre propio o de una cédula es reversible por fuerza bruta: el espacio de documentos colombianos es pequeño. Migrar el problema no es resolverlo |
| Lista de **fragmentos** parciales del apellido | Sigue siendo PII, y produce falsos positivos con apellidos legítimos no relacionados |
| Mantener la guarda actual y **borrar los literales** | La guarda dejaría de detectar cualquier cosa: quedaría una verificación vacua que siempre pasa. Es exactamente el antipatrón que R04 documenta en ADV-R04-05 |
| Usar una **lista negra externa** versionada | La lista negra sería el nuevo portador de la PII |
| Solo patrones genéricos | No puede detectar un nombre propio, que es el caso real que ocurrió |

## 3. ADV-R04-07: reemplazo del contraste

### 3.1 Causa raíz

El criterio publicado es, literalmente:

```python
"dentro_del_rango_H0": bool(obs_gan <= ganancias.max())
```

`ganancias.max()` es el **máximo muestral de 200 réplicas**, un estadístico de orden
extremo. Su esperanza crece con el número de réplicas `B`, y
`Pr(rechazo) = F(T_obs)^B → 0`. Con `F(0,080) ≈ 0,43` y `B = 200`, la probabilidad de
rechazo es del orden de `10⁻⁷³`. **Duplicar el cómputo hace el resultado más difícil de
rechazar**: la lógica de la inferencia está invertida.

### 3.2 Reemplazo

```text
T        = ganancia sobre azar (exactitud del mejor predictor por firma − azar)
H0       = modelo declarado, con semilla registrada
B        = número de réplicas FIJADO ANTES del análisis
p        = (1 + #{b : T_b ≥ T_obs}) / (B + 1)
ee       = sqrt(p(1−p)/B)                       ← error de Monte Carlo
rechazo  ⟺ p ≤ α,  con α declarado a priori
T0       = banda de indiferencia = CONVENCIÓN DE DOMINIO
```

**Decisiones de diseño:**

- La corrección `(1 + …) / (B + 1)` evita el valor-p exactamente cero, que es inválido
  y además ininterpretable con `B` finito.
- `B` se dimensiona por el error de Monte Carlo admisible, no por costumbre. Para
  distinguir `p = 0,05` de `p = 0,01` con `ee ≈ 0,007` hace falta `B ≈ 1.000`;
  `B = 200` da `ee ≈ 0,0154` y resulta insuficiente en esa región.
- La simulación **debe publicar el vector de réplicas y la semilla**. Sin las réplicas
  crudas, un auditor independiente sólo puede leer el resumen del constructor — que es
  precisamente el límite que la auditoría de R04 declaró no verificable.
- El umbral `0,20` se reetiqueta como **convención de dominio**, con su origen real
  documentado.

### 3.3 Consecuencia que debe publicarse

Aplicando el criterio correcto al resultado de R04 (`T_obs = 0,080253`, percentil
empírico 39,5), el valor-p es aproximadamente `0,61`. **No se rechaza H0.** El criterio
defectuoso ocultaba este resultado. La enmienda debe declararlo explícitamente; no se
ajustan los datos para obtener otro veredicto.

## 4. ADV-R04-05: pruebas mutantes

### 4.1 El defecto de las pruebas vacuas

La "sección 5" de los cinco `test_rol_f*` **declara** una intención de vigilancia sin
ejecutar una aserción de comportamiento sobre el motor. Una prueba así pasa siempre, y
por tanto no distingue un motor correcto de uno alterado.

### 4.2 Diseño de la mutación

```text
1. Copiar el módulo del motor a un directorio temporal.
2. Aplicar UNA mutación de comportamiento (p. ej. clip 0.01/0.99 → 0.0001/0.9999).
3. Verificar que la mutación se escribió de verdad (leer la copia).
4. Ejecutar la prueba de rol objetivo contra la COPIA mutada.
5. Clasificar el resultado en una de cuatro categorías excluyentes.
```

**Clasificación obligatoria del resultado:**

| Categoría | Criterio | ¿Cuenta como prueba superada? |
|---|---|---|
| Detección mediante aserción | Falla por `AssertionError` de comportamiento | **Sí** |
| Error inesperado | Falla por otra excepción (`KeyError`, `TypeError`…) | **No** |
| Mutante no detectado | La prueba pasa con el motor mutado | **No** (prueba inefectiva) |
| Línea base intacta | Sin mutación, la prueba pasa | Condición previa |

**Decisión clave:** un `KeyError` **no** se contabiliza como detección. Un motor roto
que lanza una excepción no demuestra que la prueba *vigile* el comportamiento: podría
estar fallando por una razón ajena a lo que afirma comprobar. La auditoría de R04
registró exactamente este caso (M1 detectaba por `KeyError`).

**Decisión: el mutante debe ser de comportamiento, no de firma.** Cambiar el clip de
probabilidades altera la salida del motor de forma observable; renombrar una función
no. Se exige que el mutante cambie un valor que la prueba afirma vigilar.

## 5. R3-R04-01 / R3-R04-03: manifiesto estable

### 5.1 Causa raíz

El manifiesto sella artefactos que el propio runner **regenera**, y el procedimiento
de verificación documentado **ejecuta ese runner**. Verificar modifica lo verificado:
un auditor externo que siga el procedimiento concluirá que el árbol fue alterado
cuando sólo lo verificó.

### 5.2 Separación estricta

```text
FASE 1 — GENERACIÓN   (escribe)
  ejecuta runners → produce resultados
  salidas dinámicas → directorio de trabajo, NO sellado

FASE 2 — VERIFICACIÓN (SOLO LECTURA)
  recalcula y compara contra el manifiesto
  PROHIBIDO escribir, PROHIBIDO ejecutar runners que regeneren

FASE 3 — SELLADO      (escribe, una vez, al final)
  sella únicamente artefactos finales estables
  excluye explícitamente todo producto no determinista
```

**Decisión: el manifiesto separa dos clases de artefacto.** *Productos deterministas*
(sellables: el resultado es función de la entrada y la semilla) frente a *resultados
temporales* (no sellables: registros de ejecución, marcas de tiempo, salidas
intermedias). Sellarlos obliga a que el sello se rompa en cada ejecución.

**Decisión: la verificación se vuelve un modo explícito y read-only.** No basta con
documentar "no ejecute el runner": la verificación debe ser incapaz de escribir.

## 6. R3-R04-02 y ADV-R04-08: coherencia de cifras

### 6.1 Causa raíz común

Ambos hallazgos comparten una sola causa: **el documento se editó sin reejecutar el
comando**. ADV-R04-08 es el caso del comando del diagnóstico; R3-R04-02 es el caso de
las cifras del informe final.

### 6.2 Tratamiento

- **Distinguir tres universos de filas** que hoy se confunden: *filas brutas de Excel*
  (todas las celdas del archivo), *registros útiles* (tras descartar columnas y filas
  no informativas) y *filas de pie de impresión* (metadatos que el archivo arrastra).
  La discrepancia `31945 0 31944` frente a `31945 0 31945` proviene de confundirlos.
- **Recalcular toda cifra desde su artefacto** antes de publicarla, y no editar el
  número a mano.
- **Calificar `18/18`** como resultado **exclusivo del experimento C**, publicando junto
  a él las coincidencias residuales de A y B, que no son simultáneamente nulas.

### 6.3 Advertencia detectada durante el diagnóstico

Las cifras del informe de R04 **ya derivaron a una tercera generación**: el manifiesto
declara un número de archivos distinto del que citan tanto la auditoría como el informe
vigente. Esto confirma que la causa raíz sigue activa y que el cambio debe instalar un
**recálculo verificable**, no un conjunto de correcciones puntuales.

## 7. Directorios vacíos

Se revisan los nueve directorios sin archivos. La decisión se toma **contra el diseño
aprobado** de R04, no por conveniencia: se pueblan los que el diseño exige y se
eliminan los que no forman parte de él. **No se crean archivos vacíos** para simular
completitud: un `.gitkeep` que aparenta un componente inexistente es una afirmación
falsa sobre el estado del proyecto.

## 8. Cierre adversarial

```text
AGENTE CONSTRUCTOR            AGENTE ADVERSARIAL (independiente)
  aplica correcciones   ──►     reejecuta los controles
  NO puede cerrar               NO participó en la construcción
  sus propios hallazgos         NO aprueba sus propias correcciones
                    │
                    ▼
        MATRIZ DE CIERRE
        hallazgo → estado anterior → corrección → prueba →
        resultado reproducido → responsable → estado final
                    │
        ┌───────────┴───────────┐
        ▼                       ▼
   todas verificadas      alguna sin verificar
        │                       │
        ▼                       ▼
     APRUEBA          APRUEBA_CON_CONDICIONES
                      (pendientes registrados)
```

**Decisión: el veredicto no se promueve por optimismo.** `APRUEBA` sólo se declara tras
verificar todas las condiciones. Si alguna queda abierta, se conserva
`APRUEBA_CON_CONDICIONES` y se registran los pendientes con su estado.

## 9. Riesgos de la implementación

| # | Riesgo | Mitigación |
|---|---|---|
| 1 | La nueva guarda no detecta un nombre propio sin acceso a la bóveda | Modo degradado declarado + patrones de columna protegida; el control positivo se mantiene |
| 2 | Los fixtures sintéticos podrían colisionar con personas reales | Se generan con forma válida pero valores no asignados, y se documenta su carácter sintético |
| 3 | Corregir las cifras de R04 podría interpretarse como reescribir la ronda | El cierre es un documento de **enmienda** que conserva el informe original intacto |
| 4 | Publicar `p ≈ 0,61` debilita una afirmación previa de la tesis | Es el resultado correcto. Ocultarlo sería el defecto, no el hallazgo |
| 5 | Reescribir el historial publicado rompe clones existentes | Se documenta con su impacto y **no se ejecuta** sin autorización |
