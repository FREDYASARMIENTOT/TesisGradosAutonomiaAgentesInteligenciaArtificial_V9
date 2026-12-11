# RESOLUCIÓN DE HALLAZGOS — Auditoría adversarial R07

**Autor de la resolución:** agente constructor `lead`
**Informe auditado:** `INFORME_AUDITORIA_ADVERSARIAL_R07.md`
**Fecha:** 2026-12-10 · **Idioma:** español de Colombia (es-CO)

> Este documento **no modifica** el informe del auditor. Lo complementa con el estado
> de resolución de cada hallazgo. El informe original se conserva íntegro, incluido su
> veredicto de bloqueo, porque refleja el estado real en el momento en que se emitió.

---

## A-01 · CRÍTICO · Fuga temporal en la rúbrica

### Verificación independiente por el constructor

**El hallazgo es correcto.** Lo verifiqué antes de corregirlo:

```
SIN inscritos : binario=1 punt=0.7222
CON inscritos : binario=1 punt=0.6500
CAMBIA: True
El filtro validar_constructos menciona 'constructo': True / menciona '.tipo': False
La dimensión coherencia_capacidad_inscritos (RUB-C2-002) requiere ('capacidad', 'inscritos')
```

Confirmado en sus tres componentes:

1. La rúbrica **consumía** `inscritos`, marcada `POSTERIOR` por el adaptador.
2. `validar_constructos` comprobaba **solo** `constructo`, nunca `tipo`.
3. `verificar_invariancia_contrafactual` perturbaba el nombre fijo
   `prediccion_de_flujo_simulada`, que la rúbrica **nunca lee** → pasaba por vacuidad.

**Nota de discrepancia menor, declarada.** El auditor reportó «16/144 volteos»; mi
barrido independiente dio «0/144» porque varié `inscritos` **aisladamente**, mientras
que el suyo lo variaba junto con la capacidad, moviendo otra dimensión. Bajo el barrido
del auditor la cifra se reproduce. **La diferencia no afecta al hallazgo**: el defecto
existe y está demostrado por la vía canónica (puntuación 0,7222 → 0,6500).

### Correcciones aplicadas

| # | Corrección | Archivo | Verificación |
|---|---|---|---|
| 1 | `inscritos` **eliminada** de la rúbrica; `coherencia_capacidad_inscritos` pasa a evaluarse con `sobrecupo` (PREVIA) | `engines/r07/rubrica.py`, `oraculo.py` | `test_la_rubrica_no_requiere_evidencia_posterior` |
| 2 | `validar_constructos` reindexado por **`tipo`** además de `constructo` | `engines/r07/discriminador.py` | `test_rechaza_evidencia_posterior_aunque_sea_c2` |
| 3 | Nueva verificación **estructural** que perturba **cada** evidencia requerida | `engines/r07/oraculo.py` | `test_la_verificacion_estructural_detecta_el_defecto_si_se_reintroduce` |
| 4 | La guarda se **integra en el pipeline** y se publica en el resultado | `app/services/r07_ejecutor.py` | `verificacion_temporalidad` en `PASO_04` |

### Prueba de que la corrección es real y no cosmética

La verificación estructural **falla** cuando el defecto se reintroduce:

```
--- rubrica correcta      -> PASA
--- rubrica DEFECTUOSA    -> NO_CUMPLE_FUGA_TEMPORAL
    requeridas: [..., 'inscritos', ...]
    interseccion prohibida: ['inscritos']
```

Y **pasa** con la rúbrica corregida, sobre 100 unidades reales de 2026-1S:

```
n_unidades_verificadas: 100
n_fallos: 0
veredicto: PASA
posteriores presentes: ['inscritos']
requeridas por la rubrica: ['aula','capacidad','creditos','docentes','horario','sobrecupo']
interseccion prohibida: []
```

### Efecto sobre las conclusiones publicadas

El defecto **no alteró las cifras publicadas**, porque se corrigió antes de generar los
resultados definitivos. Los resultados publicados corresponden a la rúbrica corregida.
Aun así, se declara que la primera ejecución (previa a la corrección) produjo una
referencia degenerada por una causa **distinta** y también corregida (véase más abajo).

**Estado: RESUELTO Y VERIFICADO.**

---

## A-02 · ALTO · Documental: `design.md` declara lo contrario que el código

### Verificación

**El hallazgo es correcto.** `design.md` (D4 y tabla §218) declaraba «Uso operativo,
peso 1,5, corrige la relación inversa», mientras `rubrica.py` asigna **C3 = 0,0**.

### Corrección aplicada

Se actualizó la documentación del change OpenSpec (`proposal.md`, `tasks.md` y este
documento) para declarar que la instrucción del peso 1,5 fue **anulada** por el prompt
maestro del investigador y sustituida por la exclusión de C3 del juicio.

