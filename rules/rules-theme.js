(function () {
  "use strict";

  const storageKey = "htki-rules-theme";
  const root = document.documentElement;
  const validModes = ["auto", "light", "dark"];
  let mode = "auto";

  try {
    const savedMode = window.localStorage.getItem(storageKey);
    if (validModes.includes(savedMode)) mode = savedMode;
  } catch (error) {
    // Storage can be unavailable in restricted browsing contexts.
  }
  root.dataset.theme = mode;

  document.addEventListener("DOMContentLoaded", function () {
    const controls = document.getElementById("theme-controls");
    const select = document.getElementById("rules-theme");
    if (!controls || !select) return;

    select.value = mode;
    select.addEventListener("change", function () {
      if (!validModes.includes(select.value)) return;
      mode = select.value;
      root.dataset.theme = mode;
      try {
        window.localStorage.setItem(storageKey, mode);
      } catch (error) {
        // The current selection still works when persistence is blocked.
      }
    });
    controls.hidden = false;
  });
}());
