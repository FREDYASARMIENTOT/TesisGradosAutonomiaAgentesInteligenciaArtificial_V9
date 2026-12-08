# Plataforma de Validación Experimental de Tesis

Plataforma web configurable para **diseñar, ejecutar y validar
experimentalmente** una tesis sobre discernimiento algorítmico con agentes de
inteligencia artificial y evaluación CORP.

**Versión:** 0.1.0 · **Idioma:** español (es-CO) · **Estado:** prototipo
funcional operativo, verificado por HTTP real.

---

## Qué hace

Permite modificar **sin tocar el código**:

- El contenido que se analiza y sus fuentes.
- Los roles, skills, agentes y subagentes.
- Los flujos de trabajo y sus secuencias.
- Las fases, reglas, criterios y umbrales.
- Los protocolos de evaluación humana y agéntica.
- Los parámetros estadísticos y los métodos de calibración CORP.
- Las configuraciones experimentales que se quieren comparar.
- La estructura y redacción progresiva del documento de tesis.

Y responde, con evidencia:

> ¿Un flujo de discernimiento basado en agentes de IA produce resultados
> diferentes, mejores, más consistentes o más confiables que un flujo humano o
> híbrido, y cómo demostrarlo estadísticamente?

**La plataforma no presupone que los agentes sean mejores.** Está construida
para permitir refutar esa hipótesis: si los datos no sostienen una diferencia,
el sistema **no declara ganador**.

---

## Advertencia sobre los datos

> **Todos los datos de demostración son sintéticos y seudónimos.** No
> constituyen validación empírica ni evaluación humana real.
>
> La plataforma **no permite** declarar validación humana cuando el número de
> evaluadores humanos reales es cero, y esa restricción es una puerta
> bloqueante, no una recomendación.

---

## Requisitos

- **Windows 11** (probado), Python **3.14**
- Dependencias: ver `requirements.txt`
- **No requiere** Docker, nube, red ni proveedor de modelos externo
- **No requiere** Node.js ni `pnpm`: la interfaz no tiene paso de compilación

---

## Instalación y ejecución

```powershell
# 1. Instalar dependencias
python -m pip install -r requirements.txt

# 2. Arrancar la plataforma
python -m uvicorn app.backend.main:app --host 127.0.0.1 --port 8077
```

Abra **http://127.0.0.1:8077** para la interfaz operativa, o
**http://127.0.0.1:8077/docs** para la documentación interactiva de la API.

La base de datos se crea automáticamente en `data/database/plataforma.db`.
Para usar otra ubicación:

```powershell
$env:PLATAFORMA_BD = "D:\ruta\a\mi_base.db"
python -m uvicorn app.backend.main:app --port 8077
```

---

## Verificación

La plataforma se entrega con evidencia reproducible. Cinco comandos:

```powershell
# 1. Guarda de privacidad: el repositorio no contiene datos personales reales
python scripts\verificar_sin_datos_reales.py

# 2. Suite completa de pruebas (350 pruebas en 6 suites)
python -m pytest tests/ -q

# 3. Demostración integral de extremo a extremo (27 pasos sobre HTTP simulado)
python scripts\demostracion_integral.py

# 4. Verificación del control de fuga entre particiones
python scripts\verificar_fuga_particiones.py

# 5. Despliegue real y verificación por red (19 verificaciones)
python -m uvicorn app.backend.main:app --port 8077
#   en otra terminal:
python scripts\verificar_despliegue_http.py http://127.0.0.1:8077
```

La evidencia de la demostración queda en
`artifacts/audit/resultado_demostracion.json`.

### Sobre la guarda de privacidad

`verificar_sin_datos_reales.py` es una **condición para publicar**, no una
recomendación. Durante la construcción, los casos positivos de las pruebas de
privacidad usaban un nombre y un número de documento **reales**, tomados del
archivo de diagnóstico del proyecto de origen. Publicar el repositorio habría
incrustado datos personales de una persona real en un repositorio público: el
mismo defecto (`ADV-R03-01`) que esta plataforma existe para prevenir.

Se sustituyeron por valores ficticios con la misma forma —un caso positivo de
prueba necesita la *forma* del dato, no el dato— y se dejó la guarda para que la
limpieza sea verificable y no una afirmación. Ejecútela antes de cada publicación.

---

## Recorrido de uso

1. **Proyectos y experimentos** — cree un proyecto (modo `SYNTHETIC_ONLY` por
   defecto) y un experimento.
2. **Contenidos y datos** — genere un banco sintético. Puede generar
   deliberadamente un banco **decidible** para comprobar que el control
   adversarial lo bloquea.
3. **Flujos de trabajo** — siembre los cuatro flujos iniciales (humano,
   agéntico, híbrido, multiagente) y verifique la ceguera de los evaluadores.
4. **Particiones y congelación** — construya las cuatro particiones por
   componentes conectados, ejecute las modalidades y congele las predicciones
   **antes** de leer etiquetas.
5. **Auditoría adversarial** — ejecute el informe completo. Si hay un hallazgo
   crítico, la congelación queda prohibida.
6. **Estadística y CORP** — calcule métricas con su cobertura y compare flujos
   con intervalos de confianza.
7. **Construcción de tesis** — genere el documento. Las afirmaciones sin
   evidencia aparecen como `PENDIENTE_DE_SOPORTE`.

---

## Principios de diseño

Estos principios no son decorativos: cada uno responde a un defecto **verificado**
en el proyecto de origen y está respaldado por una prueba.

