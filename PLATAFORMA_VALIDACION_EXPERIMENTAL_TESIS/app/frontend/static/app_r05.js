/* Módulo del selector de rondas R01–R05 y del panel R05 (Sprint 02).
 *
 * Consume las utilidades compartidas de `app.js` —`pedir`, `esc`, `mensaje`,
 * `ocupar`, `mostrarError`— sin redefinirlas: existe una sola implementación de
 * cada una. Se carga DESPUÉS de `app.js` y de `app_r03.js`.
 *
 * Regla de presentación que este módulo hace cumplir: una ronda carga
 * EXCLUSIVAMENTE sus propios resultados. Cuando un dato no existe se muestra su
 * estado (`NO_DISPONIBLE`, `NO_DOCUMENTADO`, `NO_CUMPLE`, `NO_APLICA`) y nunca se
 * completa con un valor inferido.
 */

(function () {
  "use strict";

  /** Rótulos de estado que se muestran tal cual, sin interpretación. */
  var ESTADOS_ESPECIALES = [
    "CUMPLE",
    "NO_CUMPLE",
    "NO_DISPONIBLE",
    "NO_DOCUMENTADO",
    "NO_APLICA",
  ];

  var cacheRondas = null;
  var rondaActual = null;

  // ------------------------------------------------------------------
  // Utilidades locales
  // ------------------------------------------------------------------

  /**
   * Presenta un valor respetando su estado cuando no es un dato.
   *
   * Un estado como `NO_DISPONIBLE` no es un valor: es una declaración, y se
   * muestra con su propia marca visual en lugar de como si fuera una cifra.
   */
  function presentar(valor) {
    if (valor === null || valor === undefined || valor === "") {
      return '<span class="no-disponible">NO_DISPONIBLE</span>';
    }
    if (typeof valor === "string" && ESTADOS_ESPECIALES.indexOf(valor) !== -1) {
      var clase = valor === "CUMPLE" ? "ok" : "no-disponible";
      return '<span class="' + clase + '">' + esc(valor) + "</span>";
    }
    if (typeof valor === "object") {
      return "<code>" + esc(JSON.stringify(valor)) + "</code>";
    }
    return esc(String(valor));
  }

  /** Construye una rejilla de pares etiqueta/valor. */
  function rejilla(pares) {
    var html = "";
    pares.forEach(function (par) {
      if (par[1] === undefined) return;
      html +=
        '<div class="metrica"><span class="etiqueta">' +
        esc(par[0]) +
        '</span><span class="valor">' +
        presentar(par[1]) +
        "</span></div>";
    });
    return html;
  }

  /** Muestra una lista de cadenas. */
  function lista(elementos, vacio) {
    if (!elementos || !elementos.length) {
      return '<p class="nota">' + esc(vacio || "Sin elementos declarados.") + "</p>";
    }
    return (
      "<ul>" +
      elementos
        .map(function (e) {
          return "<li>" + esc(e) + "</li>";
        })
        .join("") +
      "</ul>"
    );
  }

  // ------------------------------------------------------------------
  // Vista 11 — Selector de rondas
  // ------------------------------------------------------------------

  function cargarSelector() {
    var selector = document.getElementById("selectorRonda");
    if (!selector) return;

    pedir("/api/rondas")
      .then(function (datos) {
        cacheRondas = datos;
        selector.innerHTML = "";
        datos.rondas.forEach(function (r) {
          var opcion = document.createElement("option");
          opcion.value = r.ronda;
          var etiqueta = r.ronda + " · " + r.nombre;
          if (!r.consultable) etiqueta += " (no consultable)";
          opcion.textContent = etiqueta;
          selector.appendChild(opcion);
        });

        var unicidad = document.getElementById("rondasUnicidad");
        if (unicidad) {
          var v = datos.verificacion_unicidad;
          unicidad.textContent =
            "Identificadores únicos: " +
            v.veredicto +
            " · " +
            v.n_rondas +
            " rondas registradas (" +
            v.identificadores.join(", ") +
            ").";
        }

        selector.addEventListener("change", function () {
          mostrarRonda(selector.value);
        });
        if (datos.rondas.length) mostrarRonda(datos.rondas[0].ronda);
      })
      .catch(function (e) {
        mostrarError("rondaFicha", e);
      });
  }

  function mostrarRonda(identificador) {
    rondaActual = identificador;
    pedir("/api/rondas/" + encodeURIComponent(identificador))
      .then(pintarRonda)
      .catch(function (e) {
        mostrarError("rondaFicha", e);
      });
  }

  function pintarRonda(r) {
    // Ficha.
    var ficha = document.getElementById("rondaFicha");
    if (ficha) {
      ficha.innerHTML = rejilla([
        ["Ronda", r.ronda],
        ["Nombre", r.nombre],
        ["Objetivo", r.objetivo],
        ["Periodo", r.periodo],
        ["Alcance", r.identificadores.alcance_de_la_muestra],
        ["Tipo de datos", r.tipo_datos],
        ["Origen", r.origen],
        ["Estado", r.estado],
        ["Versión del algoritmo", r.version_algoritmo],
        ["Fecha", r.fecha],
        ["Responsable", r.responsable],
        ["Consultable", r.consultable ? "SÍ" : "NO"],
      ]);
    }

    // Los diez identificadores.
    var ids = document.getElementById("rondaIdentificadores");
    if (ids) {
      var d = r.identificadores;
      ids.innerHTML = rejilla([
        ["Identificador lógico", d.identificador_logico],
        ["Nombre físico de carpeta", d.nombre_fisico_carpeta],
        ["Identificador interno de ejecución", d.identificador_interno_ejecucion],
        ["Periodo académico", d.periodo_academico],
        ["Origen de los datos", d.origen_de_los_datos],
        ["Alcance de la muestra", d.alcance_de_la_muestra],
        ["Tipo de referencia", d.tipo_de_referencia],
        ["Estado de validación", d.estado_de_validacion],
        ["Versión del algoritmo", d.version_del_algoritmo],
        ["Fecha de ejecución", d.fecha_de_ejecucion],
      ]);
    }

    // Prerrequisitos.
    var pre = document.getElementById("rondaPrerrequisitos");
    if (pre) {
      if (!r.prerrequisitos || !r.prerrequisitos.length) {
        pre.innerHTML = '<p class="nota">Esta ronda no declara prerrequisitos.</p>';
      } else {
        var filas = r.prerrequisitos
          .map(function (p) {
            return (
              "<tr><td>" +
              esc(p.nombre) +
              "</td><td>" +
              presentar(p.estado) +
              "</td><td>" +
              esc(p.detalle) +
              "</td></tr>"
            );
          })
          .join("");
        pre.innerHTML =
          "<table><thead><tr><th>Prerrequisito</th><th>Estado</th>" +
          "<th>Detalle</th></tr></thead><tbody>" +
          filas +
          "</tbody></table>";
      }
    }

    // Validaciones.
    var val = document.getElementById("rondaValidaciones");
    if (val) {
      var vfilas = (r.validaciones || [])
        .map(function (v) {
          return (
            "<tr><td>" +
            esc(v.naturaleza) +
            "</td><td>" +
            presentar(v.estado) +
            "</td><td>" +
            esc(v.evidencia) +
            "</td></tr>"
          );
        })
        .join("");
      val.innerHTML =
        vfilas.length
          ? "<table><thead><tr><th>Naturaleza</th><th>Estado</th>" +
            "<th>Evidencia</th></tr></thead><tbody>" +
            vfilas +
            "</tbody></table>"
          : '<p class="nota">Sin estados de validación declarados.</p>';
    }

    // Resultados.
    var res = document.getElementById("rondaResultados");
    if (res) {
      res.innerHTML = rejilla(
        Object.keys(r.resultados || {}).map(function (k) {
          return [k, r.resultados[k]];
        })
      );
    }

    // Limitaciones.
    var lim = document.getElementById("rondaLimitaciones");
    if (lim) {
      lim.innerHTML = (r.limitaciones || [])
        .map(function (l) {
          return "<li>" + esc(l) + "</li>";
        })
        .join("");
      if (!r.limitaciones || !r.limitaciones.length) {
        lim.innerHTML = "<li>No se declararon limitaciones.</li>";
      }
    }

    // Auditoría.
    var aud = document.getElementById("rondaAuditoria");
    if (aud) {
      aud.innerHTML = rejilla(
        Object.keys(r.auditoria || {}).map(function (k) {
          return [k, r.auditoria[k]];
        })
      );
    }

    // Selector de ejecución.
    var selEj = document.getElementById("selectorEjecucion");
    if (selEj) {
      selEj.innerHTML = "";
      (r.ejecuciones || []).forEach(function (e) {
        var o = document.createElement("option");
        o.value = e.run_id;
        o.textContent =
          e.run_id + " · " + (e.periodo || "—") + " · " + (e.fecha || "—");
        selEj.appendChild(o);
      });
      if (!r.ejecuciones || !r.ejecuciones.length) {
        var o2 = document.createElement("option");
        o2.textContent = "Sin ejecuciones declaradas";
        selEj.appendChild(o2);
      }
    }
  }

  // ------------------------------------------------------------------
  // Vista 12 — Panel R05
  // ------------------------------------------------------------------

  function cargarPanelR05() {
    var contenedor = document.getElementById("r05Estado");
    if (!contenedor) return;

    pedir("/api/r05/estado")
      .then(function (d) {
        var r = d.ronda;
        contenedor.innerHTML = rejilla([
          ["Ronda", r.ronda],
          ["Estado", r.estado],
          ["Periodo", r.periodo],
          ["Versión del algoritmo", r.version_algoritmo],
          ["Fecha", r.fecha],
          ["Artefactos en disco", d.n_artefactos],
          ["Manifiestos", d.manifiestos.length],
        ]);

        var art = document.getElementById("r05Artefactos");
        if (art) {
          if (!d.artefactos_en_disco.length) {
            art.innerHTML =
              '<p class="no-disponible">No se encontraron exportaciones en disco. ' +
              "Ejecute la exportación para generarlas.</p>";
          } else {
            art.innerHTML =
              "<table><thead><tr><th>Archivo</th><th>Tamaño</th></tr></thead><tbody>" +
              d.artefactos_en_disco
                .map(function (a) {
                  return (
                    "<tr><td>" +
                    esc(a.archivo) +
                    "</td><td>" +
                    (a.bytes / 1048576).toFixed(2) +
                    " MB</td></tr>"
                  );
                })
                .join("") +
              "</tbody></table>";
          }
        }

        var dist = document.getElementById("r05Distribucion");
        if (dist) {
          var bloques = "";
          (d.manifiestos || []).forEach(function (m) {
            var filas = Object.keys(m.distribucion_por_etapa || {})
              .filter(function (k) {
                return m.distribucion_por_etapa[k] > 0;
              })
              .map(function (k) {
                return (
                  "<tr><td>" +
                  esc(k) +
                  "</td><td>" +
                  m.distribucion_por_etapa[k] +
                  "</td></tr>"
                );
              })
              .join("");
            bloques +=
              "<h4>" +
              esc(m.periodo || m.archivo_salida) +
              "</h4>" +
              '<p class="nota">Registros: ' +
              m.registros_totales +
              " · procesados: " +
              m.registros_procesados +
              " · pendientes: " +
              m.registros_pendientes +
              " · fuente intacta: " +
              (m.fuente_no_modificada ? "sí" : "NO") +
              " · última columna: " +
              esc(m.columna_anadida) +
              "</p>" +
              "<table><thead><tr><th>Etapa</th><th>Registros</th></tr></thead><tbody>" +
              filas +
              "</tbody></table>";
          });
          dist.innerHTML =
            bloques || '<p class="nota">Sin manifiestos de exportación.</p>';
        }
      })
      .catch(function (e) {
        mostrarError("r05Estado", e);
      });
  }

  // ------------------------------------------------------------------
  // Activación por vista
  // ------------------------------------------------------------------

  function activarSiCorresponde() {
    var activa = document.querySelector(".vista.activa");
    if (!activa) return;
    if (activa.id === "vista-rondas" && !cacheRondas) cargarSelector();
    if (activa.id === "vista-r05") cargarPanelR05();
  }

  document.addEventListener("DOMContentLoaded", function () {
    var menu = document.getElementById("menu");
    if (menu) {
      menu.addEventListener("click", function () {
        window.setTimeout(activarSiCorresponde, 0);
      });
    }
    // Carga diferida: si la vista ya está activa al cargar, se puebla.
    activarSiCorresponde();
  });
})();
