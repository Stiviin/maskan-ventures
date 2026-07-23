document.addEventListener("DOMContentLoaded", function () {
  var toggle = document.getElementById("dashMenuToggle");
  var sidebar = document.getElementById("dashSidebar");
  if (toggle && sidebar) {
    toggle.addEventListener("click", function () {
      sidebar.classList.toggle("open");
    });
  }

  // Auto-slugify title -> slug on the listing form
  var titleInput = document.getElementById("id_title");
  var slugInput = document.getElementById("id_slug");
  if (titleInput && slugInput) {
    titleInput.addEventListener("input", function () {
      if (!slugInput.dataset.userEdited) {
        slugInput.value = titleInput.value
          .toLowerCase()
          .replace(/[^a-z0-9]+/g, "-")
          .replace(/(^-|-$)/g, "");
      }
    });
    slugInput.addEventListener("input", function () {
      slugInput.dataset.userEdited = "true";
    });
  }
});
