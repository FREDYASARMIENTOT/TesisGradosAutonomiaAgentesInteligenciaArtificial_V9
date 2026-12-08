/* Interfaz operativa de la Plataforma de Validación Experimental de Tesis.
 *
 * Sin dependencias externas y sin paso de compilación (decisión D-10).
 * Cada botón ejecuta una acción real contra la API: no hay botones decorativos.
 */

const API = "";

/* ------------------------------------------------------------------ */
/* Utilidades                                                          */
/* ------------------------------------------------------------------ */

async function pedir(ruta, opciones = {}) {
  const respuesta = await fetch(API + ruta, {
    headers: { "Content-Type": "application/json" },
    ...opciones,
  });
  const texto = await respuesta.text();
  let datos = null;
  try { datos = texto ? JSON.parse(texto) : null; } catch (_) { datos = texto; }
  if (!respuesta.ok) {
    const detalle = (datos && datos.detail) ? datos.detail : texto;
    throw new Error(typeof detalle === "string" ? detalle : JSON.stringify(detalle));
  }
  return datos;
}

const esc = (v) => String(v ?? "")
  .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

function veredicto(v) {
  const clase = ["PASA", "NO_CUMPLE", "BLOQUEA", "NO_APLICA"].includes(v)
    ? v : "NO_CUMPLE";
  return `<span class="veredicto ${clase}">${esc(v)}</span>`;
}

function mensaje(tipo, texto) {
  return `<div class="mensaje ${tipo}">${esc(texto)}</div>`;
}

function num(v, d = 4) {
  if (v === null || v === undefined) return "no calculable";
  if (typeof v === "number") return Number.isInteger(v) ? String(v) : v.toFixed(d);
  return esc(v);
}

function hallazgos(lista) {
  if (!lista || !lista.length) return "";
  return lista.map((h) => `
    <div class="hallazgo ${esc(h.severidad || "medio")}">
      <div class="codigo">${esc(h.codigo || "")} · severidad ${esc(h.severidad || "")}</div>
      <div class="titulo">${esc(h.titulo || "")}</div>
      <div>${esc(h.descripcion || "")}</div>
      ${h.correccion ? `<div class="nota"><strong>Corrección:</strong> ${esc(h.correccion)}</div>` : ""}
      ${h.prueba_aceptacion ? `<div class="nota"><strong>Prueba de aceptación:</strong> ${esc(h.prueba_aceptacion)}</div>` : ""}
    </div>`).join("");
}

function ocupar(boton, fn) {
  return async (...args) => {
    const original = boton.textContent;
    boton.disabled = true;
    boton.textContent = "Ejecutando…";
    try { await fn(...args); }
    catch (e) { return e; }
    finally { boton.disabled = false; boton.textContent = original; }
  };
}

async function mostrarError(id, error) {
  const el = document.getElementById(id);
  if (el) el.innerHTML = mensaje("error", error.message || String(error));
}

/* ------------------------------------------------------------------ */
/* Navegación                                                          */
/* ------------------------------------------------------------------ */

document.querySelectorAll("#menu button").forEach((b) => {
  b.addEventListener("click", () => {
    document.querySelectorAll("#menu button").forEach((x) => x.classList.remove("activo"));
    document.querySelectorAll(".vista").forEach((x) => x.classList.remove("activa"));
    b.classList.add("activo");
    const vista = document.getElementById("vista-" + b.dataset.vista);
    if (vista) vista.classList.add("activa");
  });
});

/* ------------------------------------------------------------------ */
/* Carga de selectores                                                 */
/* ------------------------------------------------------------------ */

let estado = { proyectos: [], experimentos: [], flujos: [] };

