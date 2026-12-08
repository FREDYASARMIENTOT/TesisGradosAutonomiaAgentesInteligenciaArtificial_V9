/* Interfaz de consulta del experimento externo R03 2026-1E — Sprint 01.
 *
 * Módulo de sólo lectura. No hay botones decorativos: cada control ejecuta una consulta
 * real contra la API. La interfaz NO lee archivos del sistema de archivos: consume la
 * capa de API, para que no exponga rutas absolutas del equipo ni dependa de rutas locales
 * inaccesibles.
 *
 * Regla de presentación que gobierna todo el archivo: cuando un dato no existe, se rotula
 * con el rótulo único `NO_DISPONIBLE_EN_R03` y su motivo. Nunca se muestra un cero donde
 * no hay dato, porque un cero es una afirmación.
 */

/* ------------------------------------------------------------------ */
/* Utilidades propias del módulo                                       */
/* ------------------------------------------------------------------ */

const ROTULO_AUSENTE = "NO_DISPONIBLE_EN_R03";

/** Formatea un número con la resolución declarada, o devuelve el rótulo de ausente. */
function met(v, d = 4) {
  if (v === null || v === undefined) return `<span class="no-disponible">${ROTULO_AUSENTE}</span>`;
  if (typeof v === "number") return esc(Number.isInteger(v) ? String(v) : v.toFixed(d));
  return esc(v);
}

/** Rotula un valor ausente acompañado de su motivo. */
function metMotivo(motivo) {
  return `<div><span class="no-disponible motivo">${ROTULO_AUSENTE}</span>
    <span class="fuente">${esc(motivo || "")}</span></div>`;
}

/** Rótulo con el estado de verificación de un artefacto. */
function chipEstado(estado) {
  const clases = ["VERIFICADO", "ALTERADO", "NO_REPRODUCIBLE", "AUSENTE", "NO_DECLARADO"];
  const clase = clases.includes(estado) ? estado : "NO_DECLARADO";
  return `<span class="estado-artefacto ${clase}">${esc(estado)}</span>`;
}

/** Tarjeta de métrica con su fuente declarada. */
function tarjetaMetrica(etiqueta, valor, fuente) {
  return `<div class="metrica-tarjeta">
    <div class="etiqueta">${esc(etiqueta)}</div>
    <div class="valor">${valor}</div>
    ${fuente ? `<div class="fuente">${esc(fuente)}</div>` : ""}
  </div>`;
}

/* ------------------------------------------------------------------ */
/* Módulo 9 — Experimentos disponibles                                 */
/* ------------------------------------------------------------------ */

async function cargarExperimentos() {
  const cont = document.getElementById("resultadoExperimentos");
  const contCand = document.getElementById("resultadoCandidatos");
  const datos = await pedir("/api/experimentos/disponibles");

  if (!datos.experimentos.length) {
    cont.innerHTML = mensaje("error",
      "No hay experimentos disponibles. Ningún candidato confirmó su identidad con evidencia verificable.");
  } else {
    cont.innerHTML = datos.experimentos.map((e) => `
      <div class="tarjeta">
        <div class="encabezado-experimento">
          <h3 style="margin:0">${esc(e.nombre)}</h3>
          ${chipEstado(e.nivel_verificacion === "VERIFICADO" ? "VERIFICADO" : "NO_DECLARADO")}
        </div>
        <table>
          <tr><th>Identificador</th><td><code>${esc(e.experimento_id)}</code></td></tr>
          <tr><th>Periodo</th><td><strong>${esc(e.periodo)}</strong></td></tr>
          <tr><th>Origen</th><td>${esc(e.origen)}</td></tr>
          <tr><th>Estado declarado</th><td><code>${esc(e.estado)}</code></td></tr>
          <tr><th>Manifiesto de resultados</th><td class="ruta-artefacto">${esc(e.manifiesto)}</td></tr>
          <tr><th>Nivel de verificación</th><td>${esc(e.nivel_verificacion)}</td></tr>
          <tr><th>Modo de acceso</th><td>SÓLO LECTURA</td></tr>
          <tr><th>Ruta de origen</th><td class="ruta-artefacto">${esc(e.ruta_origen)}</td></tr>
        </table>
        ${e.motivo ? `<div class="nota">${esc(e.motivo)}</div>` : ""}
        <div class="fila-botones">
          <button class="accion" onclick="irAPanelR03()">Ver panel de R03 2026-1E</button>
        </div>
      </div>`).join("");
  }

  const cands = datos.candidatos_evaluados || [];
  const desc = datos.candidatos_descartados || [];
  contCand.innerHTML = `
    ${mensaje("info", `Candidatos evaluados: ${cands.length}. Descartados: ${desc.length}.`)}
    <div class="tabla-scroll"><table>
      <thead><tr><th>Nombre</th><th>Periodo aparente</th><th>¿Es R03 2026-1E?</th>
        <th>Condiciones incumplidas</th></tr></thead>
      <tbody>${cands.map((c) => `
        <tr>
          <td class="ruta-artefacto">${esc(c.nombre || c.ruta)}</td>
          <td>${c.periodo_aparente ? esc(c.periodo_aparente) : met(null)}</td>
          <td>${c.es_r03_2026_1e
            ? '<span class="chip ok">sí</span>'
            : '<span class="chip aviso">no</span>'}</td>
          <td>${(c.condiciones_incumplidas || []).map((x) => esc(x)).join(", ") || "—"}</td>
        </tr>`).join("")}</tbody>
    </table></div>`;
}

