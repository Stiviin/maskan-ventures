(function () {
  var STORAGE_KEY = "maskanCompareList";
  var MAX_COMPARE = 4;

  function getList() {
    try {
      var raw = localStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : [];
    } catch (e) {
      return [];
    }
  }

  function saveList(list) {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(list));
  }

  function renderTray() {
    var list = getList();
    var tray = document.getElementById("compareTray");
    if (!tray) return;
    if (list.length === 0) {
      tray.style.display = "none";
      return;
    }
    tray.style.display = "flex";
    var countEl = document.getElementById("compareCount");
    if (countEl) countEl.textContent = list.length;
    var link = document.getElementById("compareNowLink");
    if (link) link.href = "/compare/?ids=" + list.join(",");
  }

  function syncCheckboxes() {
    var list = getList();
    document.querySelectorAll(".compare-input").forEach(function (box) {
      box.checked = list.indexOf(box.value) !== -1;
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    syncCheckboxes();
    renderTray();

    document.addEventListener("change", function (e) {
      if (!e.target.classList.contains("compare-input")) return;
      var list = getList();
      var id = e.target.value;
      if (e.target.checked) {
        if (list.length >= MAX_COMPARE) {
          alert("You can compare up to " + MAX_COMPARE + " properties at a time.");
          e.target.checked = false;
          return;
        }
        if (list.indexOf(id) === -1) list.push(id);
      } else {
        list = list.filter(function (x) { return x !== id; });
      }
      saveList(list);
      renderTray();
    });

    var clearBtn = document.getElementById("compareClear");
    if (clearBtn) {
      clearBtn.addEventListener("click", function () {
        saveList([]);
        syncCheckboxes();
        renderTray();
      });
    }
  });
})();
