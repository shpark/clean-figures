{ // The contents list stands beside the text, and goes away while a wide block passes its place. Without this script it stays in the text.
  const toc = document.querySelector(".toc"), GAP = 12;
  let wide = [];
  const place = () => {
    const t = toc.getBoundingClientRect();
    toc.classList.toggle("away", wide.some(e => { const r = e.getBoundingClientRect(); return r.top < t.bottom + GAP && r.bottom > t.top - GAP; }));
  };
  const find = () => {
    toc.classList.remove("in-text");
    let beside = getComputedStyle(toc).position === "fixed";
    const edge = toc.getBoundingClientRect().right + GAP;
    if (beside && document.querySelector("h1").getBoundingClientRect().left < edge) { toc.classList.add("in-text"); beside = false; }      // the text itself is too wide
    const walk = e => [...e.children].flatMap(c => {
      if (c === toc || c.matches("script, style")) return [];
      const r = c.getBoundingClientRect();
      if (r.width && r.height && r.left < edge && !c.contains(toc)) return [c];      // a box around the whole page is no wide block
      return c.matches("svg") || getComputedStyle(c).overflowX !== "visible" ? [] : walk(c);      // what scrolls inside a box cannot reach the list
    });
    wide = beside ? walk(document.body) : [];
    place();
  };
  addEventListener("scroll", place, {passive: true});
  addEventListener("resize", find);
  addEventListener("load", find);
  document.addEventListener("toggle", find, true);
  find();
}
