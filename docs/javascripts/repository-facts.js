(() => {
  const links = [...document.querySelectorAll("[data-repository-facts]")];
  if (!links.length) return;

  const repository = new URL(links[0].href);
  if (repository.hostname !== "github.com") return;
  const api = new URL("/repos" + repository.pathname.replace(/\/$/, ""), "https://api.github.com");
  const count = new Intl.NumberFormat("en", { notation: "compact" });
  const facts = { version: "", stars: "", forks: "" };

  const lists = links.map((link) => {
    const list = document.createElement("ul");
    list.className = "md-source__facts";
    link.querySelector(".md-source__repository").append(list);
    return list;
  });

  function render() {
    for (const list of lists) {
      const items = Object.entries(facts).filter(([, value]) => value).map(([name, value]) => {
        const item = document.createElement("li");
        item.className = "md-source__fact md-source__fact--" + name;
        item.textContent = value;
        return item;
      });
      list.style.display = items.length ? "" : "none";
      list.replaceChildren(...items);
    }
  }

  async function getJSON(url, options) {
    try {
      const response = await fetch(url, options);
      return response.ok ? (await response.json()) ?? {} : {};
    } catch {
      return {};
    }
  }

  async function refreshRelease() {
    // Revalidate GitHub's published release on each visit, independently of repository counts.
    const release = await getJSON(api.href + "/releases/latest", { cache: "no-cache" });
    const { tag_name: tag, draft, prerelease } = release;
    facts.version = draft === false && prerelease === false && typeof tag === "string" ? tag.trim() : "";
    render();
  }

  render();
  refreshRelease();
  getJSON(api).then(({ stargazers_count: stars, forks_count: forks }) => {
    if (Number.isFinite(stars)) facts.stars = count.format(stars);
    if (Number.isFinite(forks)) facts.forks = count.format(forks);
    render();
  });
  window.addEventListener("pageshow", (event) => {
    if (event.persisted) refreshRelease();
  });
})();
