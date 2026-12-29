# DeckDuo · M5Stack Cardputer ADV

[English](https://sanekaleskandrov.github.io/) · [Русский](https://sanekaleskandrov.github.io/ru/)

| Firmware home | Game Store |
|---|---|
| ![DeckDuo launcher](docs/images/deckduo.png) | ![Game catalogue](docs/images/store.png) |
| **GTA Vice City** | **Remote Play** |
| ![VC3D installer](docs/images/vice.png) | ![Windows connection](docs/images/remote.png) |

Desktop renders from the new firmware. [All 28 screenshots](https://sanekaleskandrov.github.io/screenshots/) · [Скриншоты на русском](https://sanekaleskandrov.github.io/ru/screenshots/)

Project site for the DeckDuo firmware preview, [BinDeck](https://github.com/sanekaleskandrov/BinDeck),
[Cardputer-Ports](https://github.com/sanekaleskandrov/Cardputer-Ports),
[Vice City](https://github.com/sanekaleskandrov/Vice-City-Cardputer-ADV) and the
[reVC-ADV](https://github.com/sanekaleskandrov/reVC-ADV) and
[PocketTG-ADV](https://github.com/sanekaleskandrov/PocketTG-ADV) forks.

Run `python build.py` with Python 3.11+ to render the English and Russian pages
and sitemap. Preview with `python -m http.server 8080 --directory docs`.
GitHub Pages serves `main:/docs` without a JavaScript runtime. Images are
selected public captures from the linked project repositories. Refresh them
with `python images.py` if those repositories are checked out beside this one.
`python downloads.py` builds the complete Signal Grid ZIP from the committed
Cardputer-Ports catalogue after verifying its hashes. Other download links
point directly to the public RAM programs. No personal data packs are hosted.

Design review: [Unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).
The locally hosted [Manrope](docs/fonts/OFL.txt) fonts use the SIL Open Font License.
