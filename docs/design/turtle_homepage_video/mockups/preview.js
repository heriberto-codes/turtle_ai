const playButton = document.querySelector(".play-button");
const resetButton = document.querySelector(".reset-button");
const poster = document.querySelector(".video-poster");
const playerPreview = document.querySelector(".player-preview");
const searchInput = document.querySelector("#search_input");
const menuButton = document.querySelector(".menu-button");
const sidebar = document.querySelector("#site_navigation");
const mobile = window.matchMedia("(max-width: 760px)");

playButton.hidden = false;

playButton.addEventListener("click", () => {
  poster.hidden = true;
  playButton.hidden = true;
  playerPreview.hidden = false;
  resetButton.hidden = false;
  playerPreview.focus();
});

resetButton.addEventListener("click", () => {
  playerPreview.hidden = true;
  resetButton.hidden = true;
  poster.hidden = false;
  playButton.hidden = false;
  playButton.focus();
});

document.addEventListener("keydown", (event) => {
  if ((event.ctrlKey || event.metaKey) && !event.altKey && event.key.toLowerCase() === "k") {
    event.preventDefault();
    searchInput.focus();
  }
});

function updateMenu() {
  menuButton.hidden = !mobile.matches;
  sidebar.hidden = mobile.matches && menuButton.getAttribute("aria-expanded") === "false";
}

menuButton.addEventListener("click", () => {
  const expanded = menuButton.getAttribute("aria-expanded") === "true";
  menuButton.setAttribute("aria-expanded", String(!expanded));
  updateMenu();
});

mobile.addEventListener("change", updateMenu);
updateMenu();
