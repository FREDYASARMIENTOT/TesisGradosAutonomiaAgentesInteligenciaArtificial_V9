# 10 — Guía de desarrollo

**Plataforma de Validación Experimental de Tesis** · versión 0.1.0

Esta guía explica cómo está construida la plataforma, cómo extenderla y qué
reglas no deben romperse.

---

## 1. Regla de dependencia

La arquitectura tiene una única regla estructural, y su violación es un defecto:

```text
        app  ──────────►  domain  ──────────►  engines
   (interfaz/API)      (protocolo)          (cálculo puro)
        │                                        ▲
        └──────────────►  app.backend  ──────────┘
                        (persistencia)      (sólo el servicio)
```

| Desde | Puede importar | No puede importar |
|---|---|---|
| `engines` | Sólo `engines` y librerías | `domain`, `app` |
| `domain` | `domain` y `engines` | `app` |
| `app.services` | Todo | — |
| `app.backend` | Todo | — |
| `app.frontend` | Nada (es JavaScript) | — |

**Por qué importa (RNF-006).** El motor estadístico debe poder sustituirse sin
tocar la aplicación. Si `engines/statistics/metrics.py` importara algo de
`domain`, reemplazar el motor obligaría a reescribir el dominio.

**Cómo verificarlo:**

```powershell
python scripts\verificar_dependencias.py
```

---

## 2. Dónde va cada cosa

| Quiero… | Voy a… |
|---|---|
| Añadir una métrica estadística | `engines/statistics/metrics.py` |
| Añadir un control adversarial | `engines/adversarial/controls.py` |
| Cambiar umbrales del protocolo | `engines/adversarial/controls.py:UMBRALES_PROTOCOLO` |
| Añadir una puerta de aceptación | `domain/experiments/lifecycle.py:PUERTAS` |
| Añadir un tipo de nodo de flujo | `domain/agents/models.py:TIPOS_NODO` |
| Añadir una modalidad experimental | `engines/orchestration/executor.py:PERFILES_MODALIDAD` |
| Añadir una tabla | `app/backend/db_models.py` |
| Añadir un endpoint | `app/backend/main.py` + esquema en `app/api/schemas.py` |
| Añadir lógica de negocio | `app/services/platform_service.py` |
| Añadir una sección de tesis | `domain/thesis/builder.py` |

---

## 3. Reglas que no deben romperse

### 3.1 Toda métrica binaria declara su cobertura

`ResultadoMetrica.cobertura` es un campo **obligatorio**. No existe un
constructor válido sin él.

```python
# Correcto
ResultadoMetrica(
    nombre="auc_roc", valor=0.72, particion="TEST", n=144,
    cobertura=Cobertura(n_total=240, n_evaluado=144, n_excluido=96),
)
```

**Motivo:** en el proyecto de origen se reportó una kappa de 1,0 que coexistía
con 204 discrepancias en categorías excluidas silenciosamente.

### 3.2 PAV y umbrales sólo se ajustan con TRAIN o VALIDATION

```python
ajustar_pav(p, y, particion_ajuste="TRAIN")        # correcto
ajustar_pav(p, y, particion_ajuste="TEST")         # ErrorDeContrato
derivar_umbral(p, y, particion="VALIDATION")       # correcto
derivar_umbral(p, y, particion="TEST")             # ErrorDeContrato
```

**Motivo:** ajustar con `TEST` invalida la evaluación fuera de muestra.

### 3.3 Las particiones exigen claves de bloqueo

```python
construir_particiones(unidades, claves_bloqueo=["asignatura", "docente"])  # correcto
construir_particiones(unidades, claves_bloqueo=[])                         # ErrorDeContrato
```

**Motivo:** `ADV-R03-02` midió 49,6 % de contaminación con disjunción de
`unidad_id` en cero.

### 3.4 El agente nunca recibe la referencia

```python
verificar_entradas_agente({"evidencia": "..."})                  # limpio
verificar_entradas_agente({"categoria_referencia": "POS"})       # bloqueado
```

`CAMPOS_PROHIBIDOS_AL_AGENTE` enumera los campos vetados. **Motivo:**
`ADV-R03-04` documentó un «oráculo» que leía la misma columna que el predictor.

### 3.5 La configuración congelada es inmutable

```python
if configuracion_inmutable(exp.estado):
    raise TransicionInvalida("...")
```

**Motivo:** sin inmutabilidad, la reproducibilidad depende de la disciplina de
quien opera.

### 3.6 El motor estadístico no sustituye valores

