(() => {
  const links = [...document.querySelectorAll("[data-repository-facts]")];
  if (!links.length) return;

  const repository = new URL(links[0].href);
  if (repository.hostname !== "github.com") return;
  const api = new URL("/repos" + repository.pathname.replace(/\/$/, ""), "https://api.github.com");
  const count = new Intl.NumberFormat("en", { notation: "compact" });
  const facts = { version: "", stars: "", forks: "" };
  const fallbackLifetime = 5 * 60_000;
  const maximumWait = 60 * 60_000;
  const storagePrefix = "repository-badge:" + api.pathname.toLowerCase() + ":";
  const memory = {};
  let versionExpiry;
  let refreshingRelease = false;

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

  function read(name) {
    if (Object.hasOwn(memory, name)) return memory[name];
    try {
      return JSON.parse(sessionStorage.getItem(storagePrefix + name));
    } catch {
      return null;
    }
  }

  function write(name, value) {
    try {
      sessionStorage.setItem(storagePrefix + name, JSON.stringify(value));
      delete memory[name];
    } catch {
      memory[name] = value;
    }
  }

  function fallback(name) {
    const entry = read(name);
    const age = Date.now() - entry?.confirmedAt;
    return age >= 0 && age < fallbackLifetime ? entry : null;
  }

  function showVersion(tag, expiresAt) {
    clearTimeout(versionExpiry);
    facts.version = tag;
    render();
    if (expiresAt) {
      versionExpiry = setTimeout(() => showVersion(""), Math.max(0, expiresAt - Date.now()));
    }
  }

  function showReleaseFallback() {
    const cached = fallback("release");
    const tag = typeof cached?.tag === "string" ? cached.tag : "";
    showVersion(tag, tag ? cached.confirmedAt + fallbackLifetime : undefined);
  }

  function rememberRateLimit(headers) {
    const now = Date.now();
    const retryAfter = headers.get("Retry-After");
    const retryDelay = /^\d+$/.test(retryAfter) ? Number(retryAfter) * 1000 : Date.parse(retryAfter) - now;
    const reset = headers.get("X-RateLimit-Remaining") === "0"
      ? Number(headers.get("X-RateLimit-Reset")) * 1000 - now : 0;
    const delay = Math.min(maximumWait, Math.max(0, retryDelay || 0, reset || 0) || 60_000);
    const previous = read("retryAt");
    const deadline = previous <= now + maximumWait ? Math.max(previous, now + delay) : now + delay;
    write("retryAt", deadline);
  }

  async function getJSON(url, options) {
    const now = Date.now();
    const retryAt = read("retryAt");
    if (retryAt > now && retryAt <= now + maximumWait) return {};

    try {
      const response = await fetch(url, { ...options, signal: AbortSignal.timeout?.(8_000) });
      if (response.status === 403 || response.status === 429) rememberRateLimit(response.headers);
      return { status: response.status, data: response.ok ? await response.json() : null };
    } catch {
      return {};
    }
  }

  async function refreshRelease() {
    if (refreshingRelease) return;
    refreshingRelease = true;
    showReleaseFallback();
    const { status, data } = await getJSON(api.href + "/releases/latest", { cache: "no-cache" });
    refreshingRelease = false;
    const { tag_name: tag, draft, prerelease } = data ?? {};
    if (status === 404 || draft === true || prerelease === true) {
      write("release", null);
      showVersion("");
    } else if (draft === false && prerelease === false && typeof tag === "string" && tag.trim()) {
      write("release", { tag: tag.trim(), confirmedAt: Date.now() });
      showVersion(tag.trim());
    }
  }

  function showCounts({ stargazers_count: stars, forks_count: forks }) {
    if (!Number.isFinite(stars) || !Number.isFinite(forks)) return;
    facts.stars = count.format(stars);
    facts.forks = count.format(forks);
    render();
  }

  showCounts(fallback("counts")?.data ?? {});
  refreshRelease();
  getJSON(api).then(({ data }) => {
    if (!Number.isFinite(data?.stargazers_count) || !Number.isFinite(data?.forks_count)) return;
    write("counts", { data: { stargazers_count: data.stargazers_count, forks_count: data.forks_count }, confirmedAt: Date.now() });
    showCounts(data);
  });
  window.addEventListener("pageshow", (event) => {
    if (event.persisted) refreshRelease();
  });
})();
