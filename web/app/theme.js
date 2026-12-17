/* Rack-Planer Web – Farbschema.
 *
 * Wird im <head> geladen, damit die Seite sofort im richtigen Farbschema erscheint.
 *   fluent        Fluent-Design mit Liquid Glass, hell/dunkel wie das Betriebssystem (Standard)
 *   fluent-light  Fluent, immer hell
 *   fluent-dark   Fluent, immer dunkel
 *   classic       bisheriges dunkles Farbschema (Grau/Orange) wie die Desktop-Version
 * Die Wahl gilt pro Browser (localStorage).
 */
"use strict";
const RackTheme = (() => {
  const KEY = "rackplaner.theme";
  const PREFS = ["fluent", "fluent-light", "fluent-dark", "classic"];
  const LABELS = { fluent: "Fluent – wie das System", "fluent-light": "Fluent – hell", "fluent-dark": "Fluent – dunkel",
    classic: "Klassisch (dunkel, Orange)" };
  const ACCENT = { classic: "#e8800c", light: "#0067c0", dark: "#4cc2ff" };
  const mq = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
  const listeners = [];
  let pref = "fluent";
  try { const p = localStorage.getItem(KEY); if (PREFS.includes(p)) pref = p; } catch (e) { /* privat */ }

  const scheme = () => (pref === "classic" || pref === "fluent-dark" ? "dark" : pref === "fluent-light" ? "light"
    : (mq && mq.matches ? "dark" : "light"));

  function apply() {
    const d = document.documentElement;
    d.dataset.theme = pref === "classic" ? "classic" : "fluent";
    d.dataset.scheme = scheme();
    d.style.colorScheme = scheme();
  }
  function set(p) {
    if (!PREFS.includes(p) || p === pref) return;
    pref = p;
    try { localStorage.setItem(KEY, p); } catch (e) { /* privat */ }
    apply();
    listeners.forEach((fn) => fn());
  }
  if (mq) {
    const onSys = () => { if (pref === "fluent") { apply(); listeners.forEach((fn) => fn()); } };
    if (mq.addEventListener) mq.addEventListener("change", onSys); else if (mq.addListener) mq.addListener(onSys);
  }
  apply();
  return {
    PREFS, LABELS, set, apply,
    pref: () => pref,
    isClassic: () => pref === "classic",
    scheme,
    /** Akzentfarbe für Zeichnung (Auswahl) und 3D-Ansicht. */
    accent: () => (pref === "classic" ? ACCENT.classic : ACCENT[scheme()]),
    /** Zeichnung des Schranks: hell (wie Export) im hellen Fluent-Schema, sonst dunkel. */
    ink: () => (pref !== "classic" && scheme() === "light" ? "light" : "dark"),
    onChange: (fn) => listeners.push(fn),
  };
})();