async function recargar() {
  estado.proyectos = await pedir("/api/proyectos");
  const salud = await pedir("/api/salud");
  document.getElementById("puntoEstado").className = "punto ok";
  document.getElementById("textoEstado").textContent =
    `operativa · v${salud.version} · ${salud.n_proyectos} proyecto(s) · ${salud.n_experimentos} experimento(s)`;

  const panel = await pedir("/api/panel");
  estado.experimentos = panel.experimentos || [];

  const opProyectos = estado.proyectos
    .map((p) => `<option value="${esc(p.proyecto_id)}">${esc(p.nombre)}</option>`).join("");
  const opExperimentos = estado.experimentos
    .map((e) => `<option value="${esc(e.experimento_id)}">${esc(e.nombre)} [${esc(e.estado)}]</option>`).join("");

  ["eProyecto", "fProyecto"].forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.innerHTML = opProyectos || "<option value=''>— sin proyectos —</option>";
  });
  ["tExperimento", "cExperimento", "paExperimento", "ejExperimento",
   "adExperimento", "esExperimento", "cfExperimento", "teExperimento"].forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.innerHTML = opExperimentos || "<option value=''>— sin experimentos —</option>";
  });

  if (estado.proyectos.length) {
    const flujos = await pedir(`/api/proyectos/${estado.proyectos[0].proyecto_id}/flujos`);
    estado.flujos = flujos;
    document.getElementById("cegFlujo").innerHTML = flujos
      .map((f) => `<option value="${esc(f.workflow_id)}">${esc(f.nombre)}</option>`).join("");
    document.getElementById("listaFlujos").innerHTML = flujos.length
      ? flujos.map((f) => `
          <div class="indicador">
            <div class="valor" style="font-size:14px">${esc(f.workflow_id)}</div>
            <div class="etiqueta">${esc(f.modalidad)} · v${esc(f.version)} · hash ${esc(f.hash)}</div>
          </div>`).join("")
      : "<p class='nota'>No hay flujos sembrados todavía.</p>";
  }

  document.getElementById("listaExperimentos").innerHTML = estado.experimentos.length
    ? `<table><thead><tr><th>ID</th><th>Nombre</th><th>Estado</th><th>Sintético</th><th>Congelado</th></tr></thead><tbody>${
        estado.experimentos.map((e) => `<tr>
          <td>${esc(e.experimento_id)}</td><td>${esc(e.nombre)}</td>
          <td>${esc(e.estado)}</td>
          <td>${e.es_sintetico ? "sí" : "no"}</td>
          <td>${e.congelado ? "sí" : "no"}</td></tr>`).join("")
      }</tbody></table>`
    : "<p class='nota'>No hay experimentos.</p>";

  document.getElementById("panelResumen").innerHTML = `
    <div class="indicador"><div class="valor">${panel.n_proyectos}</div><div class="etiqueta">Proyectos</div></div>
    <div class="indicador"><div class="valor">${panel.n_experimentos}</div><div class="etiqueta">Experimentos</div></div>
    <div class="indicador"><div class="valor">${panel.n_predicciones}</div><div class="etiqueta">Predicciones registradas</div></div>
    <div class="indicador"><div class="valor">${panel.n_evaluaciones}</div><div class="etiqueta">Evaluaciones humanas</div></div>
    <div class="indicador"><div class="valor">${panel.n_resultados_estadisticos}</div><div class="etiqueta">Resultados estadísticos</div></div>
    <div class="indicador"><div class="valor">${panel.n_eventos_auditoria}</div><div class="etiqueta">Eventos de auditoría</div></div>`;

  const cond = panel.condiciones_incumplidas || [];
  document.getElementById("panelCondiciones").innerHTML = cond.length
    ? `<table><thead><tr><th>Código</th><th>Experimento</th><th>Destino</th><th>Condición</th><th>Detalle</th></tr></thead><tbody>${
        cond.map((c) => `<tr><td>${esc(c.codigo)}</td><td>${esc(c.experimento_id)}</td>
          <td>${esc(c.destino)}</td><td>${esc(c.descripcion)}</td>
          <td>${esc(c.detalle)}</td></tr>`).join("")}</tbody></table>`
    : mensaje("ok", "No hay condiciones críticas incumplidas pendientes.");
}

/* ------------------------------------------------------------------ */
/* Acciones                                                            */
/* ------------------------------------------------------------------ */

const ESTADOS = ["EN_CONFIGURACION", "EN_REVISION_METODOLOGICA",
  "APROBADO_PARA_PILOTO", "EN_PILOTO", "APROBADO_PARA_EJECUCION", "CONGELADO",
  "EN_EJECUCION", "EN_EVALUACION", "EN_ANALISIS", "CERRADO", "BLOQUEADO"];
document.getElementById("tDestino").innerHTML =
  ESTADOS.map((e) => `<option value="${e}">${e}</option>`).join("");