/** Cambia a la vista del panel de R03 y lo carga. Se usa desde la lista. */
function irAPanelR03() {
  const boton = document.querySelector('#menu button[data-vista="r03"]');
  if (boton) boton.click();
  cargarR03().catch((e) => mostrarError("resultadoIntegridad", e));
}

/* ------------------------------------------------------------------ */
/* Módulo 10 — Panel R03 2026-1E                                       */
/* ------------------------------------------------------------------ */

let datosPanel = null;
let datosCorp = null;

async function cargarR03() {
  const [panel, corp] = await Promise.all([
    pedir("/api/r03/panel"),
    pedir("/api/r03/corp"),
  ]);
  datosPanel = panel;
  datosCorp = corp;
  pintarResumen(panel);
  pintarParticiones(panel);
  pintarObjetivos(panel);
  pintarMetricas(panel);
  pintarIntervalos(panel);
  pintarControles(panel);
  pintarAusentes(panel);
  pintarCorp(corp);
  await cargarTrazabilidad();
}

function pintarResumen(p) {
  const r = p.resumen;
  // La fuente de «unidades evaluadas» se toma de la respuesta y no se escribe a mano: el
  // valor puede ser un dato publicado por el experimento o un derivado de la plataforma, y
  // atribuirlo siempre al manifiesto de predicciones era una procedencia falsa (defecto
  // REV-02 de la revisión independiente: ese manifiesto no publica el total).
  const fuenteUnidades = p.origen_unidades_evaluadas || "";
  const esDerivado = fuenteUnidades.startsWith("derivado_por_la_plataforma");
  document.getElementById("r03Resumen").innerHTML = [
    tarjetaMetrica("Experimento", esc(p.experimento_id), "manifiesto de integridad"),
    tarjetaMetrica("Periodo", esc(p.periodo), "ficha técnica y fuente estructural"),
    tarjetaMetrica(
      "Unidades evaluadas",
      met(p.unidades_evaluadas, 0),
      esDerivado ? `⚠ ${fuenteUnidades}` : fuenteUnidades),
    tarjetaMetrica("Estado final declarado", `<code>${esc(r.estado_final || "")}</code>`, "informe de resultados"),
    tarjetaMetrica("Entorno", esc(r.entorno || ""), "manifiesto de integridad"),
    tarjetaMetrica("Origen del escenario", esc(r.origen_escenario || ""), "manifiesto de integridad"),
    tarjetaMetrica("Fecha de la ronda", esc(r.fecha || ""), "manifiesto de integridad"),
    tarjetaMetrica("Versión del documento", esc(r.version_documento || ""), "manifiesto de integridad"),
    tarjetaMetrica("Modo de acceso", "SÓLO LECTURA", "adaptador de lectura"),
  ].join("");

  const te = p.tamano_efectivo;
  document.getElementById("r03Resumen").innerHTML += te
    ? tarjetaMetrica("Tamaño efectivo",
        te.publicado_por_el_experimento
          ? met(te.valor, 2)
          : `<span class="no-disponible">${ROTULO_AUSENTE}</span>`,
        "la ronda no publica un tamaño efectivo")
    : tarjetaMetrica("Tamaño efectivo", `<span class="no-disponible">${ROTULO_AUSENTE}</span>`, "");
}

function pintarParticiones(p) {
  document.getElementById("r03Particiones").innerHTML = `
    <table>
      <thead><tr><th>Partición</th><th class="num">n</th><th>Uso</th>
        <th>Relación</th></tr></thead>
      <tbody>${p.particiones.map((x) => `
        <tr>
          <td><code>${esc(x.nombre)}</code></td>
          <td class="num">${met(x.n, 0)}</td>
          <td>${esc(x.uso || "")}</td>
          <td>${x.subconjunto_de
            ? `<span class="chip aviso">subconjunto de ${esc(x.subconjunto_de)}</span>`
            : '<span class="chip">conjunto propio</span>'}</td>
        </tr>`).join("")}</tbody>
    </table>
    <div class="nota">Una partición declarada como subconjunto de otra NO se presenta como
      conjunto independiente ni como validación externa.</div>`;
}

