/* ==========================================================================
   IntegriQuality · Script único del sitio
   ========================================================================== */

/* --------------------------------------------------------------------------
   CONFIGURACIÓN — CAMBIA ESTOS DOS VALORES ANTES DE PUBLICAR
   -------------------------------------------------------------------------- */

// URL de la aplicación desplegada en producción que se usará como demo.
// ⚠️ CAMBIA ESTO por la URL real de tu app (por ejemplo "https://demo.tudominio.es").
// Solo se usa en demo.html: en el botón "Abrir la demo en pantalla completa"
// (atributo data-demo-fullscreen) y en el src del iframe. El resto de botones
// "Probar la demo" del sitio enlazan a demo.html para que se vean antes los usuarios de prueba.
const DEMO_URL = "https://google.com";

// Endpoint de Formspree para el formulario de contacto.
// ⚠️ CAMBIA "TU_ID_AQUI" por el identificador de tu formulario en https://formspree.io
const FORMSPREE_ENDPOINT = "https://formspree.io/f/xvkaaval";

/* -------------------------------------------------------------------------- */

(function () {
  "use strict";

  const DEMO_CONFIGURED = !/TU-APP-EN-PRODUCCION/.test(DEMO_URL);
  const FORM_CONFIGURED = !/TU_ID_AQUI/.test(FORMSPREE_ENDPOINT);

  document.documentElement.classList.add("js");

  /* ---------- Año actual en el pie ---------- */
  const year = String(new Date().getFullYear());
  document.querySelectorAll("[data-year]").forEach(function (el) {
    el.textContent = year;
  });

  /* ---------- Cabecera: sombra al hacer scroll ---------- */
  const header = document.querySelector(".site-header");
  if (header) {
    const onScroll = function () {
      header.classList.toggle("is-scrolled", window.scrollY > 4);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  /* ---------- Menú móvil ---------- */
  const toggle = document.querySelector(".nav-toggle");
  const nav = document.getElementById("site-nav");
  if (toggle && nav) {
    const desktop = window.matchMedia("(min-width: 1000px)");

    const setOpen = function (open) {
      toggle.setAttribute("aria-expanded", String(open));
      toggle.setAttribute("aria-label", open ? "Cerrar menú" : "Abrir menú");
      nav.classList.toggle("is-open", open);
    };

    toggle.addEventListener("click", function () {
      setOpen(toggle.getAttribute("aria-expanded") !== "true");
    });

    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) setOpen(false);
    });

    document.addEventListener("keydown", function (e) {
      if (
        e.key === "Escape" &&
        toggle.getAttribute("aria-expanded") === "true"
      ) {
        setOpen(false);
        toggle.focus();
      }
    });

    document.addEventListener("click", function (e) {
      if (
        toggle.getAttribute("aria-expanded") === "true" &&
        !nav.contains(e.target) &&
        !toggle.contains(e.target)
      ) {
        setOpen(false);
      }
    });

    const onChange = function () {
      if (desktop.matches) setOpen(false);
    };
    if (desktop.addEventListener) desktop.addEventListener("change", onChange);
  }

  /* ---------- Animaciones de aparición ---------- */
  const reduceMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)",
  ).matches;
  const revealEls = document.querySelectorAll(".reveal");
  if (reduceMotion || !("IntersectionObserver" in window)) {
    revealEls.forEach(function (el) {
      el.classList.add("is-visible");
    });
  } else {
    const io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            io.unobserve(entry.target);
          }
        });
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.08 },
    );
    revealEls.forEach(function (el) {
      io.observe(el);
    });
  }

  /* ---------- Botones de pantalla completa (solo demo.html) ---------- */
  // Tienen href="#demo-app" como reserva; si DEMO_URL está configurada,
  // apuntan a la app y se abren en una pestaña nueva.
  document.querySelectorAll("[data-demo-fullscreen]").forEach(function (a) {
    if (!DEMO_CONFIGURED) return;
    a.href = DEMO_URL;
    a.target = "_blank";
    a.rel = "noopener";
    if (!a.querySelector(".visually-hidden")) {
      const hint = document.createElement("span");
      hint.className = "visually-hidden";
      hint.textContent = " (se abre en una pestaña nueva)";
      a.appendChild(hint);
    }
  });

  document.querySelectorAll("[data-demo-url-text]").forEach(function (el) {
    el.textContent = DEMO_CONFIGURED
      ? DEMO_URL.replace(/^https?:\/\//, "").replace(/\/$/, "")
      : "demo de IntegriQuality";
  });

  if (!DEMO_CONFIGURED) {
    document
      .querySelectorAll("[data-demo-unconfigured]")
      .forEach(function (el) {
        el.hidden = false;
      });
  }

  /* ---------- iframe de la demo (demo.html) ---------- */
  const frame = document.getElementById("demo-frame");
  if (frame) {
    const loading = document.getElementById("demo-loading");
    const fallback = document.getElementById("demo-fallback");
    const desktopDemo = window.matchMedia("(min-width: 900px)");
    let started = false;

    const showFallback = function () {
      if (loading) loading.hidden = true;
      if (fallback) fallback.hidden = false;
    };

    const startFrame = function () {
      if (started || !desktopDemo.matches) return;
      started = true;
      if (!DEMO_CONFIGURED) {
        showFallback();
        return;
      }
      let loaded = false;
      // Si en 25 s no se ha cargado nada, mostramos el mensaje de reserva.
      const timer = window.setTimeout(function () {
        if (!loaded) showFallback();
      }, 25000);
      frame.addEventListener("load", function () {
        loaded = true;
        window.clearTimeout(timer);
        if (loading) loading.hidden = true;
      });
      frame.addEventListener("error", function () {
        window.clearTimeout(timer);
        showFallback();
      });
      frame.src = DEMO_URL;
    };

    // En móvil no se carga el iframe (la sección está oculta por CSS).
    startFrame();
    if (desktopDemo.addEventListener)
      desktopDemo.addEventListener("change", startFrame);
  }

  /* ---------- Formulario de contacto ---------- */
  const form = document.getElementById("contact-form");
  if (form) {
    const status = document.getElementById("form-status");
    const submitBtn = form.querySelector('button[type="submit"]');
    const submitLabel = submitBtn ? submitBtn.textContent : "";
    const warning = document.getElementById("form-config-warning");

    if (!FORM_CONFIGURED && warning) warning.hidden = false;

    const showStatus = function (type, text) {
      status.innerHTML = "";
      const div = document.createElement("div");
      div.className = "msg msg-" + type;
      div.textContent = text;
      status.appendChild(div);
    };

    const setError = function (field, message) {
      const error =
        document.getElementById(field.id + "-error") ||
        (field.closest(".field") &&
          field.closest(".field").querySelector(".field-error"));
      if (message) field.setAttribute("aria-invalid", "true");
      else field.removeAttribute("aria-invalid");
      if (error) error.textContent = message || "";
    };

    const validators = {
      nombre: function (v) {
        return v.trim().length >= 2 ? "" : "Indica tu nombre.";
      },
      empresa: function (v) {
        return v.trim().length >= 2 ? "" : "Indica el nombre de tu empresa.";
      },
      email: function (v) {
        if (!v.trim()) return "Indica tu email.";
        return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim())
          ? ""
          : "Revisa el formato del email (ejemplo: nombre@empresa.es).";
      },
      telefono: function (v) {
        if (!v.trim()) return "";
        return /^[+()\d\s.-]{6,20}$/.test(v.trim())
          ? ""
          : "Revisa el número de teléfono.";
      },
      sector: function (v) {
        return v ? "" : "Selecciona un sector.";
      },
      mensaje: function (v) {
        return v.trim().length >= 10
          ? ""
          : "Cuéntanos un poco más (mínimo 10 caracteres).";
      },
      privacidad: function (_v, el) {
        return el.checked
          ? ""
          : "Debes aceptar la política de privacidad para enviar el formulario.";
      },
    };

    const validateField = function (el) {
      const fn = validators[el.name];
      if (!fn) return true;
      const msg = fn(el.value, el);
      setError(el, msg);
      return !msg;
    };

    Object.keys(validators).forEach(function (name) {
      const el = form.elements[name];
      if (!el) return;
      el.addEventListener("blur", function () {
        if (el.value || el.type === "checkbox") validateField(el);
      });
      el.addEventListener("input", function () {
        if (el.getAttribute("aria-invalid") === "true") validateField(el);
      });
      el.addEventListener("change", function () {
        if (el.getAttribute("aria-invalid") === "true") validateField(el);
      });
    });

    const setSending = function (sending) {
      if (!submitBtn) return;
      submitBtn.disabled = sending;
      submitBtn.textContent = sending ? "Enviando…" : submitLabel;
      form.setAttribute("aria-busy", String(sending));
    };

    form.addEventListener("submit", function (e) {
      e.preventDefault();

      let firstInvalid = null;
      Object.keys(validators).forEach(function (name) {
        const el = form.elements[name];
        if (el && !validateField(el) && !firstInvalid) firstInvalid = el;
      });
      if (firstInvalid) {
        showStatus("error", "Revisa los campos marcados antes de enviar.");
        firstInvalid.focus();
        return;
      }

      // Honeypot: si un bot lo rellena, simulamos éxito sin enviar nada.
      const honeypot = form.elements["_gotcha"];
      if (honeypot && honeypot.value) {
        showStatus("ok", "Gracias. Hemos recibido tu solicitud.");
        form.reset();
        return;
      }

      if (!FORM_CONFIGURED) {
        showStatus(
          "error",
          "El formulario todavía no está configurado, así que no se ha enviado. Escríbenos por email mientras tanto.",
        );
        return;
      }

      const modulos = Array.prototype.map.call(
        form.querySelectorAll('input[name="modulos"]:checked'),
        function (c) {
          return c.value;
        },
      );

      const payload = {
        nombre: form.elements.nombre.value.trim(),
        empresa: form.elements.empresa.value.trim(),
        email: form.elements.email.value.trim(),
        telefono: form.elements.telefono.value.trim(),
        sector: form.elements.sector.value,
        modulos: modulos.length ? modulos.join(", ") : "Sin indicar",
        mensaje: form.elements.mensaje.value.trim(),
        privacidad: "Aceptada",
        _subject: "Solicitud de información · IntegriQuality",
        _replyto: form.elements.email.value.trim(),
      };

      setSending(true);
      showStatus("info", "Enviando tu solicitud…");

      fetch(FORMSPREE_ENDPOINT, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json",
        },
        body: JSON.stringify(payload),
      })
        .then(function (res) {
          if (res.ok) {
            form.reset();
            showStatus(
              "ok",
              "¡Gracias! Hemos recibido tu solicitud y te responderemos lo antes posible.",
            );
            return;
          }
          return res
            .json()
            .catch(function () {
              return {};
            })
            .then(function (data) {
              const detail =
                data && Array.isArray(data.errors)
                  ? data.errors
                      .map(function (er) {
                        return er.message;
                      })
                      .join(" ")
                  : "";
              showStatus(
                "error",
                "No se ha podido enviar el formulario. " +
                  (detail ? detail + " " : "") +
                  "Inténtalo de nuevo o escríbenos por email.",
              );
            });
        })
        .catch(function () {
          showStatus(
            "error",
            "No se ha podido conectar. Comprueba tu conexión e inténtalo de nuevo, o escríbenos por email.",
          );
        })
        .finally(function () {
          setSending(false);
        });
    });
  }

  // Módulos: al llegar por un enlace (#id) se despliega su detalle.
  function abrirModulo() {
    var id = decodeURIComponent(location.hash.slice(1));
    var el = id ? document.getElementById(id) : null;
    var det = el && el.querySelector ? el.querySelector("details.module-more") : null;
    if (det) det.open = true;
  }
  window.addEventListener("hashchange", abrirModulo);
  abrirModulo();
})();
