const menuButton = document.querySelector(".menu-toggle");
const menuLinks = document.querySelector(".navbar__links");

if (menuButton && menuLinks) {
    menuButton.addEventListener("click", () => {
        const isOpen = menuLinks.classList.toggle("is-open");
        menuButton.setAttribute("aria-expanded", String(isOpen));
    });

    menuLinks.addEventListener("click", () => {
        menuLinks.classList.remove("is-open");
        menuButton.setAttribute("aria-expanded", "false");
    });
}
