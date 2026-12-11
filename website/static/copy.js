(() => {
  "use strict";

  for (const block of document.querySelectorAll("[data-copy-prompt]")) {
    const button = block.querySelector("button");
    const prompt = block.querySelector("code");
    const status = block.querySelector("[role='status']");
    let copying = false;

    button.addEventListener("click", async () => {
      if (copying) return;
      copying = true;
      status.textContent = "";
      try {
        await navigator.clipboard.writeText(prompt.textContent);
        status.textContent = "Prompt copied.";
      } catch {
        status.textContent = "Clipboard unavailable. Select and copy the prompt manually.";
      } finally {
        copying = false;
      }
    });
    button.hidden = false;
  }
})();
