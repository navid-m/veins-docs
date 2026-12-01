(function () {
  "use strict";

  var input = document.getElementById("search-input");
  var results = document.getElementById("search-results");
  var pages = window.VEINS_SEARCH || [];
  if (!input || !results) return;

  function hide() {
    results.hidden = true;
    results.textContent = "";
  }

  function snippet(text, terms) {
    var lower = text.toLowerCase();
    var position = -1;
    for (var i = 0; i < terms.length; i++) {
      position = lower.indexOf(terms[i]);
      if (position >= 0) break;
    }
    if (position < 0) position = 0;
    var start = Math.max(0, position - 55);
    var end = Math.min(text.length, position + 115);
    var value = text.slice(start, end).replace(/\s+/g, " ").trim();
    if (start > 0) value = "…" + value;
    if (end < text.length) value += "…";
    return value;
  }

  function render(matches, terms) {
    results.textContent = "";
    if (!matches.length) {
      var empty = document.createElement("div");
      empty.className = "search-empty";
      empty.textContent = "no matching pages";
      results.appendChild(empty);
      results.hidden = false;
      return;
    }
    for (var i = 0; i < matches.length; i++) {
      var page = matches[i].page;
      var link = document.createElement("a");
      link.href = page.url;
      var title = document.createElement("strong");
      title.textContent = page.title;
      var detail = document.createElement("span");
      detail.textContent = snippet(page.text, terms);
      link.appendChild(title);
      link.appendChild(detail);
      results.appendChild(link);
    }
    results.hidden = false;
  }

  function search() {
    var query = input.value.trim().toLowerCase();
    if (!query) {
      hide();
      return;
    }
    var terms = query.split(/\s+/).filter(Boolean);
    var matches = [];
    for (var i = 0; i < pages.length; i++) {
      var page = pages[i];
      var title = page.title.toLowerCase();
      var text = page.text.toLowerCase();
      var score = 0;
      var found = true;
      for (var j = 0; j < terms.length; j++) {
        var term = terms[j];
        if (title.indexOf(term) >= 0) {
          score += 10;
        } else if (text.indexOf(term) >= 0) {
          score += 1;
        } else {
          found = false;
          break;
        }
      }
      if (found) matches.push({ page: page, score: score });
    }
    matches.sort(function (left, right) {
      return right.score - left.score;
    });
    render(matches.slice(0, 8), terms);
  }

  input.addEventListener("input", search);
  input.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
      input.value = "";
      hide();
      input.blur();
      return;
    }
    if (event.key === "Enter") {
      var first = results.querySelector("a");
      if (first) window.location.href = first.getAttribute("href");
    }
  });
  document.addEventListener("click", function (event) {
    if (!event.target.closest(".site-search")) hide();
  });
})();