| Principio | Defecto que lo motiva |
|---|---|
| Las particiones se construyen por **componentes conectados**, no por filas | `ADV-R03-02`: 49,6 % de TRAIN contaminado con disjunción de `unidad_id` en cero |
| La **decidibilidad** del banco es una puerta bloqueante | `ADV-R03-03`: el banco era decidible por construcción (I = 1,000) |
| La **circularidad** se mide con corrección de sesgo de muestra finita | `ADV2-R03-01`: la dependencia real era 11× la declarada |
| Toda métrica binaria viaja con su **cobertura** | `ADV-R03-08`: kappa 1,0 coexistía con 204 discrepancias |
| La **privacidad** es una compuerta de escritura, no una revisión posterior | `ADV-R03-01`: fuga de PII real en artefactos, con caso positivo de prueba |
| Los registros críticos son **append-only a nivel de motor** | `ADV-R03-06`: aparecieron 16 adjudicaciones reales frente a un registro de 0 bytes |
| **Bootstrap por grupos** por defecto | Pseudorreplicación medida: 3,22 unidades por asignatura |
| La configuración **congelada es inmutable** | Sin inmutabilidad, la reproducibilidad depende de la disciplina |
| La **calibración no es el desempeño** | Un AUC alto no demuestra calibración ni un ECE bajo demuestra discernimiento |

---

## Estructura del proyecto

```text
PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS/
├── app/                      # Interfaz y API
│   ├── backend/              # FastAPI, modelos ORM, conexión
│   ├── api/                  # Contratos Pydantic de entrada/salida
│   ├── services/             # Orquestación de dominio + persistencia
│   └── frontend/             # Interfaz web sin compilación
├── domain/                   # Reglas del protocolo
│   ├── experiments/          # Ciclo de vida y puertas de aceptación
│   ├── agents/               # Roles, skills, agentes y flujos
│   ├── evaluations/          # Circuitos humano y agéntico
│   └── thesis/               # Constructor inverso de la tesis
├── engines/                  # Cálculo puro, sin dependencia del dominio
│   ├── statistics/           # Métricas, calibración, incertidumbre
│   ├── adversarial/          # Decidibilidad, circularidad, fuga, privacidad
│   ├── probability/          # Cadena probabilística
│   ├── corp/                 # Evaluación CORP y comparación
│   └── orchestration/        # Generación sintética y ejecución
├── tests/                    # 6 suites: unit, integration, experimental,
│                             # statistical, privacy, adversarial
├── docs/                     # Inventarios, arquitectura, ADR, guías
├── scripts/                  # Verificación reproducible
├── artifacts/                # Informes, figuras, exportaciones, auditoría
├── configs/  data/           # Configuración y datos
└── requirements.txt
```

**Regla de dependencia:** `engines` no importa de `domain` ni de `app`. `domain`
no importa de `app`. El motor estadístico puede sustituirse sin tocar la
aplicación (RNF-006).

---

## Documentación

| Documento | Contenido |
|---|---|
| [00_INVENTARIO_TECNICO.md](docs/00_INVENTARIO_TECNICO.md) | Qué existe, qué falta y qué no se pudo verificar |
| [01_INVENTARIO_METODOLOGICO.md](docs/01_INVENTARIO_METODOLOGICO.md) | Rondas R01–R03, informe adversarial y umbrales |
| [02_RIESGOS_Y_CONTROLES.md](docs/02_RIESGOS_Y_CONTROLES.md) | Matriz de riesgos con su control y prueba |
| [03_DECISIONES_ARQUITECTURA.md](docs/03_DECISIONES_ARQUITECTURA.md) | Decisiones D-01..D-10 y los hallazgos que las obligan |
| [04_ARQUITECTURA_FUNCIONAL.md](docs/04_ARQUITECTURA_FUNCIONAL.md) | Mapa de módulos y flujo experimental |
| [05_MODELO_DATOS.md](docs/05_MODELO_DATOS.md) | Entidades, relaciones y append-only |
| [06_CONTRATOS_API.md](docs/06_CONTRATOS_API.md) | Endpoints y esquemas |
| [07_ADR_STACK_TECNOLOGICO.md](docs/07_ADR_STACK_TECNOLOGICO.md) | Justificación del stack |
| [08_MATRIZ_REQUERIMIENTOS.md](docs/08_MATRIZ_REQUERIMIENTOS.md) | Los 124 RF y 15 RNF con su estado real |
| [09_GUIA_USUARIO.md](docs/09_GUIA_USUARIO.md) | Recorrido paso a paso |
| [10_GUIA_DESARROLLO.md](docs/10_GUIA_DESARROLLO.md) | Cómo extender la plataforma |
| [11_LIMITACIONES_CONOCIDAS.md](docs/11_LIMITACIONES_CONOCIDAS.md) | Lo que la plataforma no puede hacer |

---

## Lo que la plataforma NO decide

Seis decisiones son del investigador y ninguna lógica las sustituye:

| ID | Decisión requerida |
|---|---|
| `REQ-01` | Autorizar el uso de datos reales |
| `REQ-02` | Nombrar evaluadores humanos reales (A, B, adjudicador C) |
| `REQ-03` | Resolver la tensión de alcance con el diseño rector |
| `REQ-04` | Rediseñar el generador de la referencia (riesgo `R-11`) |
| `REQ-05` | Firmar las decisiones D1–D8 pendientes |
| `REQ-06` | Reconciliar la definición de la unidad de análisis |

La plataforma construye el instrumento para resolverlas; no las resuelve.

---

## Licencia y procedencia

Proyecto construido desde cero en
`D:\Proyectos\TesisGradosAutonomiaAgentesInteligenciaArtificial_V9\PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS`.

El proyecto de origen (`..._V8`) se inspeccionó **únicamente en modo lectura**
para extraer antecedentes metodológicos y umbrales verificados. **Nada de V8 fue
modificado.** Los componentes reutilizables de V8 se reimplementaron con
contraste, no se copiaron (decisión D-06).