document.getElementById("btnCrearProyecto").addEventListener("click", ocupar(
  document.getElementById("btnCrearProyecto"), async () => {
    try {
      await pedir("/api/proyectos", { method: "POST", body: JSON.stringify({
        proyecto_id: document.getElementById("pId").value.trim(),
        nombre: document.getElementById("pNombre").value.trim(),
        investigador_responsable: document.getElementById("pResp").value.trim(),
        modo_datos: document.getElementById("pModo").value,
        autorizacion_datos_reales: false,
      })});
      await recargar();
    } catch (e) { await mostrarError("listaExperimentos", e); }
  }));

document.getElementById("btnCrearExperimento").addEventListener("click", ocupar(
  document.getElementById("btnCrearExperimento"), async () => {
    try {
      const claves = document.getElementById("eClaves").value
        .split(",").map((s) => s.trim()).filter(Boolean);
      await pedir("/api/experimentos", { method: "POST", body: JSON.stringify({
        experimento_id: document.getElementById("eId").value.trim(),
        proyecto_id: document.getElementById("eProyecto").value,
        nombre: document.getElementById("eNombre").value.trim(),
        objetivo: document.getElementById("eObjetivo").value.trim(),
        claves_bloqueo: claves,
      })});
      await recargar();
    } catch (e) { await mostrarError("listaExperimentos", e); }
  }));

document.getElementById("btnTransicion").addEventListener("click", ocupar(
  document.getElementById("btnTransicion"), async () => {
    try {
      const r = await pedir(
        `/api/experimentos/${document.getElementById("tExperimento").value}/transicion`,
        { method: "POST", body: JSON.stringify({
          destino: document.getElementById("tDestino").value }) });
      const filas = (r.condiciones || []).map((c) => `<tr>
        <td>${esc(c.codigo)}</td><td>${esc(c.descripcion)}</td>
        <td>${c.cumple ? "✔" : "✘"}</td><td>${esc(c.detalle)}</td></tr>`).join("");
      document.getElementById("resultadoTransicion").innerHTML = `
        <div class="salida">
          ${r.permitida ? mensaje("ok", "Transición permitida: todas las condiciones críticas se cumplen.")
                        : mensaje("error", r.motivo || "Transición rechazada.")}
          ${filas ? `<table><thead><tr><th>Código</th><th>Condición</th><th>Cumple</th><th>Detalle</th></tr></thead><tbody>${filas}</tbody></table>` : ""}
        </div>`;
      await recargar();
    } catch (e) { await mostrarError("resultadoTransicion", e); }
  }));

document.getElementById("btnGenerar").addEventListener("click", ocupar(
  document.getElementById("btnGenerar"), async () => {
    try {
      const r = await pedir(
        `/api/experimentos/${document.getElementById("cExperimento").value}/unidades/sinteticas`,
        { method: "POST", body: JSON.stringify({
          n_unidades: Number(document.getElementById("cN").value),
          unidades_por_asignatura: Number(document.getElementById("cUPA").value),
          semilla: Number(document.getElementById("cSemilla").value),
          generar_decidible: document.getElementById("cDecidible").checked,
        })});
      const dist = Object.entries(r.distribucion_categorias || {})
        .map(([k, v]) => `<tr><td>${esc(k)}</td><td class="num">${v}</td></tr>`).join("");
      const vg = (r.metricas_generacion || {}).verificacion_generacion;
      document.getElementById("resultadoContenido").innerHTML = `
        <div class="salida">
          ${mensaje("info", `${r.n_unidades} unidades generadas con semilla ${r.semilla}.`)}
          ${r.metricas_generacion && r.metricas_generacion.advertencia
            ? mensaje("error", r.metricas_generacion.advertencia) : ""}
          <table><thead><tr><th>Categoría</th><th class="num">n</th></tr></thead><tbody>${dist}</tbody></table>
          ${vg ? `<p class="nota">Verificación del generador · I(clase;fenotipo|evidencia) =
            ${num(vg.I_clase_fenotipo_dado_evidencia_bits)} bits ·
            cumple independencia: <strong>${vg.cumple_independencia}</strong></p>` : ""}
          <p class="nota">${esc(r.nota || "")}</p>
        </div>`;
    } catch (e) { await mostrarError("resultadoContenido", e); }
  }));