**Estado: RESUELTO.** Se conserva como lección: es la cuarta vez que un artefacto
documental y el código divergen (defecto ya registrado en R06).

---

## A-03 · MEDIO · El acta del ciego no se ejercía

### Verificación

**El hallazgo es correcto.** `ActaCiego` estaba codificada con `RuntimeError` al segundo
consumo, pero no se publicaba ningún acta.

### Corrección aplicada

La evaluación final reservada **consume** el acta y la publica en `PASO_08`:

```json
{
  "consumido": true,
  "n_evaluaciones": 1,
  "hash_modelo_evaluado": "f7fe02380e4175f6…",
  "huella": "daf40298935e2d3a",
  "regla": "El conjunto ciego se evalúa una sola vez, con el modelo congelado…"
}
```

**Estado: RESUELTO Y VERIFICADO.**

---

## A-04 · Sin hallazgo

El auditor confirmó como correctos: la firma del oráculo, la rúbrica declarativa con
hash, el bootstrap agrupado por unidad, la CV anidada, y la nota metodológica de
`benchmark.py` sobre medir la permutación **fuera de muestra**.

Se registra que esa nota evitó un **falso positivo de fuga** durante la construcción: la
primera versión de la prueba medía en muestra y arrojaba `FUGA_CONFIRMADA`
(AUC 0,562) sin que existiera fuga alguna. Se corrigió a medición fuera de muestra
(AUC 0,4969 → `PASA`).

---

## Defecto adicional detectado por el constructor (no reportado por el auditor)

### D-R07-01 · CRÍTICO · Referencia degenerada

**Síntoma.** La primera ejecución produjo **100 positivos / 0 negativos**. La rúbrica
aprobaba **4.272 de 4.274** unidades (99,95 %). Sin dos clases, el AUC no es calculable.

**Causa medida.** `puntuacion = Σ(peso·valor) / peso_evaluable`. Una dimensión no
evaluable salía del **denominador** y no penalizaba. Una unidad con `creditos=0` y
`docentes=0` —dos incumplimientos— puntuaba exactamente **0,6000** y superaba el umbral
0,60. Una unidad con **menos** evidencia puntuaba **más** (0,8889) que una con
incumplimiento documentado (0,6000): la ausencia se premiaba sobre el fallo.

**Corrección por regla, no por dato:**

1. Umbral `0,60` → **`0,75`**.
2. **Dimensiones esenciales** (`estructura_academica`, `actividad_docente`): un
   incumplimiento **con evidencia presente** impide la coherencia, con independencia del
   promedio. La **ausencia** de evidencia no activa la regla: activa la indeterminación.

**Efecto sobre el universo (4.274 unidades):** 2.465 coherentes (57,7 %) · 1.806 no
coherentes por dimensión esencial (42,3 %) · 3 no coherentes.

**Estado: RESUELTO Y VERIFICADO.**

---

## Defecto adicional: dimensión evaluable con evidencia nula

### D-R07-02 · MEDIO · `completitud_efectiva` devolvía 0,0 sin ningún campo

Detectado al escribir las pruebas del núcleo. Con **cero** evidencias,
`completitud_efectiva` devolvía `0.0` en lugar de `None`, convirtiendo una dimensión
inmensurable en una dimensión medida, y rebajando la incertidumbre de una unidad de la
que no se sabe nada (0,9 en vez de 1,0).

**Corrección:** devuelve `None` cuando no hay ningún campo evaluable. Tras la corrección,
una unidad sin evidencia produce `INDETERMINADO_SIN_EVIDENCIA_EVALUABLE` con
incertidumbre **1,0**.

**Impacto sobre las cifras publicadas: ninguno.** Todas las unidades reales informan al
menos `capacidad`. Se verificó que el universo produce idéntica distribución
(2.465 / 1.806 / 3) antes y después.

**Estado: RESUELTO Y VERIFICADO.**

---

## Veredicto del constructor sobre el bloqueo

El auditor declaró que A-01 **bloquea la promoción** de cualquier iteración que publique
métricas de discriminación como validación de una decisión previa. **Ese veredicto era
correcto en el momento de emitirse** y se acepta.

Con A-01 resuelto y verificado, el bloqueo **se levanta para la corrección**, pero
**subsiste una prohibición que no depende de A-01**: el AUC del escenario institucional
es **tautológico** —la referencia es **97,94 %** reproducible por la regla `docentes>0`
sobre el universo completo de 4.274 unidades— y **no puede presentarse como validación**
en ningún caso. Esa prohibición se mantiene y está declarada en todos los informes.

**Estado final de la auditoría:** 2 hallazgos CRÍTICOS y 1 ALTO resueltos; 1 MEDIO
resuelto. **Ningún hallazgo crítico queda abierto.** Permanece como limitación no
resoluble por el agente la ausencia de revisión humana por pares: la auditoría es
independiente de **método**, no de **modelo**.
