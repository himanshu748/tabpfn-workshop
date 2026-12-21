const walkthrough = document.querySelector('video[src="walkthrough.mp4"]');
for (const chapter of document.querySelectorAll(".chapters button")) {
  chapter.addEventListener("click", () => {
    walkthrough.currentTime = Number(chapter.dataset.time);
    walkthrough.scrollIntoView({ block: "center" });
    walkthrough.play().catch(() => walkthrough.focus());
  });
}
