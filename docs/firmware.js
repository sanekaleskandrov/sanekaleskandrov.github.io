(() => {
  const project = "sanekaleskandrov/BinDeck";
  const github = `https://github.com/${project}`;
  const downloads = [...document.querySelectorAll("[data-firmware-download]")];
  const changelog = document.getElementById("firmware-releases");
  if (!downloads.length && !changelog) return;

  const russian = document.documentElement.lang === "ru";
  const version = tag => {
    const parts = /^v(\d{1,4})\.(\d{1,4})\.(\d{1,4})(?:-beta\.(\d{1,6}))?$/.exec(tag);
    return parts ? [Number(parts[1]), Number(parts[2]), Number(parts[3]),
      parts[4] === undefined ? Number.MAX_SAFE_INTEGER : Number(parts[4])] : null;
  };
  const compare = (a, b) => {
    for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return a[i] - b[i];
    return 0;
  };
  const element = (tag, text) => {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    return node;
  };
  const hasAsset = (release, name) => release.assets.some(asset =>
    asset?.name === name && asset.state === "uploaded");

  function releaseRow(release) {
    const tag = release.tag_name;
    const folder = `${github}/releases/download/${tag}`;
    const article = element("article");
    article.className = "firmware-release";
    article.id = article.dataset.release = tag;
    const row = element("div");
    row.className = "firmware-release-row";
    const links = element("div");
    links.className = "firmware-release-links";
    const bin = element("a", russian ? "Скачать BIN" : "Download BIN");
    bin.href = `${folder}/DeckDuo.bin`;
    links.append(bin);
    if (hasAsset(release, "SHA256SUMS.txt")) {
      const checksum = element("a", "SHA-256");
      checksum.href = `${folder}/SHA256SUMS.txt`;
      links.append(checksum);
    }
    row.append(element("h3", `DeckDuo ${tag.slice(1)}`), links);
    const details = element("details");
    const notes = element("p", russian ? "Подробности в релизе на GitHub." : "See the release on GitHub.");
    notes.className = "release-notes";
    const link = element("a", "GitHub Release");
    link.href = `${github}/releases/tag/${tag}`;
    const source = element("p");
    source.append(link);
    details.append(element("summary", russian ? "Что изменилось" : "What changed"), notes, source);
    article.append(row, details);
    return article;
  }

  function updateArchive(releases) {
    const entries = new Map([...changelog.querySelectorAll("[data-release]")].map(article =>
      [article.dataset.release, article]));
    for (const release of releases) {
      const { tag_name: tag, body, published_at: date } = release;
      const article = entries.get(tag) || releaseRow(release);
      entries.set(tag, article);
      if (typeof date === "string" && /^\d{4}-\d\d-\d\dT/.test(date) && !article.querySelector("time")) {
        const time = element("time", date.slice(0, 10));
        time.dateTime = date;
        article.querySelector("summary").append(time);
      }
      const notes = typeof body === "string" ? body
        .replace(/^#{1,6}\s+/gm, "")
        .replace(/\[([^\]\n]+)\]\(https?:\/\/[^)\n]+\)/g, "$1")
        .replace(/\*\*([^*\n]+)\*\*|`([^`\n]+)`/g, (_, bold, code) => bold ?? code)
        .trim().slice(0, 12000) : "";
      if (notes) article.querySelector(".release-notes").textContent = notes;
    }
    const sorted = [...entries].sort(([a], [b]) => compare(version(b), version(a)));
    if (!sorted[0][1].isConnected) sorted[0][1].querySelector("details").open = true;
    changelog.replaceChildren(...sorted.map(([, article]) => article));
  }

  async function load() {
    const response = await fetch(`https://api.github.com/repos/${project}/releases?per_page=100`, {cache: "no-cache"});
    if (!response.ok) return;
    const data = await response.json();
    if (!Array.isArray(data)) return;
    const firmware = data.filter(release => release && !release.draft && version(release.tag_name) &&
      Array.isArray(release.assets) && hasAsset(release, "DeckDuo.bin"))
      .sort((a, b) => compare(version(b.tag_name), version(a.tag_name)));
    if (!firmware.length) return;
    const latest = firmware[0].tag_name;
    for (const link of downloads) {
      const [, fallbackTag, filename] = link.href.match(/\/download\/([^/]+)\/([^/]+)$/) || [];
      const fallback = version(fallbackTag);
      const available = firmware.find(release => hasAsset(release, filename));
      if (!fallback || !available || compare(version(available.tag_name), fallback) < 0) continue;
      link.href = `${github}/releases/download/${available.tag_name}/${filename}`;
      link.title = `DeckDuo ${available.tag_name.slice(1)} · ${filename}`;
    }
    const label = document.querySelector("[data-firmware-version]");
    if (label && downloads.some(link => link.href.endsWith(`/${latest}/DeckDuo.bin`)))
      label.textContent = `Cardputer ADV · ${latest.slice(1).replace("-beta.", " beta ")}`;
    if (changelog) updateArchive(firmware);
  }
  // The current download and the full historical archive also work without the API.
  load().catch(() => {});
})();
