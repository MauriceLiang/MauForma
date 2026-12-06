// Observe the browser's native navigation without intercepting links or history.
const motion = matchMedia("(prefers-reduced-motion: reduce)");

addEventListener("pagereveal", ({ viewTransition }) => {
  const root = document.documentElement;
  root.dataset.navigationTransition = viewTransition ? "pending" : "none";
  if (!viewTransition) return;

  const skipIfReduced = () => {
    if (motion.matches) viewTransition.skipTransition();
  };

  motion.addEventListener("change", skipIfReduced);
  skipIfReduced();

  viewTransition.ready.then(
    () => { root.dataset.navigationTransition = "ready"; },
    () => { root.dataset.navigationTransition = "skipped"; },
  );
  viewTransition.finished.then(
    () => motion.removeEventListener("change", skipIfReduced),
    () => motion.removeEventListener("change", skipIfReduced),
  );
});
