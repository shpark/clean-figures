{ // Copy buttons for the boxes of code of components.css (code-e, change-e, tabs-e). scripts/finish.py and scripts/book.py put this into pages that need it.
  // In a console it copies only the commands after "$ ", and in a change only the new version.
  const words = { ko: { copy: "복사", commands: "명령 복사", done: "복사됨", failed: "복사 안 됨" }, en: { copy: "Copy", commands: "Copy the commands", done: "Copied", failed: "Not copied" } };
  const say = words[document.documentElement.lang.split("-")[0]] ?? words.en;
  for (const pre of document.querySelectorAll(".cf-code-e pre, .cf-change-e pre, .cf-tabs-e pre")) {
    const code = pre.querySelector("code") ?? pre, button = document.createElement("button");
    const commands = [...(code.matches(".language-console, .is-console") ? code.textContent.matchAll(/^\$ ((?:[^\\\n]|\\[^])+)/gm) : [])].map(m => m[1]);
    const text = () => {
      if (commands.length) return commands.join("\n");
      const copy = code.cloneNode(true);
      for (const old of copy.querySelectorAll("del")) old.remove();
      return copy.textContent.replace(/\n$/, "");
    };
    const show = (state, name) => { button.className = `cf-code-copy ${state}`; button.title = name; button.setAttribute("aria-label", name); };
    const rest = () => show("", commands.length ? say.commands : say.copy);
    button.type = "button";
    button.addEventListener("click", async () => {
      let done = true;
      try { await navigator.clipboard.writeText(text()); }
      catch {      // a page over http has no clipboard
        const area = Object.assign(document.createElement("textarea"), { value: text() });
        document.body.append(area);
        area.select();
        done = document.execCommand("copy");
        area.remove();
        button.focus({ preventScroll: true });
      }
      done ? show("is-done", say.done) : show("is-failed", say.failed);
      setTimeout(rest, 1500);
    });
    rest();
    pre.before(button);
  }
}
