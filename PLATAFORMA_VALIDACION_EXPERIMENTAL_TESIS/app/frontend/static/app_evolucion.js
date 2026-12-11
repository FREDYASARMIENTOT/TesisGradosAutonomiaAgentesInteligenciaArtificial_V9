/* =====================================================================
 * app_evolucion.js — Vista 13: evolución metodológica y aprendizaje de agentes
 *
 * Consume exclusivamente las utilidades ya definidas en app.js (`pedir`,
 * `esc`, `mensaje`, `ocupar`, `mostrarError`) y las rutas de la API
 * `/api/evolucion/*`. NO redefine ninguna utilidad: existe una sola
 * implementación de cada una.
 *
 * Regla de la vista: la información proviene de artefactos reales. Un dato
 * ausente se muestra como «no disponible», nunca como cero ni como valor de
 * demostración.
 * ===================================================================== */

(function () {
  "use strict";

  var cache = null;

  // -------------------------------------------------------------------
  // Utilidades locales
  // -------------------------------------------------------------------

  function noDisponible(valor) {
    if (valor === null || valor === undefined || valor === "") {
      return '<span class="nd">no disponible</span>';
    }
    return esc(String(valor));
  }

  function num(valor) {
    return valor === null || valor === undefined ? "—" : esc(String(valor));
  }

  function etiquetaEstado(estado) {
    var clase = "etiqueta";
    if (estado === "APROBADA") clase += " ok";
    else if (estado === "RECHAZADA") clase += " mal";
    else if (estado === "EN_PRUEBAS") clase += " aviso";
    else if (estado === "NO_CONCLUYENTE") clase += " aviso";
    else if (estado === "DEPRECADA") clase += " gris";
    return '<span class="' + clase + '">' + esc(estado) + "</span>";
  }

  function etiquetaClasificacion(c) {
    var clase = "etiqueta";
    if (c === "REGLA_GENERALIZABLE") clase += " ok";
    else if (c === "ERROR_DE_IMPLEMENTACION") clase += " mal";
    else if (c === "LIMITACION_METODOLOGICA") clase += " aviso";
    else if (c === "LECCION_PROVISIONAL") clase += " gris";
    return '<span class="' + clase + '">' + esc(c) + "</span>";
  }

  function tabla(cabeceras, filas) {
    if (!filas || !filas.length) {
      return '<p class="nota">Sin registros.</p>';
    }
    var h = "<table class=\"tabla\"><thead><tr>";
    cabeceras.forEach(function (c) {
      h += "<th>" + esc(c) + "</th>";
    });
    h += "</tr></thead><tbody>";
    filas.forEach(function (f) {
      h += "<tr>";
      f.forEach(function (celda) {
        h += "<td>" + celda + "</td>";
      });
      h += "</tr>";
    });
    h += "</tbody></table>";
    return h;
  }

  // -------------------------------------------------------------------
  // Carga de datos
  // -------------------------------------------------------------------

  function cargar(forzar) {
    if (cache && !forzar) return Promise.resolve(cache);
    return pedir("/api/evolucion/panel").then(function (d) {
      cache = d;
      return d;
    });
  }

  // -------------------------------------------------------------------
  // Resumen
  // -------------------------------------------------------------------

  function pintarResumen(d) {
    var cont = document.getElementById("evResumen");
    if (!cont) return;
    var inf = d.informe || {};
    var sk = d.skills || {};
    var le = d.lecciones || {};
    var ro = d.rondas || {};
    var pr = d.propuestas || {};

    var tarjetas = [
      ["Skills inventariadas", num(sk.n_skills),
       "Recorrido real de .agents/skills"],
      ["Lecciones acumuladas", num(le.n_lecciones),
       "Cada una con evidencia declarada"],
      ["Rondas documentadas", num(ro.n_rondas),
       "R01 a Rn, con ficha propia"],
      ["Propuestas de mejora", num(pr.n_propuestas),
       "Estado y trazabilidad por propuesta"],
      ["Verificación del catálogo",
       (le.verificacion_catalogo || {}).veredicto || "—",
       "Familias cubiertas y lecciones válidas"],
      ["Ciclos del motor", num((inf.ciclos_ejecutados || []).length),
       inf.motor || "—"],
    ];

    cont.innerHTML = tarjetas
      .map(function (t) {
        return (
          '<div class="tarjeta"><div class="tarjeta-titulo">' + esc(t[0]) +
          '</div><div class="tarjeta-valor">' + t[1] +
          '</div><div class="tarjeta-pie">' + esc(t[2]) + "</div></div>"
        );
      })
      .join("");
  }

  // -------------------------------------------------------------------
  // Panel 1: skills
  // -------------------------------------------------------------------

  function pintarSkills(d) {
    var cont = document.getElementById("evSkills");
    if (!cont) return;
    var sk = d.skills || {};
    var niveles = {
      A: "Nivel A — rectora de investigación",
      B: "Nivel B — metodológica especializada",
      C: "Nivel C — dominio y ronda",
      D: "Nivel D — aprendizaje y mantenimiento",
    };
    var filas = (sk.skills || []).map(function (s) {
      var lecciones = (s.lecciones_incorporadas || []).length;
      return [
        "<code>" + esc(s.skill) + "</code>",
        esc(niveles[s.nivel] || s.nivel),
        "<strong>" + noDisponible(s.version) + "</strong>",
        esc(s.responsabilidad || "—"),
        lecciones ? String(lecciones) : "—",
        (s.dependencias || []).length
          ? esc((s.dependencias || []).join(", "))
          : '<span class="nd">ninguna declarada</span>',
        '<span class="etiqueta">' + esc(s.estado) + "</span>",
        "<code class=\"ruta\">" + esc(s.ubicacion) + "</code>",
      ];
    });
    cont.innerHTML =
      tabla(
        ["Skill", "Nivel", "Versión", "Responsabilidad", "Lecciones",
         "Dependencias", "Estado", "Ruta"],
        filas
      ) +
      '<p class="nota">' +
      esc(sk.fuente || "") +
      " Total: " + num(sk.n_skills) + " skills.</p>";
  }

  // -------------------------------------------------------------------
  // Panel 2: rondas
  // -------------------------------------------------------------------

  function pintarRondas(d) {
    var cont = document.getElementById("evRondas");
    if (!cont) return;
    var ro = d.rondas || {};
    var rondas = ro.rondas || [];
    if (!rondas.length) {
      cont.innerHTML = '<p class="nota">Sin rondas documentadas.</p>';
      return;
    }
    var h = '<div class="linea-tiempo">';
    rondas.forEach(function (r) {
      var periodos = r.periodo || "—";
      var unidades = "";
      if (r.unidades) {
        unidades = Object.keys(r.unidades)
          .map(function (k) { return k + ": " + r.unidades[k]; })
          .join(" · ");
      }
      h +=
        '<div class="hito">' +
        '<div class="hito-marca">' + esc(r.identificador) + "</div>" +
        '<div class="hito-cuerpo">' +
        "<h4>" + esc(r.titulo) + "</h4>" +
        "<p><strong>Periodo:</strong> " + esc(String(periodos)) + "</p>" +
        (unidades ? "<p><strong>Unidades:</strong> " + esc(unidades) + "</p>" : "") +
        "<p><strong>Hipótesis:</strong> " +
        (r.hipotesis === "NO_DISPONIBLE"
          ? '<span class="nd">no disponible en los artefactos de V9</span>'
          : esc(r.hipotesis)) +
        "</p>" +
        (r.referencia
          ? "<p><strong>Referencia:</strong> <code>" + esc(r.referencia) +
            "</code></p>"
          : "") +
        (r.limitacion_principal
          ? '<p><strong>Limitación principal:</strong> <code>' +
            esc(r.limitacion_principal) + "</code></p>"
          : "") +
        '<p><strong>Lecciones aportadas:</strong> ' +
        ((r.lecciones || []).length
          ? esc((r.lecciones || []).join(", "))
          : '<span class="nd">ninguna registrada</span>') +
        "</p>" +
        (r.nota ? '<p class="nota">' + esc(r.nota) + "</p>" : "") +
        '<p><span class="etiqueta">' + esc(r.estado) + "</span></p>" +
        "</div></div>";
    });
    h += "</div>";
    h += '<p class="nota">' + esc(ro.advertencia || "") + "</p>";
    cont.innerHTML = h;
  }

  // -------------------------------------------------------------------
  // Panel 3: lecciones
  // -------------------------------------------------------------------

  var filtroActual = "TODAS";

  function pintarFiltros(d) {
    var cont = document.getElementById("evFiltrosLecciones");
    if (!cont) return;
    var le = d.lecciones || {};
    var conteo = le.por_clasificacion || {};
    var opciones = ["TODAS"].concat(Object.keys(conteo).sort());
    cont.innerHTML = opciones
      .map(function (o) {
        var n = o === "TODAS" ? le.n_lecciones : conteo[o];
        var activo = o === filtroActual ? " activo" : "";
        return (
          '<button class="filtro' + activo + '" data-filtro="' + esc(o) + '">' +
          esc(o) + " (" + num(n) + ")</button>"
        );
      })
      .join("");
    Array.prototype.forEach.call(
      cont.querySelectorAll(".filtro"),
      function (b) {
        b.addEventListener("click", function () {
          filtroActual = b.getAttribute("data-filtro");
          pintarFiltros(cache);
          pintarLecciones(cache);
        });
      }
    );
  }

  function pintarLecciones(d) {
    var cont = document.getElementById("evLecciones");
    if (!cont) return;
    var le = d.lecciones || {};
    var todas = le.lecciones || [];
    var filtradas =
      filtroActual === "TODAS"
        ? todas
        : todas.filter(function (x) { return x.clasificacion === filtroActual; });

    var filas = filtradas.map(function (x) {
      var skills = (x.skills_afectadas || [])
        .map(function (s) { return "<code>" + esc(s) + "</code>"; })
        .join(" ");
      return [
        "<code>" + esc(x.leccion_id) + "</code>",
        esc(x.ronda),
        "<strong>" + esc(x.titulo) + "</strong><br><span class=\"nota\">" +
          esc(x.descripcion) + "</span>",
        etiquetaClasificacion(x.clasificacion),
        "<span class=\"evidencia\">" + esc(x.evidencia) + "</span>",
        skills || '<span class="nd">ninguna</span>',
        x.generalizable
          ? '<span class="etiqueta ok">generalizable (' +
            num(x.observaciones) + " obs.)</span>"
          : '<span class="etiqueta gris">no generalizable (' +
            num(x.observaciones) + " obs.)</span>",
      ];
    });

    cont.innerHTML =
      tabla(
        ["Id", "Ronda", "Lección", "Clasificación", "Evidencia",
         "Skills afectadas", "Alcance"],
        filas
      ) +
      '<p class="nota">Mostrando ' + num(filtradas.length) + " de " +
      num(todas.length) + " lecciones. Origen: " + esc(le.origen || "—") +
      ". Verificación del catálogo: " +
      esc((le.verificacion_catalogo || {}).veredicto || "—") + ".</p>";
  }

  // -------------------------------------------------------------------
  // Panel 4: comparador de versiones
  // -------------------------------------------------------------------

  function pintarComparador(d) {
    var cont = document.getElementById("evComparador");
    if (!cont) return;
    var pr = d.propuestas || {};
    var props = pr.propuestas || [];
    if (!props.length) {
      cont.innerHTML =
        '<p class="nota">No hay propuestas de cambio registradas todavía. ' +
        "El comparador mostrará, por cada propuesta, la versión anterior y la " +
        "propuesta, con el resultado de sus pruebas y su auditoría.</p>";
      return;
    }
    var filas = props.map(function (p) {
      var pruebas = (p.resultado_pruebas || {}).veredicto || "sin ejecutar";
      var audit = (p.resultado_auditoria || {}).veredicto || "sin ejecutar";
      return [
        "<code>" + esc(p.propuesta_id) + "</code>",
        "<code>" + esc(p.skill_afectada) + "</code>",
        esc(p.version_actual) + " <strong>&rarr;</strong> " +
          esc(p.version_propuesta),
        esc(p.problema),
        esc(p.cambio_propuesto),
        pruebas === "PASA"
          ? '<span class="etiqueta ok">' + esc(pruebas) + "</span>"
          : '<span class="etiqueta aviso">' + esc(pruebas) + "</span>",
        audit === "NO_REFUTADA"
          ? '<span class="etiqueta ok">' + esc(audit) + "</span>"
          : '<span class="etiqueta mal">' + esc(audit) + "</span>",
        etiquetaEstado(p.estado),
        p.requiere_hitl
          ? '<span class="etiqueta aviso">requiere aprobación humana</span>'
          : '<span class="etiqueta gris">no crítica</span>',
      ];
    });
    cont.innerHTML =
      tabla(
        ["Id", "Skill", "Versión", "Problema", "Cambio propuesto", "Pruebas",
         "Auditoría", "Estado", "Control"],
        filas
      ) +
      '<p class="nota">Un cambio no es una mejora por estar implementado: ' +
      "debe superar pruebas de regresión y auditoría adversarial, y las " +
      "instrucciones críticas exigen aprobación del investigador.</p>";
  }

  // -------------------------------------------------------------------
  // Panel 5: ciclo de mejora
  // -------------------------------------------------------------------

  function pintarCiclo(d) {
    var cont = document.getElementById("evCiclo");
    if (!cont) return;
    var inf = d.informe || {};
    var ciclos = inf.ciclos_ejecutados || [];
    if (!ciclos.length) {
      cont.innerHTML = '<p class="nota">El motor no ha ejecutado ciclos.</p>';
      return;
    }
    var descripcion = {
      CAPTURAR: "Recolectar los artefactos de la ronda cerrada",
      INTERPRETAR: "Identificar qué funcionó, qué falló y qué se repite",
      CLASIFICAR: "Etiquetar cada lección por su alcance",
      PROPONER: "Generar el cambio con evidencia y criterio de aceptación",
      PROBAR: "Ejecutar las pruebas de regresión de la skill",
      AUDITAR: "Refutación adversarial por un agente distinto",
      PROMOVER: "Aprobar, rechazar o dejar no concluyente",
      PUBLICAR: "Versionar, registrar el changelog y preparar publicación",
    };
    var h = '<div class="ciclo">';
    ciclos.forEach(function (c, i) {
      h +=
        '<div class="ciclo-paso">' +
        '<div class="ciclo-num">' + (i + 1) + "</div>" +
        "<div class=\"ciclo-nombre\">" + esc(c) + "</div>" +
        '<div class="ciclo-desc">' + esc(descripcion[c] || "") + "</div>" +
        "</div>";
    });
    h += "</div>";
    h += '<p class="nota">' + esc(inf.advertencia || "") + "</p>";
    cont.innerHTML = h;
  }

  function pintarPropuestas(d) {
    var cont = document.getElementById("evPropuestas");
    if (!cont) return;
    var pr = d.propuestas || {};
    var props = pr.propuestas || [];
    if (!props.length) {
      cont.innerHTML =
        '<p class="nota">Sin propuestas persistidas. Las propuestas se generan ' +
        "a partir de las lecciones y se prueban antes de proponerse.</p>";
      return;
    }
    var filas = props.map(function (p) {
      return [
        "<code>" + esc(p.propuesta_id) + "</code>",
        "<code>" + esc(p.skill_afectada) + "</code>",
        esc(p.leccion_origen),
        esc(p.efecto_esperado),
        esc(p.riesgo_regresion),
        (p.casos_prueba || []).length
          ? esc((p.casos_prueba || []).join("; "))
          : '<span class="nd">sin casos declarados</span>',
        etiquetaEstado(p.estado),
      ];
    });
    cont.innerHTML = tabla(
      ["Id", "Skill", "Lección origen", "Efecto esperado",
       "Riesgo de regresión", "Casos de prueba", "Estado"],
      filas
    );
  }

  // -------------------------------------------------------------------
  // Orquestación
  // -------------------------------------------------------------------

  function pintarTodo(d) {
    pintarResumen(d);
    pintarSkills(d);
    pintarRondas(d);
    pintarFiltros(d);
    pintarLecciones(d);
    pintarComparador(d);
    pintarCiclo(d);
    pintarPropuestas(d);
  }

  function cargarVista(forzar) {
    var aviso = document.getElementById("evAviso");
    if (aviso) aviso.textContent = "cargando…";
    cargar(forzar)
      .then(function (d) {
        pintarTodo(d);
        if (aviso) {
          aviso.textContent =
            "Datos de artefactos reales · " +
            new Date().toLocaleString("es-CO");
        }
      })
      .catch(function (e) {
        if (aviso) aviso.textContent = "";
        mostrarError("evResumen", e);
      });
  }

  // -------------------------------------------------------------------
  // Activación e integración con el menú
  // -------------------------------------------------------------------

  function activar() {
    var btn = document.getElementById("btnEvRecargar");
    if (btn) {
      btn.addEventListener("click", function () { cargarVista(true); });
    }
    var btnS = document.getElementById("btnEvSembrar");
    if (btnS) {
      btnS.addEventListener("click", function () {
        var aviso = document.getElementById("evAviso");
        if (aviso) aviso.textContent = "sembrando lecciones…";
        pedir("/api/evolucion/sembrar-lecciones", { method: "POST" })
          .then(function (r) {
            if (aviso) {
              aviso.textContent =
                "Lecciones: " + r.n_lecciones_totales + " totales (" +
                r.n_nuevas + " nuevas, " + r.n_preservadas + " preservadas)";
            }
            cargarVista(true);
          })
          .catch(function (e) {
            if (aviso) aviso.textContent = "";
            mostrarError("evResumen", e);
          });
      });
    }
  }

  // Se engancha al menú existente sin modificarlo: se observa cuándo la vista
  // pasa a estar activa. Así no se altera el comportamiento de app.js.
  function observarMenu() {
    var vista = document.getElementById("vista-evolucion");
    if (!vista) return;
    var cargada = false;
    var obs = new MutationObserver(function () {
      if (vista.classList.contains("activa") && !cargada) {
        cargada = true;
        cargarVista(false);
      }
    });
    obs.observe(vista, { attributes: true, attributeFilter: ["class"] });
    // Si la vista ya estuviera activa al cargar el módulo.
    if (vista.classList.contains("activa")) {
      cargada = true;
      cargarVista(false);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () {
      activar();
      observarMenu();
    });
  } else {
    activar();
    observarMenu();
  }
})();