function pintarObjetivos(p) {
  document.getElementById("r03Objetivos").innerHTML = `
    <table>
      <thead><tr><th>Objetivo</th><th>Umbral</th><th>Medido</th><th>Partición</th>
        <th>Estado</th></tr></thead>
      <tbody>${p.objetivos.map((o) => `
        <tr>
          <td><code>${esc(o.id)}</code></td>
          <td>${esc(o.umbral || "")}</td>
          <td class="num">${typeof o.valor_medido === "object" && o.valor_medido !== null
            ? `<code>${esc(JSON.stringify(o.valor_medido))}</code>`
            : met(o.valor_medido)}</td>
          <td>${esc(o.particion || "")}</td>
          <td>${o.alcanzado === true
            ? '<span class="chip ok">ALCANZADO</span>'
            : o.alcanzado === false
              ? '<span class="chip error">NO ALCANZADO</span>'
              : met(null)}</td>
        </tr>`).join("")}</tbody>
    </table>`;
}

function pintarMetricas(p) {
  const filas = p.metricas_por_particion;
  document.getElementById("r03Metricas").innerHTML = `
    <div class="tabla-scroll"><table>
      <thead><tr>
        <th>Partición</th><th class="num">n</th><th class="num">AUC</th>
        <th class="num">Sensibilidad</th><th class="num">Especificidad</th>
        <th class="num">Precisión</th><th class="num">Brier post</th>
        <th class="num">Brier pre</th><th class="num">ECE post</th>
        <th class="num">ECE pre</th><th class="num">LogLoss</th>
      </tr></thead>
      <tbody>${filas.map((m) => `
        <tr>
          <td><code>${esc(m.particion)}</code></td>
          <td class="num">${met(m.n, 0)}</td>
          <td class="num">${met(m.auc)}</td>
          <td class="num">${met(m.sensibilidad)}</td>
          <td class="num">${met(m.especificidad)}</td>
          <td class="num">${met(m.precision)}</td>
          <td class="num">${met(m.brier)}</td>
          <td class="num">${met(m.brier_antes)}</td>
          <td class="num">${met(m.ece)}</td>
          <td class="num">${met(m.ece_antes)}</td>
          <td class="num">${met(m.log_loss)}</td>
        </tr>`).join("")}</tbody>
    </table></div>
    <div class="nota">Fuente: <span class="ruta-artefacto">06_ESTADISTICA/RESULTADOS_CORP_R02.json</span>.
      Los valores se muestran tal como fueron publicados; la plataforma no los recalcula.</div>`;

  const conAdvertencia = filas.filter((m) => m.advertencia);
  if (conAdvertencia.length) {
    document.getElementById("r03Metricas").innerHTML += conAdvertencia.map((m) => `
      <div class="hallazgo medio">
        <div class="codigo">Descomposición de Murphy · partición ${esc(m.particion)}</div>
        <div>${esc(m.advertencia)}</div>
      </div>`).join("");
  }
}

function pintarIntervalos(p) {
  document.getElementById("r03Intervalos").innerHTML = p.intervalos.length
    ? `<table>
        <thead><tr><th>Métrica</th><th class="num">Valor</th><th>Particción</th>
          <th>IC Wilson</th><th>IC Clopper-Pearson</th><th>Método</th></tr></thead>
        <tbody>${p.intervalos.map((i) => `
          <tr>
            <td><code>${esc(i.nombre)}</code></td>
            <td class="num">${met(i.valor)}</td>
            <td><code>${esc(i.particion || "")}</code></td>
            <td>${i.ic_wilson ? `[${met(i.ic_wilson[0])}, ${met(i.ic_wilson[1])}]` : met(null)}</td>
            <td>${i.ic_clopper_pearson
              ? `[${met(i.ic_clopper_pearson[0])}, ${met(i.ic_clopper_pearson[1])}]` : met(null)}</td>
            <td>${esc(i.metodo || "")}${i.n_rep ? ` · ${i.n_rep} réplicas` : ""}${i.semilla ? ` · semilla ${i.semilla}` : ""}</td>
          </tr>`).join("")}</tbody>
      </table>`
    : mensaje("error", "El experimento no publica intervalos de confianza.");
}

function pintarControles(p) {
  const c = p.controles_negativos || {};
  const ac = c.acuerdo_evaluadores;
  let html = "";
  if (ac) {
    html += `<div class="rejilla-metricas">
      ${tarjetaMetrica("Acuerdo bruto A/B", met(ac.acuerdo_bruto), "artefacto de fiabilidad")}
      ${tarjetaMetrica("Discrepancias", met(ac.n_discrepancias, 0), "artefacto de fiabilidad")}
      ${tarjetaMetrica("% discrepancias", met(ac.porcentaje_discrepancias), "artefacto de fiabilidad")}
      ${tarjetaMetrica("Adjudicaciones", met(ac.adjudicaciones, 0), "artefacto de fiabilidad")}
    </div>`;
    if (ac.advertencia) {
      html += `<div class="hallazgo medio"><div class="codigo">Advertencia metodológica</div>
        <div>${esc(ac.advertencia)}</div></div>`;
    }
  } else {
    html += metMotivo("El experimento no publica el bloque de acuerdo entre evaluadores.");
  }

  const nd = c.no_degeneracion;
  if (nd) {
    html += `<h4>Verificación de no degeneración</h4>
      <pre>${esc(JSON.stringify(nd, null, 2))}</pre>`;
  }
  document.getElementById("r03Controles").innerHTML = html;
}

