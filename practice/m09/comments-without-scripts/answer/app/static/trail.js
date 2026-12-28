"use strict";
// The comments come as data, in an element that the browser does not run.
const comments = JSON.parse(document.getElementById("comments-data").textContent);

function filter() {
  const word = document.getElementById("word").value.toLowerCase();
  let shown = 0;
  document.querySelectorAll(".comment").forEach((article, number) => {
    article.hidden = !comments[number].text.toLowerCase().includes(word);
    shown += article.hidden ? 0 : 1;
  });
  // textContent writes text. innerHTML would read the word of the visitor as HTML.
  document.getElementById("total").textContent = `${shown} with ${word}`;
}

document.getElementById("filter").addEventListener("click", filter);
