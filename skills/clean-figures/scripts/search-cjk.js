// book.py adds this to the search library of mdBook. That library, elasticlunr, drops every letter that is not Latin, so it never finds a Korean, Japanese or Chinese word.
// A query with such letters is looked up in the stored text instead. Every word must occur, also inside a longer one: "잠금" finds "잠금을". Other queries work as before.
(() => {
  const CJK = /[\u1100-\u11ff\u3040-\u30ff\u3130-\u318f\u3400-\u9fff\uac00-\ud7a3]/;
  const load = elasticlunr.Index.load, plain = s => s.normalize("NFC").toLowerCase(), count = (text, word) => text.split(word).length - 1;
  elasticlunr.Index.load = data => {
    const index = load.call(elasticlunr.Index, data), search = index.search.bind(index);
    let pages;
    index.search = (query, options) => {
      const phrase = plain(query).trim().replace(/\s+/g, " ");
      if (!CJK.test(phrase)) return search(query, options);
      pages ??= Object.entries(data.documentStore.docs).map(([ref, doc]) => ({ ref, doc, title: plain(doc.title), body: plain(doc.body) }));
      const words = phrase.split(" ");
      return pages.filter(p => words.every(w => p.title.includes(w) || p.body.includes(w)))
        .map(p => ({ ref: p.ref, doc: p.doc, score: [phrase, ...words].reduce((sum, w) => sum + 10 * count(p.title, w) + Math.min(5, count(p.body, w)), 0) }))
        .sort((a, b) => b.score - a.score);
    };
    return index;
  };
  // mdBook searches after a key only. A paste with the mouse has none, and some input methods send it before the last letter is in the box.
  const box = document.getElementById("mdbook-searchbar");
  box?.addEventListener("input", () => box.dispatchEvent(new Event("keyup")));
})();
