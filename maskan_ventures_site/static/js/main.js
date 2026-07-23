document.addEventListener("DOMContentLoaded", function () {
  // Mobile nav toggle
  var toggle = document.getElementById("navToggle");
  var nav = document.getElementById("mainNav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      nav.classList.toggle("open");
      if (nav.classList.contains("open")) {
        nav.style.display = "flex";
        nav.style.flexDirection = "column";
        nav.style.position = "absolute";
        nav.style.top = "72px";
        nav.style.left = "0";
        nav.style.right = "0";
        nav.style.background = "#f7f3ea";
        nav.style.padding = "16px 24px";
        nav.style.gap = "14px";
        nav.style.borderBottom = "1px solid #e4dcc8";
      } else {
        nav.removeAttribute("style");
      }
    });
  }

  // Featured carousel arrows
  var track = document.getElementById("carouselTrack");
  var prev = document.getElementById("carouselPrev");
  var next = document.getElementById("carouselNext");
  if (track && prev && next) {
    var scrollAmount = 324;
    prev.addEventListener("click", function () {
      track.scrollBy({ left: -scrollAmount, behavior: "smooth" });
    });
    next.addEventListener("click", function () {
      track.scrollBy({ left: scrollAmount, behavior: "smooth" });
    });
  }
});