function pintarAusentes(p) {
  const a = p.metricas_ausentes || [];
  document.getElementById("r03Ausentes").innerHTML = a.length
    ? `<p class="nota">Las siguientes métricas no existen en los artefactos de la ronda.
        Se declaran explícitamente y no se completan con datos inferidos.</p>
       <table><thead><tr><th>Métrica</th><th>Estado</th><th>Motivo</th></tr></thead>
       <tbody>${a.map((x) => `
         <tr><td><code>${esc(x.nombre)}</code></td>
           <td><span class="no-disponible">${esc(x.estado)}</span></td>
           <td>${esc(x.motivo)}</td></tr>`).join("")}</tbody></table>`
    : mensaje("ok", "Todas las métricas esperadas están presentes en los artefactos.");
}

/* ------------------------------------------------------------------ */
/* Panel CORP                                                          */
/* ------------------------------------------------------------------ */

function pintarCorp(c) {
  document.getElementById("r03CorpMeta").innerHTML = `
    <table>
      <tr><th>Experimento</th><td><code>${esc(c.experimento)}</code></td></tr>
      <tr><th>Variable objetivo</th><td>${esc(c.variable_objetivo)}</td></tr>
      <tr><th>Partición de las claves planas</th><td><code>${esc(c.particion_de_las_claves_planas || "")}</code></td></tr>
      <tr><th>Particiones</th><td>${Object.entries(c.particiones || {})
        .map(([k, v]) => `<span class="chip">${esc(k)}: ${esc(v)}</span>`).join("")}</td></tr>
      <tr><th>Fuente</th><td class="ruta-artefacto">${esc(c.procedencia.artefacto)}</td></tr>
      <tr><th>Estado de validez del artefacto</th><td>${chipEstado(c.procedencia.estado_verificacion)}</td></tr>
      <tr><th>Estado de validez</th><td><code>${esc(c.estado_validez)}</code></td></tr>
      <tr><th>Versión</th><td>${esc(c.version || "")}</td></tr>
      <tr><th>Fecha</th><td>${esc(c.fecha || "")}</td></tr>
    </table>`;

  pintarComparacion(c);
  pintarDefinicion(c);
  document.getElementById("r03Advertencias").innerHTML =
    (c.advertencias || []).map((a) => `<div class="hallazgo medio"><div>${esc(a)}</div></div>`).join("");

  // Selector de partición para la curva: se dibuja una a la vez para que el eje sea
  // legible. Las particiones cuya curva el artefacto no publica de forma coherente se
  // muestran deshabilitadas: el artefacto CORP entrega para las tres particiones la misma
  // lista de bloques, que corresponde a `train`, de modo que publicar esa lista bajo la
  // etiqueta `test` sería mostrar la curva de una partición como si fuera la de otra.
  const sel = document.getElementById("r03CurvaSelector");
  sel.innerHTML = (c.curvas || []).map((cu, i) => cu.disponible
    ? `<button class="accion ${i === 0 ? "" : "secundaria"}" data-curva="${i}">
         ${esc(cu.particion)} (${cu.puntos.length} bloques)
       </button>`
    : `<button class="accion secundaria" disabled title="${esc(cu.motivo || "")}">
         ${esc(cu.particion)} — curva no publicada
       </button>`).join("");
  sel.querySelectorAll("button[data-curva]").forEach((b) => {
    b.addEventListener("click", () => {
      sel.querySelectorAll("button").forEach((x) => {
        if (x.dataset.curva !== undefined) x.className = "accion secundaria";
      });
      b.className = "accion";
      dibujarCurva(c.curvas[Number(b.dataset.curva)]);
    });
  });
  const primeraDisponible = (c.curvas || []).find((cu) => cu.disponible);
  if (primeraDisponible) dibujarCurva(primeraDisponible);
  else {
    document.getElementById("r03Curva").innerHTML = mensaje("error",
      "Ninguna partición publica una curva de confiabilidad coherente con sus propios "
      + "totales. No se dibuja ninguna curva en lugar de dibujar una que no corresponde.");
  }

  // Declaración explícita de las curvas descartadas, con su motivo y sus cifras.
  if ((c.curvas_descartadas || []).length) {
    document.getElementById("r03Curva").innerHTML += `
      <div class="hallazgo critico">
        <div class="codigo">Curvas no publicadas por incoherencia con su partición</div>
        <div>El artefacto CORP publica para estas particiones una lista de bloques que no
          cuadra con sus propios totales. Se declara en lugar de mostrarla.</div>
        <table>
          <thead><tr><th>Partición</th><th class="num">n de la partición</th>
            <th class="num">Suma de bloques</th><th class="num">Eventos declarados</th>
            <th class="num">Suma de eventos</th><th>Motivo</th></tr></thead>
          <tbody>${(c.curvas_descartadas || []).map((d) => `
            <tr>
              <td><code>${esc(d.particion)}</code></td>
              <td class="num">${met(
                (c.particiones || {})[d.particion], 0)}</td>
              <td class="num">${met(d.suma_unidades_de_los_bloques, 0)}</td>
              <td class="num">${met(d.n_eventos_declarados, 0)}</td>
              <td class="num">${met(d.suma_eventos_de_los_bloques, 0)}</td>
              <td>${esc(d.motivo)}</td>
            </tr>`).join("")}</tbody>
        </table>
      </div>`;
  }
}

