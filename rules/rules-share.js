(() => {
  "use strict";
  const button = document.getElementById("share-rules");
  const status = document.getElementById("share-status");
  const link = document.getElementById("share-rules-link");
  if (!button || !status || !link) return;
  const url = "https://htki.de/rules/";
  const german = (navigator.language || "").toLowerCase().startsWith("de");
  button.hidden = false;
  button.addEventListener("click", async () => {
    if (button.disabled) return;
    button.disabled = true;
    status.textContent = "";
    try {
      if (typeof navigator.share === "function") {
        try {
          await navigator.share({title: "HTKI AI Rules · Infrastructure Matters", text: "Read and share the canonical HTKI AI Rules.", url});
          return;
        } catch (error) {
          if (error && error.name === "AbortError") return;
        }
      }
      try {
        if (!navigator.clipboard || typeof navigator.clipboard.writeText !== "function") throw new Error("Clipboard unavailable");
        await navigator.clipboard.writeText(url);
        status.textContent = german ? "Link kopiert." : "Link copied.";
      } catch (_) {
        status.textContent = german ? "Bitte den sichtbaren Link kopieren." : "Please copy the visible link.";
        link.focus();
      }
    } finally {
      button.disabled = false;
    }
  });
})();