`construir_cadena` conserva `p_raw`, `p_bayes`, `p_declarada` y `p_corregida`
**separados**. Si un valor no existe, queda `None`; jamás se imputa con otro.

### 3.7 Las funciones estadísticas aceptan listas

Toda función de `engines/statistics/metrics.py` convierte su entrada con
`np.asarray`. **Motivo:** `aplicar_calibracion` devuelve una lista, y pasarla sin
convertir producía un `TypeError` en la indexación booleana — un fallo real
detectado durante la construcción.

---

## 4. Cómo añadir una métrica

```python
# 1. En engines/statistics/metrics.py
def mi_metrica(y: np.ndarray, p: np.ndarray) -> float | None:
    """Describe qué mide y qué supone."""
    if len(y) == 0:
        return None                      # nunca devolver 0 por ausencia
    y = np.asarray(y)
    p = np.asarray(p, dtype=float)       # aceptar listas
    return float(np.mean(p - y))

# 2. Registrarla en calcular_metricas_binarias
_reg("mi_metrica", mi_metrica(y, p), "No calculable sin observaciones")

# 3. Probarla en tests/statistical/test_motor_estadistico.py
def test_mi_metrica_es_cero_cuando_calibra_perfecto():
    assert mi_metrica(np.array([0, 1]), np.array([0.0, 1.0])) == pytest.approx(0.0)
```

**Reglas:** devolver `None` con motivo cuando no sea calculable; nunca inventar
un cero; documentar la suposición.

---

## 5. Cómo añadir un control adversarial

Un control debe emitir hallazgos con la estructura completa:

```python
Hallazgo(
    codigo="ADV-XXX-01",              # identificador único
    severidad="critico",              # critico|alto|medio|bajo|informativo
    titulo="...",                     # qué falla
    descripcion="...",                # qué se midió y contra qué umbral
    evidencia={"metrica": valor},     # números reproducibles
    ubicacion="archivo.py:funcion",   # dónde vive el control
    riesgo="...",                     # qué consequence tiene ignorarlo
    correccion="...",                 # cómo se arregla
    prueba_aceptacion="...",          # cómo demostrar que quedó resuelto
    control="nombre_del_control",
)
```

Y sobre todo: **añada un caso positivo de fallo.**

```python
def test_detecta_el_defecto_real(self):
    """Se construye el caso malo y se verifica que el control lo bloquea."""
    r = evaluar_mi_control(datos_deliberadamente_malos)
    assert r.veredicto == "BLOQUEA"

def test_no_acusa_a_datos_validos(self):
    """Un control que acusa a todo no sirve."""
    r = evaluar_mi_control(datos_independientes_por_construccion)
    assert r.veredicto == "PASA"
```

**La segunda prueba es tan importante como la primera.** Durante la
construcción, el control de circularidad acusaba a **todo** banco válido porque
el estimador de información mutua condicional está sesgado al alza. Sin la
prueba de no-acusación, el defecto habría pasado inadvertido.

---

## 6. Cómo añadir una puerta de aceptación

```python
# 1. Escribir el verificador
def _v_mi_condicion(ctx: dict[str, Any]) -> tuple[bool, str]:
    valor = ctx.get("mi_dato")
    return bool(valor), (
        "Se cumple porque ..." if valor else "Falta mi_dato"
    )

# 2. Registrarla en PUERTAS
("EN_PILOTO", "APROBADO_PARA_EJECUCION"): (
    ...
    Condicion("G-XX", "Descripción", _v_mi_condicion),
),

# 3. Alimentar el contexto en platform_service.contexto_experimento
#    (si el dato no está en el contexto, la puerta fallará siempre)
```

**Regla de diseño:** los verificadores son *fail-closed*. Si un verificador
lanza una excepción, la condición se considera **incumplida**.

---

## 7. Pruebas

### Estructura

| Suite | Qué prueba | Cuántas |
|---|---|---|
| `tests/unit/` | Ciclo de vida, flujos, ceguera, circuitos | ~90 |
| `tests/integration/` | La API por HTTP simulado | 56 |
| `tests/experimental/` | El recorrido completo y la reproducibilidad | 27 |
| `tests/statistical/` | Métricas contra valores de referencia y scipy | 73 |
| `tests/privacy/` | Compuerta de privacidad, con caso positivo | 33 |
| `tests/adversarial/` | Decidibilidad, circularidad, fuga, degeneración | 76 |

### Ejecutar

```powershell
python -m pytest tests/ -q                      # todo
python -m pytest tests/adversarial -v           # una suite
python -m pytest -k "fuga and not excede" -q    # por nombre
```

