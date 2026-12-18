const sectionNavigation = document.querySelector("[data-section-navigation]");

if (sectionNavigation) {
  const sections = [...document.querySelectorAll("[data-section-step]")];
  const previousButton = sectionNavigation.querySelector("[data-section-previous]");
  const nextButton = sectionNavigation.querySelector("[data-section-next]");
  const sectionStatus = sectionNavigation.querySelector("[data-section-status]");

  if (sections.length && previousButton && nextButton && sectionStatus) {
    let currentIndex = 0;

    const showSection = (index, behavior = "smooth") => {
      currentIndex = index;
      sections.forEach((section, index) => {
        const isCurrent = index === currentIndex;
        section.hidden = !isCurrent;
        if (isCurrent) {
          section.setAttribute("aria-current", "step");
        } else {
          section.removeAttribute("aria-current");
        }
      });

      previousButton.disabled = currentIndex === 0;
      nextButton.disabled = currentIndex === sections.length - 1;

      const heading = sections[currentIndex].querySelector("h1, h2, h3");
      sectionStatus.textContent = `Sección ${currentIndex + 1} de ${sections.length}: ${heading ? heading.textContent.trim() : "Información institucional"}`;

      window.scrollTo({
        top: 0,
        behavior,
      });
    };

    previousButton.addEventListener("click", () => {
      if (currentIndex > 0) {
        const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        showSection(currentIndex - 1, reduceMotion ? "auto" : "smooth");
      }
    });

    nextButton.addEventListener("click", () => {
      if (currentIndex < sections.length - 1) {
        const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        showSection(currentIndex + 1, reduceMotion ? "auto" : "smooth");
      }
    });

    sectionNavigation.hidden = false;
    showSection(0, "auto");
  }
}
