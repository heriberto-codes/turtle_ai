(() => {
  "use strict";

  const section = document.querySelector(".home-video");
  const heading = section.querySelector("#intro_video");
  const poster = section.querySelector(".home-video-poster");
  const playButton = section.querySelector(".home-video-play");

  playButton.addEventListener("click", () => {
    const player = document.createElement("iframe");
    player.className = "home-video-player";
    player.title = "Turtle AI introduction video";
    player.allow = "autoplay; fullscreen";
    player.src = "https://www.youtube-nocookie.com/embed/3rYF_gZH8mE?autoplay=1&playsinline=1";

    poster.replaceWith(player);
    playButton.hidden = true;
    heading.focus();
  }, { once: true });

  playButton.hidden = false;
})();