### Aislamiento

Cada prueba usa su propia base de datos temporal. La aplicación se importa una
vez por sesión y cada prueba sustituye `_fabrica` en `app.backend.main`, de modo
que las rutas usan otra base sin volver a registrarse.

**Nunca** haga que una prueba escriba en `data/database/`. El proyecto de origen
tenía pruebas con efectos de escritura, lo que impedía auditarlas sin alterar el
estado.

### El segundo oráculo

`scipy` está disponible en este entorno y se usa como **oráculo independiente**
en las pruebas estadísticas:

```python
def test_coincide_con_sklearn(self):
    from sklearn.metrics import roc_auc_score
    assert auc_roc(y, p) == pytest.approx(roc_auc_score(y, p), abs=1e-9)
```

Si su implementación y `scipy`/`sklearn` discrepan, hay un defecto en alguna de
las dos. **Motivo:** el motor del proyecto de origen se implementó a mano sin
contraste externo porque `scipy` no estaba disponible allí. Aquí sí lo está.

---

## 8. Migrar a PostgreSQL

| Elemento | Cambia | No cambia |
|---|---|---|
| Motor | `crear_motor()`: URL de conexión | — |
| Tipos JSON | `JSON` → `JSONB` en `type_annotation_map` | El contenido |
| Disparadores append-only | Sintaxis PL/pgSQL en lugar de SQLite | La intención y `verificar_append_only` |
| `PRAGMA foreign_keys` | Ya es el comportamiento por defecto | — |
| Claves primarias y restricciones | — | Todo |
| Contratos, dominio, motores | — | Todo |

```python
# En app/backend/database.py
url = "postgresql+psycopg://usuario:clave@host/plataforma"
motor = create_engine(url, future=True)
```

**Verificación obligatoria tras migrar:** ejecutar
`verificar_append_only(motor, tabla)` para cada una de las cuatro tablas. Si los
disparadores no se reinstalan, «append-only» sería una intención documentada y no
una propiedad del sistema.

---

## 9. Depuración

### Ver la cadena de auditoría

```powershell
curl http://127.0.0.1:8077/api/auditoria/verificar
```

Si `cadena_integra` es `false`, alguien modificó o eliminó un evento. El
resultado indica qué evento rompe la cadena.

### Reproducir una ejecución

Toda ejecución registra en `Ejecucion.versiones_usadas` el modelo, el prompt y
las herramientas. Con la misma semilla, la misma configuración y las mismas
unidades, `huella_ejecucion()` produce la misma huella.

### Los errores devuelven el mensaje real

`_manejar` en `app/backend/main.py` traduce excepciones de dominio a HTTP:

| Excepción | HTTP | Significado |
|---|---|---|
| `PuertaIncumplida` | 409 | Falta una condición de aceptación |
| `TransicionInvalida` | 409 | La máquina de estados no lo permite |
| `ViolacionDeProtocolo` | 422 | Se violó una regla del protocolo |
| `ViolacionDePrivacidad` | 422 | Se intentó publicar un dato protegido |
| `ErrorDeContrato` | 422 | La entrada no cumple el contrato del motor |
| `ValueError` | 400 | Entrada inválida |

**Nunca** sustituya estos mensajes por uno genérico: cuando el sistema rechaza
una operación metodológica, el usuario debe saber cuál.

---

## 10. Verificación antes de entregar

```powershell
python -m pytest tests/ -q
python scripts\demostracion_integral.py
python scripts\verificar_fuga_particiones.py
python -m uvicorn app.backend.main:app --port 8077
python scripts\verificar_despliegue_http.py http://127.0.0.1:8077
```

Los cuatro deben terminar sin fallos. El último escribe la evidencia en
`artifacts/audit/resultado_demostracion.json`.

---

## 11. Errores frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `ModuleNotFoundError: app.domain` | Import relativo mal escrito | `domain` y `engines` son hermanos de `app`: use import absoluto |
| `TypeError: only integer scalar arrays...` | Pasó una lista a una función estadística | Las funciones ya convierten; si añade una, convierta también |
| La puerta falla siempre | El dato no está en `contexto_experimento` | Añádalo en `platform_service.py` |
| La prueba pasa sola pero falla en la suite | Fuga de estado entre pruebas | Use el fixture `cliente` con base de datos aislada |
| `no such table` | No se llamó a `crear_esquema` | Llámelo tras crear el motor |
| El banco es decidible y no lo sabía | La referencia depende del fenotipo | Ejecute el informe adversarial; la puerta G-09 lo bloquea |
