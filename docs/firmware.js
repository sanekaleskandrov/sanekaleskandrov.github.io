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

  function showNotes(releases) {
    const entries = releases.slice(0, 10).map((release, index) => {
      const { tag_name: tag, body, published_at: date } = release;
      const details = element("details");
      details.open = index === 0;
      const summary = element("summary", `DeckDuo ${tag.slice(1)}`);
      if (typeof date === "string" && /^\d{4}-\d\d-\d\dT/.test(date)) {
        const time = element("time", date.slice(0, 10));
        time.dateTime = date;
        summary.append(time);
      }
      const notes = typeof body === "string" ? body
        .replace(/^#{1,6}\s+/gm, "")
        .replace(/\[([^\]\n]+)\]\(https?:\/\/[^)\n]+\)/g, "$1")
        .replace(/\*\*([^*\n]+)\*\*|`([^`\n]+)`/g, (_, bold, code) => bold ?? code)
        .trim().slice(0, 12000) : "";
      const text = element("p", notes || (russian ? "Подробности в релизе на GitHub." : "See the release on GitHub."));
      text.className = "release-notes";
      const link = element("a", russian ? "Релиз и файлы на GitHub" : "Release and files on GitHub");
      link.href = `${github}/releases/tag/${tag}`;
      details.append(summary, text, link);
      return details;
    });
    changelog.replaceChildren(...entries);
  }

  async function load() {
    const response = await fetch(`https://api.github.com/repos/${project}/releases?per_page=30`, {cache: "no-cache"});
    if (!response.ok) return;
    const data = await response.json();
    if (!Array.isArray(data)) return;
    const firmware = data.filter(release => release && !release.draft && version(release.tag_name) &&
      Array.isArray(release.assets) && release.assets.some(asset => asset?.name === "DeckDuo.bin" && asset.state === "uploaded"))
      .sort((a, b) => compare(version(b.tag_name), version(a.tag_name)));
    if (!firmware.length) return;
    const latest = firmware[0].tag_name;
    for (const link of downloads) {
      const [, fallbackTag, filename] = link.href.match(/\/download\/([^/]+)\/([^/]+)$/) || [];
      const fallback = version(fallbackTag);
      const available = firmware.find(release => release.assets.some(asset =>
        asset?.name === filename && asset.state === "uploaded"));
      if (!fallback || !available || compare(version(available.tag_name), fallback) < 0) continue;
      link.href = `${github}/releases/download/${available.tag_name}/${filename}`;
      link.title = `DeckDuo ${available.tag_name.slice(1)} · ${filename}`;
    }
    const label = document.querySelector("[data-firmware-version]");
    if (label && downloads.some(link => link.href.endsWith(`/${latest}/DeckDuo.bin`)))
      label.textContent = `Cardputer ADV · ${latest.slice(1).replace("-beta.", " beta ")}`;
    if (changelog) showNotes(firmware);
  }
  // The download and the latest verified release still work without the API.
  load().catch(() => {});
})();
