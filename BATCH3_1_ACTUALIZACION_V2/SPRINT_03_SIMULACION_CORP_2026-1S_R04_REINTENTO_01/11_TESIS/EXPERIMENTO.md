# EXPERIMENTO — R04 REINTENTO 01

**Ronda:** `SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01`
**Idioma:** es-CO · **Política:** DSH-ES-GLOBAL-001

---

## 1. Diseño

Estudio del **ciclo institucional de gestión de la oferta académica** mediante
actores simulados con criterios diferenciados, comparado contra una referencia
sintética independiente y evaluado con análisis CORP completo.

**Factor bajo estudio:** el rol revisor (Secretaría Académica vs Registro y Control)
y el flujo (humano simulado, agéntico, híbrido, multiagente).

**Unidad de observación:** el **expediente de gestión** de una unidad de oferta,
con todas sus versiones vinculadas.

---

## 2. Fuente

| Atributo | Valor |
|---|---|
| Archivo | `Oferta academica por 2026-1S.xlsx` |
| SHA-256 | `47d76e67…46e1b0` **verificado en cada ejecución** |
| Unidades | 4.274 |
| Actividades | 31.944 |
| Universos de filas | brutas 31.945 · útiles 31.944 · descartada 1 (pie de impresión) |

**Modo de apertura:** solo lectura. La fuente **nunca** se modifica.

---

## 3. Dos niveles de análisis

```
Nivel 1 — UNIDAD DE OFERTA
  UNIDAD_OFERTA_ACADEMICA = Periodo + Id. Asignatura + Grupo
  4.274 unidades

      │  una unidad puede tener VARIAS versiones
      ▼

Nivel 2 — EXPEDIENTE DE GESTIÓN
  expediente_id → versiones: BORRADOR → DEVUELTA → AJUSTADA → CERRADA
                            → ENMIENDA_POST_CIERRE → PUBLICADA
  4.274 expedientes, 15.859 versiones
```

**Regla de partición:** todas las versiones de un expediente caen en la **misma
partición**, para impedir fuga entre versiones de la misma oferta.

---

## 4. Generación de los datos sintéticos

### 4.1 Overlay de novedades

15 escenarios declarados en `REGLAS_GENERACION_ESCENARIOS.json`, con pesos
explícitos. Cada transformación registra:

`case_id` · `unidad_id` · `version_origen` · `version_derivada` · `campo` ·
`valor_original_seudonimizado` · `valor_sintetico` · `tipo_novedad` · `motivo` ·
`regla_aplicada` · `is_synthetic` · `fecha_simulada` · `hash_version`

### 4.2 Escenarios cubiertos

Sin novedad · académica · operativa · simultánea · información incompleta ·
contradictoria · horario/grupo · inconsistencia docente · diferencia de versión ·
cambio post-cierre · afecta inscripción · caso limítrofe · asimetría entre roles ·
corrección parcial · reincidencia.

### 4.3 Advertencia

La fuente es una **fotografía**, no un historial. **Todos** los ciclos, devoluciones
y enmiendas son **sintéticos**. Los escenarios **no** estiman la frecuencia real de
novedades institucionales.

---

## 5. Actores simulados

| Actor | Perspectiva | Naturaleza |
|---|---|---|
| `COORDINADOR_ACADEMICO_SIMULADO` | Construye y corrige. **No evalúa su propia oferta** | Simulación |
| `EVALUADOR_A_SECRETARIA_ACADEMICA` | Coherencia académica | Simulación |
| `EVALUADOR_B_REGISTRO_CONTROL` | Viabilidad operativa de inscripción | Simulación |
| `ORACULO_SINTETICO_R04` | Referencia. **Oculto, no participa** | Referencia |

**Rúbricas independientes** con sensibilidades invertidas declaradas:

| Tipo de novedad | Sensibilidad A | Sensibilidad B |
|---|---:|---:|
| Académica | **0,95** | 0,50 |
| Operativa | 0,55 | **0,95** |
| Ambas | 0,85 | 0,90 |
| Operativa sutil | 0,30 | **0,75** |

**Umbrales:** A devuelve sobre 0,45 · B sobre 0,55.

---

## 6. Procedimiento

1. Verificar SHA-256 y **abortar** si no coincide.
2. Seudonimizar con HMAC-SHA256, claves DPAPI fuera del árbol.
3. **Control de ausencia:** `DOC_SIN_ASIGNAR`, con aborto si se viola.
4. Construir los dos bancos (base y desafío).
5. Derivar el **oráculo** de los escenarios declarados (antes de evaluar).
6. Ejecutar el ciclo: evaluación independiente A y B → consolidación → devolución
   → ajuste → revalidación → cierre → enmienda post-cierre → publicación.
7. Calcular probabilidades por rol y por flujo.
8. Ajustar PAV **solo en TRAIN**; aplicar sin reajuste.
9. Medir ECE, Brier, LogLoss, AUC, PR-AUC y descomposición de Murphy.
10. Ejecutar contraste de permutación con valor-p empírico.
11. Medir acuerdo, divergencia, ciclo y comparación de flujos.
12. Ejecutar 31 pruebas y 6 mutantes.
13. Someter a auditoría adversarial independiente.
14. Sellar con hash canónico y verificar de solo lectura.

---

## 7. Eventos objetivo

### Evento 1 — `Y_REQUIERE_DEVOLUCION_INICIAL`
La versión inicial contiene una novedad que obliga a devolverla.
**Prevalencia:** 0,7227.

### Evento 2 — `Y_OFERTA_LISTA_PARA_PUBLICACION`
La versión final no conserva novedades bloqueantes.
**Prevalencia:** 0,9092.

Los eventos **no se mezclan** ni comparten denominadores.

---

## 8. Lo que el diseño NO permite

| Limitación | Motivo |
|---|---|
| Comparación humano vs máquina | No hay evaluadores humanos reales |
| Validación institucional | La fuente es una oferta, no un registro de uso |
| Estimar prevalencia real de novedades | Los pesos de escenario son de diseño |
| Emitir `INSTITUCIONALIZADO_VERIFICADO` | Exige evidencia institucional real |
| Independencia de modelo | El auditor es el mismo modelo |

---

## 9. Reproducibilidad

```powershell
cd BATCH3_1_ACTUALIZACION_V2\SPRINT_03_SIMULACION_CORP_2026-1S_R04_REINTENTO_01
python scripts\boveda_rt01.py inicializar
python scripts\fuente_rt01.py
python scripts\escenarios_rt01.py
python scripts\actores_rt01.py
python scripts\workflow_rt01.py
python scripts\estadistica_rt01.py
python scripts\acuerdo_rt01.py
python scripts\diagnostico_evento2_rt01.py
python scripts\diagnostico_escalamiento_rt01.py
python scripts\figuras_rt01.py
python scripts\pruebas_rt01.py
python scripts\informes_rt01.py
python scripts\manifiestos_rt01.py
python scripts\verificar_rt01.py
```

**Semilla:** `20260104`. Todas las rutas se resuelven con verificación de hash.