document.getElementById("btnPruebaPrivacidad").addEventListener("click", ocupar(
  document.getElementById("btnPruebaPrivacidad"), async () => {
    try {
      const r = await pedir("/api/privacidad/verificar", {
        method: "POST", body: JSON.stringify({
          filas: [
            { unidad_id: "SYN-U00001", nombre_estudiante: "PERSONA SINTETICA DE PRUEBA",
              numero_documento: "9000000001", docente: "DOCENTE SINTETICO DE PRUEBA" },
            { unidad_id: "SYN-U00002", nombre_estudiante: "[REDACTADO]",
              numero_documento: "[REDACTADO]", docente: "[REDACTADO]" },
          ],
          clasificacion: {
            unidad_id: "identificadora", nombre_estudiante: "personal",
            numero_documento: "personal", docente: "personal",
          },
        })});
      document.getElementById("resultadoPrivacidad").innerHTML = `
        <div class="salida">
          ${r.permitido
            ? mensaje("error", "DEFECTO: la compuerta permitió publicar datos personales.")
            : mensaje("ok", `Compuerta funcionando: ${r.n_hallazgos} valores protegidos bloqueados. ${esc(r.motivo || "")}`)}
          <pre>${esc(JSON.stringify(r.hallazgos, null, 2))}</pre>
        </div>`;
    } catch (e) { await mostrarError("resultadoPrivacidad", e); }
  }));

document.getElementById("btnSembrar").addEventListener("click", ocupar(
  document.getElementById("btnSembrar"), async () => {
    try {
      const r = await pedir(
        `/api/proyectos/${document.getElementById("fProyecto").value}/flujos/sembrar`,
        { method: "POST" });
      await recargar();
      document.getElementById("listaFlujos").insertAdjacentHTML("afterbegin",
        mensaje("ok", `${r.n_creados} flujos creados y publicados (inmutables por hash).`));
    } catch (e) { await mostrarError("listaFlujos", e); }
  }));

document.getElementById("btnCeguera").addEventListener("click", ocupar(
  document.getElementById("btnCeguera"), async () => {
    try {
      const r = await pedir(
        `/api/flujos/${document.getElementById("cegFlujo").value}/ceguera`,
        { method: "POST", body: JSON.stringify({ nodos_ciegos: ["n1", "n2"] }) });
      document.getElementById("resultadoCeguera").innerHTML = `
        <div class="salida">
          ${veredicto(r.veredicto)}
          ${r.cumple ? mensaje("ok", "Los evaluadores ciegos no pueden consultar los campos prohibidos.")
                     : mensaje("error", "Existen nodos ciegos con acceso a campos prohibidos.")}
          <pre>${esc(JSON.stringify({ campos_prohibidos: r.campos_prohibidos,
            violaciones: r.violaciones }, null, 2))}</pre>
        </div>`;
    } catch (e) { await mostrarError("resultadoCeguera", e); }
  }));

document.getElementById("btnParticiones").addEventListener("click", ocupar(
  document.getElementById("btnParticiones"), async () => {
    try {
      const claves = document.getElementById("paClaves").value
        .split(",").map((s) => s.trim()).filter(Boolean);
      const r = await pedir(
        `/api/experimentos/${document.getElementById("paExperimento").value}/particiones`,
        { method: "POST", body: JSON.stringify({
          claves_bloqueo: claves,
          semilla: Number(document.getElementById("paSemilla").value) }) });
      const m = r.metricas || {};
      const por = Object.entries(m.por_particion || {}).map(([k, d]) => `<tr>
        <td>${esc(k)}</td><td class="num">${d.n}</td>
        <td class="num">${num(d.proporcion_real, 3)}</td>
        <td class="num">${num(d.proporcion_objetivo, 3)}</td>
        <td class="num">${num(d.desviacion, 3)}</td></tr>`).join("");
      const peor = m.peor_contaminacion || {};
      document.getElementById("resultadoParticiones").innerHTML = `
        <div class="salida">
          ${veredicto(r.veredicto)}
          ${r.bloquea_ejecucion
            ? mensaje("error", r.motivo || "Las particiones bloquean la ejecución.")
            : mensaje("ok", "Las particiones no presentan fuga por las claves declaradas.")}
          <p class="nota">Componentes de bloqueo: <strong>${num(m.n_componentes, 0)}</strong> ·
            componente máximo: ${num(m.tamano_maximo_componente, 0)} ·
            contaminación máxima: <strong>${num(peor.fraccion_maxima)}</strong></p>
          <table><thead><tr><th>Partición</th><th class="num">n</th>
            <th class="num">Real</th><th class="num">Objetivo</th>
            <th class="num">Desviación</th></tr></thead><tbody>${por}</tbody></table>
          ${hallazgos(r.hallazgos)}
        </div>`;
    } catch (e) { await mostrarError("resultadoParticiones", e); }
  }));

