// The header and footer every page shares: edit them here only.
// Each page loads this right after <body data-page="…">; the tab whose
// page matches is marked as the current one.
(function () {
  // The version on sale: the only place to change it on a release.
  const version = "0.2.7";
  const pages = [
    ["index", "Главная"],
    ["features", "Возможности"],
    ["download", "Скачать"],
    ["news", "Что нового"],
  ];
  const here = document.body.dataset.page;
  const tabs = pages
    .map(([page, name]) => `<a${page === here ? ' class="here"' : ""} href="${page}.html">${name}</a>`)
    .join("\n    ");

  document.currentScript.insertAdjacentHTML("beforebegin", `
<header><div class="page">
  <a class="mark" href="index.html"><img src="img/logo.png" alt="">Betone</a>
  <nav>
    ${tabs}
  </nav>
</div></header>
<div class="raster"></div>`);

  document.addEventListener("DOMContentLoaded", () => {
    document.body.insertAdjacentHTML("beforeend", `
<footer><div class="page">
  <a href="privacy.html">Конфиденциальность</a>
  <span>© 2026 Егор Ткаченко</span>
</div></footer>`);
  });

  // Every <span data-version> shows the version.
  document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-version]").forEach((el) => (el.textContent = version));
  });
})();
