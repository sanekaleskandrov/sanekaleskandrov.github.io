# DeckDuo · M5Stack Cardputer ADV

[English](https://sanekaleskandrov.github.io/) · [Русский](https://sanekaleskandrov.github.io/ru/)

| Pizzeria Simulator · DeckDuo home | Game Store · 23 games |
|---|---|
| ![Pizzeria Simulator ready to launch](docs/images/ffps-home.png) | ![Current game catalogue](docs/images/store.png) |
| **The Long Drive** | **Applications · beta 18** |
| ![The Long Drive card](docs/images/longdriv-store.png) | ![Telegram with test messages](docs/images/telegram.png) |

Desktop renders. [New games](https://sanekaleskandrov.github.io/screenshots/#game-ffps) · [Геймплей по главам](https://sanekaleskandrov.github.io/ru/screenshots/#video) · [Приложения](https://sanekaleskandrov.github.io/ru/screenshots/#apps) · [Beta 18 channel](https://github.com/sanekaleskandrov/Cardputer-Ports/tree/main/store/v2/apps)

Project site for the DeckDuo firmware preview, [BinDeck](https://github.com/sanekaleskandrov/BinDeck),
[Cardputer-Ports](https://github.com/sanekaleskandrov/Cardputer-Ports),
[Vice City](https://github.com/sanekaleskandrov/Vice-City-Cardputer-ADV) and the
[reVC-ADV](https://github.com/sanekaleskandrov/reVC-ADV) and
[PocketTG-ADV](https://github.com/sanekaleskandrov/PocketTG-ADV) forks.

Run `python build.py` with Python 3.11+ to render the English and Russian pages
and sitemap. Preview with `python -m http.server 8080 --directory docs`.
GitHub Pages serves `main:/docs` without a JavaScript runtime. Images are
selected public captures from the linked project repositories. Refresh them
with `python images.py --screens-only` if those repositories are checked out beside this one.
`python downloads.py` builds the complete Signal Grid ZIP from the committed
Cardputer-Ports catalogue after verifying its hashes. `images.py` also builds
the four native game archives, including a blank POSTAL Plus profile. Other download links
point directly to the public RAM programs. No personal data packs are hosted.

Design review: [Unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).
The locally hosted [Manrope](docs/fonts/OFL.txt) fonts use the SIL Open Font License.
The [M5Stack Cardputer ADV product photo](https://m5stack-doc.oss-cn-shenzhen.aliyuncs.com/1178/Cardputer-Adv_05.webp)
is cropped and composited with the DeckDuo menu. `docs/deck.wasm` is a browser
build of the firmware renderer, shelf, store, setup and remote controls. The
demo uses a sample card and simulated services. Enter previews stills rather
than running ESP32 binaries. Press 7 for playable clips and M for sound.
The static page still works without WebAssembly.