document.getElementById("btnEjecutar").addEventListener("click", ocupar(
  document.getElementById("btnEjecutar"), async () => {
    try {
      const partes = document.getElementById("ejParticiones").value
        .split(",").map((s) => s.trim()).filter(Boolean);
      const r = await pedir(
        `/api/experimentos/${document.getElementById("ejExperimento").value}/ejecutar`,
        { method: "POST", body: JSON.stringify({
          modalidad: document.getElementById("ejModalidad").value,
          particiones: partes }) });
      window.__ultimoRun = r.run_id;
      document.getElementById("resultadoEjecucion").innerHTML = `
        <div class="salida">
          ${mensaje("ok", `Corrida ${esc(r.run_id)} completada: ${r.n_predicciones} predicciones.`)}
          <pre>${esc(JSON.stringify(r.resumen, null, 2))}</pre>
          <p class="nota">Use el botón «Congelar predicciones» para la corrida
            <strong>${esc(r.run_id)}</strong> antes de leer etiquetas.</p>
        </div>`;
    } catch (e) { await mostrarError("resultadoEjecucion", e); }
  }));

document.getElementById("btnCongelar").addEventListener("click", ocupar(
  document.getElementById("btnCongelar"), async () => {
    try {
      if (!window.__ultimoRun) throw new Error("Ejecute primero un flujo.");
      const r = await pedir(
        `/api/experimentos/${document.getElementById("ejExperimento").value}/congelar?run_id=${encodeURIComponent(window.__ultimoRun)}`,
        { method: "POST" });
      document.getElementById("resultadoEjecucion").innerHTML += `
        <div class="salida">
          ${mensaje("ok", `${r.n_predicciones} predicciones congeladas. Hash del manifiesto: ${r.hash_manifiesto.slice(0, 24)}…`)}
          <p class="nota">Inmutabilidad: ${esc(r.inmutabilidad)}. Registro append-only:
            el motor rechaza UPDATE y DELETE.</p>
        </div>`;
    } catch (e) { await mostrarError("resultadoEjecucion", e); }
  }));

document.getElementById("btnInforme").addEventListener("click", ocupar(
  document.getElementById("btnInforme"), async () => {
    try {
      const r = await pedir(
        `/api/experimentos/${document.getElementById("adExperimento").value}/adversarial/informe`);
      const controles = (r.controles || []).map((c) => `<tr>
        <td>${esc(c.control)}</td><td>${veredicto(c.veredicto)}</td>
        <td class="num">${(c.hallazgos || []).length}</td></tr>`).join("");
      document.getElementById("resultadoAdversarial").innerHTML = `
        <div class="salida">
          ${veredicto(r.veredicto)}
          ${r.congelacion_permitida
            ? mensaje("ok", "Congelación permitida: no hay controles bloqueantes.")
            : mensaje("error", "La congelación NO está permitida: existen controles críticos sin resolver.")}
          <table><thead><tr><th>Control</th><th>Veredicto</th><th class="num">Hallazgos</th></tr></thead><tbody>${controles}</tbody></table>
          ${hallazgos(r.hallazgos)}
          <p class="nota">${esc(r.nota || "")}</p>
        </div>`;
    } catch (e) { await mostrarError("resultadoAdversarial", e); }
  }));

document.getElementById("btnPermutacion").addEventListener("click", ocupar(
  document.getElementById("btnPermutacion"), async () => {
    try {
      const r = await pedir("/api/adversarial/permutacion", {
        method: "POST", body: JSON.stringify({
          probabilidades: Array.from({ length: 200 }, (_, i) =>
            Math.min(0.99, Math.max(0.01, 0.3 + 0.35 * ((i * 37) % 100) / 100))),
          etiquetas: Array.from({ length: 200 }, (_, i) => (i % 3 === 0 ? 1 : 0)),
          n_replicas: 400 }) });
      document.getElementById("resultadoPermutacion").innerHTML = `
        <div class="salida">
          ${veredicto(r.veredicto)}
          <pre>${esc(JSON.stringify(r, null, 2))}</pre>
        </div>`;
    } catch (e) { await mostrarError("resultadoPermutacion", e); }
  }));

