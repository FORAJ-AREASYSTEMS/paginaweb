const searchForm = document.querySelector("[data-site-search]");

if (searchForm) {
  const searchInput = searchForm.querySelector('input[type="search"]');
  const categories = [...document.querySelectorAll("[data-search-category]")];
  const emptyState = document.querySelector("[data-search-empty]");

  const normalizeText = (text) => text
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();

  const updateResults = () => {
    const query = normalizeText(searchInput.value.trim());
    let visibleResults = 0;

    categories.forEach((category) => {
      const results = [...category.querySelectorAll("[data-search-result]")];
      let visibleInCategory = 0;

      results.forEach((result) => {
        const matches = normalizeText(result.textContent).includes(query);
        result.hidden = !matches;
        if (matches) visibleInCategory += 1;
      });

      category.hidden = visibleInCategory === 0;
      visibleResults += visibleInCategory;
    });

    emptyState.hidden = query.length === 0 || visibleResults > 0;
  };

  searchInput.addEventListener("input", updateResults);
  searchForm.addEventListener("submit", (event) => {
    event.preventDefault();
    updateResults();
  });
  updateResults();
}
