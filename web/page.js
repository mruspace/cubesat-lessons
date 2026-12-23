// Shows the Print button.
const printLink = document.querySelector(".print");
if (printLink && window.print) {
  printLink.hidden = false;
  printLink.querySelector("button").addEventListener("click", () => window.print());
}

// Makes the answer boxes grow with the text in browsers that have no
// field-sizing. It does not save or send anything.
if (!CSS.supports("field-sizing", "content")) {
  const fit = (t) => { t.style.height = "auto"; t.style.height = t.scrollHeight + t.offsetHeight - t.clientHeight + "px"; };
  const all = () => document.querySelectorAll("textarea").forEach(fit);
  document.addEventListener("input", (e) => { if (e.target.matches("textarea")) fit(e.target); });
  for (const e of ["load", "resize", "beforeprint", "afterprint"]) addEventListener(e, all);
}