document.getElementById("btnCorp").addEventListener("click", ocupar(
  document.getElementById("btnCorp"), async () => {
    try {
      const r = await pedir("/api/estadistica/corp", {
        method: "POST", body: JSON.stringify({
          experimento_id: document.getElementById("esExperimento").value,
          particion: document.getElementById("esParticion").value,
          n_bins: Number(document.getElementById("esBins").value),
          n_replicas_bootstrap: 400 }) });
      const filas = Object.entries(r.metricas || {}).map(([k, m]) => `<tr>
        <td>${esc(k)}</td><td class="num">${num(m.valor)}</td>
        <td class="num">${m.n}</td>
        <td class="num">${num(m.cobertura && m.cobertura.cobertura, 3)}</td>
        <td>${esc(m.motivo_no_calculable || "")}</td></tr>`).join("");
      const conf = (r.tabla_confiabilidad || []).filter((f) => f.n > 0).map((f) => `<tr>
        <td class="num">${f.bin}</td><td class="num">${f.n}</td>
        <td class="num">${num(f.probabilidad_media, 3)}</td>
        <td class="num">${num(f.frecuencia_observada, 3)}</td>
        <td class="num">${num(f.diferencia, 3)}</td></tr>`).join("");
      document.getElementById("resultadoCorp").innerHTML = `
        <div class="salida">
          ${mensaje("info", "Las métricas incluyen siempre su cobertura: ninguna métrica binaria se reporta sin declarar qué excluyó.")}
          <table><thead><tr><th>Métrica</th><th class="num">Valor</th>
            <th class="num">n</th><th class="num">Cobertura</th>
            <th>Motivo no calculable</th></tr></thead><tbody>${filas}</tbody></table>
          <h4>Diagrama de confiabilidad</h4>
          <table><thead><tr><th class="num">Bin</th><th class="num">n</th>
            <th class="num">p media</th><th class="num">Frec. observada</th>
            <th class="num">Diferencia</th></tr></thead><tbody>${conf}</tbody></table>
          <pre>${esc(JSON.stringify({ incertidumbre_auc: r.incertidumbre_auc,
            descomposicion_brier: r.descomposicion_brier,
            coherencia_brier: r.coherencia_brier,
            advertencias: r.advertencias }, null, 2))}</pre>
        </div>`;
    } catch (e) { await mostrarError("resultadoCorp", e); }
  }));

document.getElementById("btnComparar").addEventListener("click", ocupar(
  document.getElementById("btnComparar"), async () => {
    try {
      const r = await pedir("/api/estadistica/comparar-flujos", {
        method: "POST", body: JSON.stringify({
          experimento_id: document.getElementById("cfExperimento").value,
          flujo_a: document.getElementById("cfA").value.trim(),
          flujo_b: document.getElementById("cfB").value.trim(),
          n_replicas: 400 }) });
      document.getElementById("resultadoComparacion").innerHTML = `
        <div class="salida">
          ${r.comparable
            ? mensaje("ok", `Comparación pareada sobre ${r.n_comunes} unidades comunes.`)
            : mensaje("error", r.conclusion || "El diseño no permite comparar.")}
          <pre>${esc(JSON.stringify(r, null, 2))}</pre>
        </div>`;
    } catch (e) { await mostrarError("resultadoComparacion", e); }
  }));

document.getElementById("btnTesis").addEventListener("click", ocupar(
  document.getElementById("btnTesis"), async () => {
    try {
      const r = await pedir(
        `/api/tesis/${document.getElementById("teExperimento").value}/construir`,
        { method: "POST" });
      document.getElementById("resultadoTesis").innerHTML = `
        <div class="salida">
          ${mensaje("info", `Estado del título: ${r.estado_titulo}. El sistema no declara el título definitivo.`)}
          <h4>Afirmaciones sin soporte (${(r.afirmaciones_sin_soporte || []).length})</h4>
          <ul>${(r.afirmaciones_sin_soporte || []).map((a) => `<li>${esc(a)}</li>`).join("")}</ul>
          <h4>Vacíos de evidencia</h4>
          <ul>${(r.vacios_de_evidencia || []).map((v) => `<li>${esc(v)}</li>`).join("")}</ul>
          <h4>Documento generado (Markdown)</h4>
          <pre>${esc(r.markdown)}</pre>
        </div>`;
    } catch (e) { await mostrarError("resultadoTesis", e); }
  }));

/* ------------------------------------------------------------------ */

recargar().catch((e) => {
  document.getElementById("puntoEstado").className = "punto error";
  document.getElementById("textoEstado").textContent = "error de conexión";
  document.getElementById("panelResumen").innerHTML = mensaje("error", e.message);
});
