const hamBurger = document.querySelector(".toggle-btn");

hamBurger.addEventListener("click", function () {
  document.querySelector("#sidebar").classList.toggle("expand");
});

(function () {
  const sidebar = document.getElementById('sidebar');
  if (!sidebar) return;

  const toggleBtn = sidebar.querySelector('.toggle-btn');
  const tooltipSelector = '#sidebar .sidebar-link[data-bs-toggle="tooltip"]';

  // store the instances of tooltips to correctly dispose()
  let tooltipInstances = [];

  function initTooltips() {
    disposeTooltips();
    document.querySelectorAll(tooltipSelector).forEach(el => {
      // Initialize only one instance per element
      const existing = bootstrap.Tooltip.getInstance(el);
      if (existing) existing.dispose();

      const inst = new bootstrap.Tooltip(el, {
        trigger: 'hover',
        placement: el.getAttribute('data-bs-placement') || 'right',
        container: document.body,
        popperConfig: {
          modifiers: [{ name: 'offset', options: { offset: [0, 8] } }]
        }
      });
      tooltipInstances.push(inst);
    });
  }

  function disposeTooltips() {
    tooltipInstances.forEach(i => i && i.dispose && i.dispose());
    tooltipInstances = [];
  }

  // Determine the real state of "collapse":
  // if the text (span) is hidden by — styles, consider sidebar collapsed
  function isActuallyCollapsed() {
    const sampleSpan = sidebar.querySelector('.sidebar-link span');
    if (sampleSpan) {
      const ds = window.getComputedStyle(sampleSpan).display;
      return ds === 'none';
    }
    // if the span is not found — fallback in width
    return sidebar.offsetWidth < 100;
  }

  function applyCollapsed(collapsed) {
    if (collapsed) {
      sidebar.classList.add('collapsed');
      initTooltips();
    } else {
      sidebar.classList.remove('collapsed');
      disposeTooltips();
    }
  }

  // Initialization when loading the page (we adjust to the current DOM/CSS)
  document.addEventListener('DOMContentLoaded', function () {
    applyCollapsed(isActuallyCollapsed());
  });

  // Click on toggle: we make a small delay of — in case another script also changes something
  if (toggleBtn) {
    toggleBtn.addEventListener('click', function () {
      setTimeout(() => {
        applyCollapsed(isActuallyCollapsed());
      }, 40); //
    });
  }

  // Respond to resize (user window compression)
  let resizeTimer;
  window.addEventListener('resize', function () {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => applyCollapsed(isActuallyCollapsed()), 150);
  });
})();
