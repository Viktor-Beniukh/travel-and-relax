function setActiveNavLink() {
  const currentPath = window.location.pathname;
  const navLinks = document.querySelectorAll(".main-nav-link");

  navLinks.forEach(link => {
    link.classList.remove("active");

    const linkPath = new URL(link.href, window.location.origin).pathname;

    if (linkPath === currentPath) {
      link.classList.add("active");
    }
  });
}

function closeNavbarOnMobile() {
  const navbarCollapse = document.getElementById("navbarCollapse");
  if (navbarCollapse.classList.contains("show")) {
    const bsCollapse = bootstrap.Collapse.getInstance(navbarCollapse)
        || new bootstrap.Collapse(navbarCollapse, { toggle: false });
    bsCollapse.hide();
  }
}

document.addEventListener("click", function (e) {
  const clickedLink = e.target.closest(
    "#navbarCollapse .main-nav-link, #navbarCollapse .profile-name, #navbarCollapse .auth-btn"
  );

  if (clickedLink) {
    closeNavbarOnMobile();
  }
});