/**
 * Dibuja la curva de confiabilidad con SVG generado en JavaScript.
 *
 * Sin bibliotecas externas y sin paso de compilación (decisión D-10). Se dibuja la
 * identidad (y = x) como referencia: un clasificador perfectamente calibrado cae sobre
 * esa diagonal, de modo que la distancia a ella es la lectura visual de la calibración.
 *
 * Se dibujan los intervalos exactos declarados por bloque. Cuando un bloque no los
 * declara, se dibuja el punto sin intervalo en lugar de inventar una incertidumbre.
 */
function dibujarCurva(cu) {
  const cont = document.getElementById("r03Curva");
  const W = 560, H = 420, M = { arriba: 24, derecha: 24, abajo: 52, izq: 66 };
  const ancho = W - M.izq - M.derecha;
  const alto = H - M.arriba - M.abajo;
  const X = (p) => M.izq + p * ancho;
  const Y = (f) => M.arriba + (1 - f) * alto;

  const puntos = cu.puntos.filter((p) => p.frecuencia_observada !== null
    && p.frecuencia_observada !== undefined);

  let svg = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img"
      aria-label="Curva de confiabilidad de la partición ${esc(cu.particion)}">`;

  // Rejilla y ejes
  for (let i = 0; i <= 10; i++) {
    const v = i / 10;
    svg += `<line x1="${X(v)}" y1="${Y(0)}" x2="${X(v)}" y2="${Y(1)}"
      stroke="#2c3742" stroke-width="1"/>`;
    svg += `<line x1="${X(0)}" y1="${Y(v)}" x2="${X(1)}" y2="${Y(v)}"
      stroke="#2c3742" stroke-width="1"/>`;
    svg += `<text x="${X(v)}" y="${Y(0) + 18}" fill="#9aa7b4" font-size="10"
      text-anchor="middle">${v.toFixed(1)}</text>`;
    svg += `<text x="${X(0) - 8}" y="${Y(v) + 3}" fill="#9aa7b4" font-size="10"
      text-anchor="end">${v.toFixed(1)}</text>`;
  }
  svg += `<text x="${M.izq + ancho / 2}" y="${H - 12}" fill="#9aa7b4" font-size="11"
    text-anchor="middle">Probabilidad pronosticada</text>`;
  svg += `<text x="16" y="${M.arriba + alto / 2}" fill="#9aa7b4" font-size="11"
    text-anchor="middle" transform="rotate(-90 16 ${M.arriba + alto / 2})">Frecuencia observada</text>`;
  svg += `<rect x="${M.izq}" y="${M.arriba}" width="${ancho}" height="${alto}"
    fill="none" stroke="#2c3742"/>`;

  // Diagonal de calibración perfecta
  svg += `<line x1="${X(0)}" y1="${Y(0)}" x2="${X(1)}" y2="${Y(1)}"
    stroke="#3fb950" stroke-width="1.5" stroke-dasharray="6 4" opacity="0.7"/>`;

  // Intervalos por bloque
  puntos.forEach((p) => {
    const centro = (p.p_min + p.p_max) / 2;
    const ic = p.ic_clopper_pearson;
    if (ic) {
      svg += `<line x1="${X(centro)}" y1="${Y(ic[0])}" x2="${X(centro)}" y2="${Y(ic[1])}"
        stroke="#4a9eff" stroke-width="1" opacity="0.45"/>`;
      svg += `<line x1="${X(centro) - 3}" y1="${Y(ic[0])}" x2="${X(centro) + 3}" y2="${Y(ic[0])}"
        stroke="#4a9eff" stroke-width="1" opacity="0.6"/>`;
      svg += `<line x1="${X(centro) - 3}" y1="${Y(ic[1])}" x2="${X(centro) + 3}" y2="${Y(ic[1])}"
        stroke="#4a9eff" stroke-width="1" opacity="0.6"/>`;
    }
  });

  // Puntos: el radio refleja el tamaño del bloque, para que un bloque de 1 unidad no
  // parezca tan informativo como uno de 237.
  const maxN = Math.max(...puntos.map((p) => p.n_bloque || 1), 1);
  puntos.forEach((p) => {
    const centro = (p.p_min + p.p_max) / 2;
    const r = 3 + 5 * Math.sqrt((p.n_bloque || 1) / maxN);
    svg += `<circle cx="${X(centro)}" cy="${Y(p.frecuencia_observada)}" r="${r.toFixed(1)}"
      fill="#4a9eff" fill-opacity="0.75" stroke="#0b0f13" stroke-width="1">
      <title>p=${centro.toFixed(4)} · observado=${p.frecuencia_observada.toFixed(4)} · n=${p.n_bloque}</title>
    </circle>`;
  });
  svg += `</svg>`;

  cont.innerHTML = `<div class="curva-caja">${svg}
    <div class="curva-leyenda">
      <span><span class="muestra" style="background:#3fb950"></span>Calibración perfecta (y = x)</span>
      <span><span class="muestra" style="background:#4a9eff"></span>Frecuencia observada por bloque</span>
      <span><span class="muestra" style="background:#4a9eff;opacity:.45"></span>IC exacto Clopper-Pearson</span>
      <span>El radio del punto es proporcional al tamaño del bloque.</span>
    </div>
    </div>
    <table>
      <tr><th>Partición</th><td><code>${esc(cu.particion)}</code></td></tr>
      <tr><th>Método del intervalo</th><td>${esc(cu.metodo || "")}</td></tr>
      <tr><th>Bloques</th><td>${met(cu.n_bloques, 0)}</td></tr>
      <tr><th>Eventos</th><td>${met(cu.n_eventos, 0)}</td></tr>
      <tr><th>Puntos dibujados</th><td>${puntos.length} de ${cu.puntos.length}</td></tr>
    </table>`;
}

function pintarComparacion(c) {
  const filas = c.comparacion_antes_despues || [];
  document.getElementById("r03Comparacion").innerHTML = filas.length
    ? `<div class="tabla-scroll"><table>
        <thead><tr><th>Partición</th><th class="num">n</th><th class="num">ECE antes</th>
          <th class="num">ECE después</th><th class="num">Brier antes</th>
          <th class="num">Brier después</th><th class="num">AUC</th>
          <th class="num">LogLoss</th></tr></thead>
        <tbody>${filas.map((f) => {
          const mejoraEce = (f.ece_antes !== null && f.ece_despues !== null)
            ? f.ece_antes - f.ece_despues : null;
          return `<tr>
            <td><code>${esc(f.particion)}</code></td>
            <td class="num">${met(f.n, 0)}</td>
            <td class="num">${met(f.ece_antes)}</td>
            <td class="num">${met(f.ece_despues)}
              ${mejoraEce !== null ? `<span class="chip ${mejoraEce > 0 ? "ok" : "aviso"}">
                ${mejoraEce > 0 ? "−" : "+"}${Math.abs(mejoraEce).toFixed(4)}</span>` : ""}</td>
            <td class="num">${met(f.brier_antes)}</td>
            <td class="num">${met(f.brier_despues)}</td>
            <td class="num">${met(f.auc)}</td>
            <td class="num">${met(f.log_loss)}</td>
          </tr>`; }).join("")}</tbody>
      </table></div>
      <div class="nota">El ajuste del calibrador se realizó <strong>únicamente</strong> con
        la partición <code>train</code>. Las cifras de <code>test</code> corresponden a
        casos nuevos y son las que sostienen la afirmación.</div>`
    : metMotivo("El experimento no publica la comparación antes y después de calibrar.");
}

function pintarDefinicion(c) {
  const d = c.definicion_binaria;
  document.getElementById("r03Definicion").innerHTML = d
    ? `<table>
        <tr><th>Categorías positivas</th><td>${d.positivo.map((x) => `<span class="chip">${esc(x)}</span>`).join("")}</td></tr>
        <tr><th>Categorías negativas</th><td>${d.negativo.map((x) => `<span class="chip">${esc(x)}</span>`).join("")}</td></tr>
        <tr><th>No clasificables (excluidas del binario)</th><td>${d.no_clasificables.map((x) => `<span class="chip aviso">${esc(x)}</span>`).join("")}</td></tr>
        <tr><th>Cobertura de los no clasificables</th>
          <td>${c.cobertura_no_clasificables === null
              || c.cobertura_no_clasificables === undefined
            ? met(null)
            : `<strong>${esc(c.cobertura_no_clasificables)}</strong> unidades quedaron
               fuera del binario`}</td></tr>
        <tr><th>Nota</th><td>${esc(d.nota || "")}</td></tr>
      </table>
      <div class="nota">Ninguna métrica binaria se lee sin su cobertura: las categorías no
        clasificables se excluyen del binario y se reportan por separado. La cobertura se
        toma de <span class="ruta-artefacto">06_ESTADISTICA/RESULTADOS_FIABILIDAD_R02.json</span>
        (<code>tabla_binaria_AB.no_clasificables_excluidos</code>), porque el artefacto CORP
        promete reportarla pero no la publica.</div>`
    : metMotivo("El experimento no publica la definición binaria empleada por el CORP.");
}

/* ------------------------------------------------------------------ */
/* Trazabilidad                                                        */
/* ------------------------------------------------------------------ */

async function cargarTrazabilidad() {
  const t = await pedir("/api/r03/trazabilidad");
  const v = t.verificacion || {};
  const ri = t.resumen_inventario || {};

  document.getElementById("r03Verificacion").innerHTML = `
    <div class="rejilla-metricas">
      ${tarjetaMetrica("Artefactos declarados", met(v.total_declarados, 0), "manifiesto")}
      ${tarjetaMetrica("Verificados", met(v.verificados, 0), "hash recalculado")}
      ${tarjetaMetrica("Alterados", met((v.alterados || []).length, 0), "hash no coincide")}
      ${tarjetaMetrica("No reproducibles", met((v.no_reproducibles || []).length, 0), "por construcción")}
      ${tarjetaMetrica("Ausentes", met((v.ausentes || []).length, 0), "no están en disco")}
      ${tarjetaMetrica("No declarados", met((v.no_declarados || []).length, 0), "presentes sin sello")}
      ${tarjetaMetrica("Esenciales presentes",
        `${met(ri.esenciales_presentes, 0)} de ${met(ri.esenciales_requeridos, 0)}`,
        "verificados + no reproducibles por construcción")}
      ${tarjetaMetrica("Alcance de la verificación",
        v.es_completa
          ? '<span class="chip ok">COMPLETA</span>'
          : `<span class="chip aviso">PARCIAL · ${(v.no_verificados || []).length} sin verificar</span>`,
        "una verificación parcial no afirma integridad global")}
      ${tarjetaMetrica("Integridad dentro del alcance", v.integro
        ? '<span class="chip ok">ÍNTEGRO</span>'
        : '<span class="chip error">CON DISCREPANCIAS</span>', "sólo lo que se verificó")}
      ${tarjetaMetrica("Integridad global", v.integro_global === null
        ? `<span class="no-disponible">${ROTULO_AUSENTE}</span>`
        : v.integro_global
          ? '<span class="chip ok">ÍNTEGRO</span>'
          : '<span class="chip error">CON DISCREPANCIAS</span>',
        "no se sabe si la verificación fue parcial")}
    </div>
    ${(v.alterados || []).length ? `
      <div class="hallazgo critico">
        <div class="codigo">Artefactos cuyo hash no coincide con el manifiesto</div>
        <div>Se escribieron después de que el manifiesto los sellara. La plataforma no los
          corrige —eso exigiría escribir en el origen, que está prohibido— y sus cifras no
          se presentan como verificadas.</div>
        <ul>${v.alterados.map((x) => `<li class="ruta-artefacto">${esc(x)}</li>`).join("")}</ul>
      </div>` : ""}
    ${(v.no_declarados || []).length ? `
      <div class="hallazgo medio">
        <div class="codigo">Archivos presentes que el manifiesto no declara</div>
        <ul>${v.no_declarados.map((x) => `<li class="ruta-artefacto">${esc(x)}</li>`).join("")}</ul>
      </div>` : ""}`;

  document.getElementById("r03Inventario").innerHTML = `
    <div class="tabla-scroll"><table>
      <thead><tr><th>Ruta</th><th>Tipo</th><th class="num">Bytes</th><th>Estado</th>
        <th>Esencial</th><th>Uso en la interfaz</th><th>Limitaciones</th></tr></thead>
      <tbody>${t.inventario.map((f) => `
        <tr>
          <td class="ruta-artefacto">${esc(f.ruta)}</td>
          <td>${esc(f.tipo)}</td>
          <td class="num">${met(f.bytes, 0)}</td>
          <td>${chipEstado(f.estado)}</td>
          <td>${f.esencial ? '<span class="chip aviso">sí</span>' : "no"}</td>
          <td>${esc(f.uso)}</td>
          <td>${esc(f.limitaciones)}</td>
        </tr>`).join("")}</tbody>
    </table></div>`;

  const p = t.pruebas, a = t.auditoria;
  document.getElementById("r03Auditoria").innerHTML = `
    <table>
      <tr><th>Auditoría adversarial disponible</th>
        <td>${a ? '<span class="chip ok">sí</span>' : met(null)}</td></tr>
      <tr><th>Resultados de pruebas disponibles</th>
        <td>${p ? '<span class="chip ok">sí</span>' : met(null)}</td></tr>
      <tr><th>Modo del panel</th>
        <td>${t.solo_lectura ? '<span class="chip ok">SÓLO LECTURA</span>' : met(null)}</td></tr>
    </table>
    ${p ? `<h4>Suites declaradas por la ronda</h4>
      <table><thead><tr><th>Suite</th><th>Existe</th><th>OK</th><th>Código salida</th></tr></thead>
      <tbody>${(p.suites || []).map((s) => `
        <tr><td class="ruta-artefacto">${esc(s.suite)}</td>
          <td>${s.existe ? "sí" : "no"}</td>
          <td>${s.ok ? '<span class="chip ok">sí</span>' : '<span class="chip error">no</span>'}</td>
          <td class="num">${met(s.codigo_salida, 0)}</td></tr>`).join("")}
      </tbody></table>
      <div class="nota">Resultado declarado por la propia ronda. La plataforma no reejecuta
        estas suites: registra lo que el experimento publicó.</div>` : ""}`;

  document.getElementById("r03Limitaciones").innerHTML =
    `<ul>${(t.limitaciones || []).map((l) => `<li>${esc(l)}</li>`).join("")}</ul>
     <h4>Informes del experimento</h4>
     <ul>${(t.enlaces_informes || []).map((e) =>
       `<li>${esc(e.titulo)} — <span class="ruta-artefacto">${esc(e.archivo)}</span></li>`).join("")}</ul>`;
}

/** Verificación profunda: recalcula los 77 hashes y prueba que el origen no cambió. */
async function verificarIntegridadProfunda() {
  const r = await pedir("/api/r03/integridad?profundo=true");
  const v = r.integridad || {};
  const ok = v.integro && !(v.alterados || []).length;
  document.getElementById("resultadoIntegridad").innerHTML = `
    ${mensaje(ok ? "ok" : "info",
      `Verificación profunda sobre ${v.total_declarados} artefactos. `
      + `Verificados: ${v.verificados}. Alterados: ${(v.alterados || []).length}. `
      + `No reproducibles: ${(v.no_reproducibles || []).length}. `
      + `Ausentes: ${(v.ausentes || []).length}.`)}
    ${(v.alterados || []).length ? `
      <div class="hallazgo critico">
        <div class="codigo">Artefactos alterados respecto al manifiesto</div>
        <div>Estos artefactos cambiaron después de que el manifiesto los sellara.
          Sus cifras no se presentan como verificadas.</div>
        <ul>${v.alterados.map((x) => `<li class="ruta-artefacto">${esc(x)}</li>`).join("")}</ul>
      </div>` : ""}
    ${(v.no_reproducibles || []).length ? `
      <div class="hallazgo medio">
        <div class="codigo">Artefactos no reproducibles por construcción</div>
        <div>El manifiesto declara su propio hash, de modo que no puede coincidir consigo
          mismo. Es un defecto de diseño del sellado, no una alteración.</div>
        <ul>${v.no_reproducibles.map((x) => `<li class="ruta-artefacto">${esc(x)}</li>`).join("")}</ul>
      </div>` : ""}
    <details><summary>Detalle JSON</summary><pre>${esc(JSON.stringify(v, null, 2))}</pre></details>`;
}

/* ------------------------------------------------------------------ */
/* Activación                                                          */
/* ------------------------------------------------------------------ */

document.getElementById("btnCargarExperimentos").addEventListener("click", ocupar(
  document.getElementById("btnCargarExperimentos"),
  async () => cargarExperimentos().catch(
    (e) => mostrarError("resultadoExperimentos", e))));

document.getElementById("btnCargarR03").addEventListener("click", ocupar(
  document.getElementById("btnCargarR03"),
  async () => cargarR03().catch((e) => mostrarError("resultadoIntegridad", e))));

document.getElementById("btnVerificarIntegridad").addEventListener("click", ocupar(
  document.getElementById("btnVerificarIntegridad"),
  async () => verificarIntegridadProfunda().catch(
    (e) => mostrarError("resultadoIntegridad", e))));

// Pestañas internas del panel de R03.
document.querySelectorAll("#r03Pestanas button").forEach((b) => {
  b.addEventListener("click", () => {
    document.querySelectorAll("#r03Pestanas button").forEach(
      (x) => x.classList.remove("activo"));
    document.querySelectorAll(".panel-interno").forEach(
      (x) => x.classList.remove("activo"));
    b.classList.add("activo");
    const panel = document.getElementById(`panel-${b.dataset.panel}`);
    if (panel) panel.classList.add("activo");
    // La curva sólo puede dibujarse cuando su contenedor es visible: si la pestaña CORP
    // se activa después de cargar, se redibuja para que el SVG tenga dimensiones reales.
    if (b.dataset.panel === "corp" && datosCorp && datosCorp.curvas.length) {
      dibujarCurva(datosCorp.curvas[0]);
      document.querySelectorAll("#r03CurvaSelector button").forEach(
        (x, i) => x.className = i === 0 ? "accion" : "accion secundaria");
    }
  });
});
