"""Render the complete site, including both language variants, without JavaScript."""
from html import escape
from pathlib import Path
from urllib.parse import urlencode
import json
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parent / 'docs'
author = 'sanekaleskandrov'
site = f'https://{author}.github.io'
github = f'https://github.com/{author}'
ports, binrepo, vc, fork, tg = [github + '/' + name for name in
    ('Cardputer-Ports', 'BinDeck', 'Vice-City-Cardputer-ADV', 'reVC-ADV', 'PocketTG-ADV')]
upstream = 'https://github.com/Velipetroll/GTA_VC_POTATO_EDITION_-reVC-'
beta = 'v0.2.0-beta.9'
release = binrepo+'/releases/tag/'+beta
assets = binrepo+'/releases/download/'+beta+'/'
pager = 'https://github.com/pxn00/telegram-pager-cardputer'
languages = ('en', 'ru')
apps_channel = ports+'/tree/main/store/v2/apps'
channel_version = '0.2.0-beta.18'
current_assets = binrepo+'/releases/download/v'+channel_version+'/'
# Last checked on 2027-01-01. The page replaces this with the GitHub total when available.
firmware_download_snapshot = 82
archived_builds = range(10, 18)
archive_tag = 'deckduo-beta-archive'
game_release = ports+'/releases/download/v0.2.0/'
game_bins = {
    'Signal Grid': 'GRID', 'GTA San Andreas': 'SA-STATE', 'GTA Vice City': 'VC3D',
    'Buckshot Roulette 3D': 'BRM-RAM', 'Wheelie Challenge': 'WC-RAM', 'FR Legends': 'FRL-RAM',
    'Geometry Dash': 'GD-RAM', 'POSTAL Plus': 'POSTAL', 'Does Not Commute': 'COMMUTE',
    'Counter-Strike 1.6': 'CS16', 'Pizzeria Simulator': 'FFPS', 'Five Nights at Freddy’s': 'FNAF',
    'FNAF 3': 'FNAF3', 'Granny': 'GRANNY', 'Half-Life': 'HALFLIFE', 'The Long Drive': 'LONGDRIV',
    'Minecraft PE 3.0': 'MCPE', 'Drunken Goddess Reflux': 'PUKEY', 'Plants vs. Zombies': 'PVZ',
    'Side Effects': 'SIDEFX', 'Stardew Valley': 'STARDEW', 'Terraria': 'TERRARIA',
    'Ultimate Custom Night': 'UCN',
}
beta_history = {
    1: ('First beta with the Wi-Fi game store and Remote Play.',
        'Первая бета с магазином игр по Wi-Fi и Remote Play.'),
    2: ('Media player for music, photos and prepared video.',
        'Медиаплеер для музыки, фотографий и подготовленного видео.'),
    3: ('FR Legends and Geometry Dash added to the store.',
        'В магазин добавлены FR Legends и Geometry Dash.'),
    4: ('Fixed Wheelie Challenge installation on a clean microSD.',
        'Исправлена установка Wheelie Challenge на чистую карту microSD.'),
    5: ('POSTAL Plus added to the store.',
        'В магазин добавлена POSTAL Plus.'),
    6: ('The store began fetching new games, artwork and screenshots from GitHub.',
        'Магазин начал получать новые игры, обложки и скриншоты из GitHub.'),
    7: ('Wi-Fi installation of full Counter-Strike 1.6 and Half-Life resource packs.',
        'Установка полных пакетов ресурсов Counter-Strike 1.6 и Half-Life по Wi-Fi.'),
    8: ('Text browser with Wi-Fi and search.',
        'Текстовый браузер по Wi-Fi с поиском.'),
    9: ('Image previews, quick links and MJPEG video in the browser.',
        'Превью картинок, быстрые ссылки и MJPEG-видео в браузере.'),
    10: ('Faster one-pass game loading directly from the home screen.',
         'Ускорен прямой запуск игр из главного меню: BIN читается за один проход.'),
    11: ('Faster background changes while scrolling the game list.',
         'Фоны быстрее переключаются при листании списка игр.'),
    12: ('Game loading progress on the cover and a fix for launches after using Wi-Fi.',
         'Прогресс загрузки на обложке и исправление запуска игр после работы Wi-Fi.'),
    13: ('Early apps tab and a browser module on microSD.',
         'Ранняя вкладка приложений и модуль браузера на microSD.'),
    14: ('Direct Telegram Bot API, startup checks for game updates and portrait media rotation.',
         'Прямое подключение к Telegram Bot API, проверка обновлений игр на старте и поворот портретных медиа.'),
    15: ('Download speed, ETA and resume in the store; avatars, stickers and GIFs in Telegram.',
         'Скорость, оставшееся время и докачка в магазине; аватарки, стикеры и GIF в Telegram.'),
    16: ('Experimental on-device H.264 video conversion.',
         'Экспериментальная конвертация видео H.264 на Cardputer.'),
    17: ('Russian localization of the experimental feed for Belarus.',
         'Русский интерфейс экспериментальной ленты для Беларуси.'),
    18: ('Faster H.264 conversion and audio in converted video.',
         'Конвертация H.264 стала быстрее, в конвертированных видео появился звук.'),
}
recent_games = [
    ('ffps', 'Pizzeria Simulator'),
    ('longdriv', 'The Long Drive'),
    ('terraria', 'Terraria'),
    ('stardew', 'Stardew Valley'),
    ('fnaf', 'Five Nights at Freddy’s'),
    ('fnaf3', 'FNAF 3'),
    ('ucn', 'Ultimate Custom Night'),
    ('pvz', 'Plants vs. Zombies'),
    ('granny', 'Granny'),
]


def path(slug, lang):
    return ('/ru/' if lang == 'ru' else '/') + (slug + '/' if slug else '')


def download_count(lang, kind, key=None):
    if kind == 'total':
        label = 'Уже скачало' if lang == 'ru' else 'Downloads so far'
        hint = ('Сумма скачиваний BIN всех версий прошивки на GitHub Releases'
                if lang == 'ru' else 'Total firmware BIN downloads on GitHub Releases')
        return f'''<div class="preview-downloads" title="{hint}">
 <span class="preview-downloads-label"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor"
  stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4"/></svg>
  {label}:</span> <strong data-firmware-total>{firmware_download_snapshot}</strong>
</div>'''
    label = 'Скачиваний BIN' if lang == 'ru' else 'BIN downloads'
    attr = f'data-{kind}-count="{escape(key)}"'
    hint = 'По данным GitHub Releases' if lang == 'ru' else 'As reported by GitHub Releases'
    return f'<span class="download-count" title="{hint}">{label}: <strong {attr}>—</strong></span>'


def visit_counter(lang):
    russian = lang == 'ru'
    label = 'Просмотры сайта' if russian else 'Site views'
    alt = 'Общее число просмотров сайта' if russian else 'Total site page views'
    params = urlencode({'label': label, 'color': '205e4e', 'labelColor': '252b30'})
    src = f'https://hits.sh/{author}.github.io/deckduo-site.svg?{params}'
    return f'<img class="site-views" src="{escape(src)}" height="24" alt="{alt}" referrerpolicy="no-referrer">'


def content(lang):
    def t(en, ru):
        return ru if lang == 'ru' else en

    def readme(repo, folder=''):
        return repo + t('/tree/main/' + folder if folder else '', '/blob/main/' + folder + 'README.ru.md')

    store = readme(ports, 'store/')
    remote = readme(binrepo, 'RemotePlay/')
    device = t('Hardware capture', 'Кадр с устройства')
    render = t('Desktop render', 'Рендер на ПК')
    source = t('Source code', 'Исходный код')
    builds = t('Releases', 'Релизы')
    games = t('Games', 'Игры')
    update = binrepo+'/blob/main/'+t('DECKDUO.md#update-an-existing-installation','DECKDUO.ru.md#установка-обновления')
    report = binrepo+'/issues/new?template='+t('bug.yml','bug_ru.yml')
    devices = t('Devices','Устройства')
    pages = {}

    def add(slug, name, title, lead, image, caption, actions, sections, cards=(), repo=None, base=None):
        pages[slug] = dict(name=name, title=title, lead=lead, image=image, caption=caption,
                           actions=actions, sections=sections, cards=cards, repo=repo, base=base)

    add('', 'DeckDuo',
        t('DeckDuo firmware for M5Stack Cardputer ADV | Games & launcher',
          'DeckDuo — игровая прошивка для M5Stack Cardputer ADV'),
        t('Gaming firmware for M5Stack Cardputer ADV. Launch games from microSD, download them over Wi-Fi or stream a Windows game to the handheld.',
          'Игровая прошивка для M5Stack Cardputer ADV. Запускай игры с microSD, скачивай их по Wi-Fi или играй на карманном экране через Remote Play.'),
        t('deckduo','home-ru'), t('DeckDuo home screen','Главное меню DeckDuo')+' · '+render,
          [(t('Download firmware','Скачать прошивку'),current_assets+'DeckDuo.bin'),
           (t('How to install','Как установить'),path('firmware',lang)),
           (t('Download games','Скачать игры'),path('games',lang)+'#downloads')],
          [(t('How to update DeckDuo','Как обновить DeckDuo'),
           t('If DeckDuo is already installed on your Cardputer ADV, use the Windows USB updater. Start with the guide to check which model and version you have.',
             'Если на Cardputer ADV уже стоит DeckDuo, воспользуйся USB-обновлятором для Windows. Начни с инструкции: там показано, как проверить модель и версию.'),
            [(t('Step-by-step guide','Пошаговая инструкция'),path('firmware',lang)),
             (t('Firmware archive','Архив бета-версий'),path('firmware',lang)+'#changelog')]),
           (t('Applications','Приложения'),
            t('Press 2 for the browser and Telegram Bot API messages. Press R to refresh the list over Wi-Fi. The browser updates independently of the firmware.',
              'Нажми 2, чтобы открыть браузер и сообщения Telegram через бота. Клавиша R обновляет список по Wi-Fi. Браузер обновляется отдельно от прошивки.'),
           [(t('App screenshots','Скриншоты приложений'),path('screenshots',lang)+'#apps'),
            (t('App instructions','Инструкция к приложениям'),apps_channel)]),
         (t('Which device does it run on?','Для какого устройства сделана прошивка?'),
          t('The target is the Cardputer ADV (K132-Adv) with an ESP32-S3, a 240 × 135 display and no PSRAM. The launcher checks the RAM image before running it. Larger game files stay on a FAT32 microSD.',
            'Целевая плата — Cardputer ADV (K132-Adv) с ESP32-S3 и экраном 240 × 135, без PSRAM. Лаунчер проверяет образ перед запуском. Большие файлы игр остаются на карте microSD с FAT32.'),
          [(t('Device compatibility','Таблица совместимости'),path('devices',lang)),(t('Report a bug','Сообщить об ошибке'),report)]),
         (t('Home screen shortcuts','Клавиши главного меню'),
          t('Scroll with W/S. Enter starts a game on the handheld. Use A/D to switch sections, 1 for games, 3 for Wi-Fi, 4 for the store, 5 for setup, 6 for Remote Play, 7 for media and 8 for the browser. M toggles sound.',
            'Листай игры клавишами W/S. На устройстве Enter запускает игру. A/D переключают разделы: 1 — игры, 3 — Wi-Fi, 4 — магазин, 5 — настройки, 6 — Remote Play, 7 — медиа, 8 — браузер. M управляет звуком.'),
          [(t('Store instructions','Инструкция к магазину'),store)]),
         (t('Reading websites','Как читать сайты'),
          t('Connect to Wi-Fi and press 8. Type a URL or search, or press Tab then Enter for the test page. Shift+Tab switches input languages. W/S scroll, A/D select links, I selects media, Enter opens it. A microSD is required for JPEG, PNG, BMP, GIF (up to 2 MiB) and direct MJPEG MP4 (up to 12 MiB). No JavaScript or streaming.',
            'Подключись к Wi-Fi и нажми 8. Введи адрес или запрос либо нажми Tab и Enter для тестовой страницы. Shift+Tab меняет раскладку. W/S листают, A/D выбирают ссылки, I выбирает медиа, Enter открывает. Для JPEG, PNG, BMP, GIF до 2 МиБ и прямых MP4 с MJPEG до 12 МиБ нужна microSD. JavaScript и потоковое видео не поддерживаются.'),
          [(t('Browser screenshots','Скриншоты браузера'),path('screenshots',lang)+'#browser'),(t('Test page','Тестовая страница'),'/mini/')]),
         (t('Music, photos and movies','Музыка, фото и видео'),
          t('Press 7 to browse /MEDIA on your card. Open MP3, JPEG, PNG, BMP, animated GIF or a prepared MP4. Convert H.264 video to MJPEG with MP3 audio on a PC first. Space pauses, A/D switches files and −/+ changes volume.',
            'Нажми 7, чтобы открыть /MEDIA на карте. Плеер читает MP3, JPEG, PNG, BMP, анимированные GIF и подготовленные MP4. Видео H.264 сначала преобразуй на ПК в MJPEG со звуком MP3. Пробел — пауза, A/D — смена файла, −/+ — громкость.'),
          [(t('Video converter','Конвертер видео'),binrepo+'/blob/'+beta+'/Media/'+t('README.md','README.ru.md')),(t('Clips for microSD','Ролики для microSD'),assets+'DeckDuo-Cardputer-Media.zip')]),
         (t('Where are the forks?','Где найти форки?'),
          t('The reVC-ADV fork preserves the history of the Vice City port. PocketTG-ADV contains an English translation tool for the graphical PocketTGPlus client and a separate Telegram text pager.',
            'Форк reVC-ADV сохраняет историю порта Vice City. В PocketTG-ADV есть утилита для перевода графического клиента PocketTGPlus на английский и отдельный текстовый Telegram-пейджер.'),
          [('reVC-ADV',fork),('PocketTG-ADV',tg)])],
        [(t('Game backgrounds','Фоны игр'),t('home-vc','ru-home-vc'),render,path('screenshots',lang)+'#launcher'),
          (t('Game Store','Магазин игр'),t('store','store-ru'),render,path('games',lang)),
          ('Pizzeria Simulator','ffps-home',render,path('screenshots',lang)+'#game-ffps'),
         ('Remote Play',t('remote','remote-ru'),render,path('remote-play',lang))])

    add('firmware',t('Firmware','Прошивка'),
        t('Download and update DeckDuo firmware | Cardputer ADV',
          'Скачать и обновить прошивку DeckDuo — Cardputer ADV'),
        t('Check your model, then choose the instructions for your device. DeckDuo.bin is an update for an existing DeckDuo installation.',
          'Проверь модель устройства, затем выбери свой случай. DeckDuo.bin обновляет уже установленную прошивку DeckDuo.'),
        None,'',
        [(t('Download firmware','Скачать прошивку'),current_assets+'DeckDuo.bin'),
         (t('How to update','Как обновить'),'#update'),
          (t('All beta versions','Все бета-версии'),'#changelog')],[])

    add('devices', devices,
        t('DeckDuo compatibility and board porting | Cardputer models',
          'Совместимость DeckDuo с моделями Cardputer и перенос на другие платы'),
         t('Check the model number on your device. The DeckDuo firmware download is for Cardputer ADV (K132-Adv) with an existing DeckDuo installation.',
           'Сверь маркировку на устройстве. Файл прошивки DeckDuo подходит для обновления уже установленной DeckDuo на Cardputer ADV (K132-Adv).'),
        None, '',
         [(t('Firmware guide','Инструкция по прошивке'),path('firmware',lang)),
         (t('Porting guide','Портирование'),'#porting'),(t('Report a bug','Сообщить об ошибке'),report)],
        [(t('Display and memory','Экран и память'),
          t('Keep the menu at 240 × 135 and scale it in the display driver. One RGB565 frame takes 64,800 bytes. Check rotation, colour order and DMA buffers. Budget internal RAM for the stack, Wi-Fi and the RAM loader even on boards with PSRAM.',
            'Оставь меню в разрешении 240 × 135 и масштабируй кадр в драйвере дисплея. Кадр RGB565 занимает 64 800 байт. Проверь поворот, порядок цветов и буферы DMA. Даже при наличии PSRAM оставь внутреннюю память для стека, Wi-Fi и загрузчика игр.'),
          [(t('RAM app guide','Как перенести игру'),binrepo+'/blob/main/'+t('PORTING.md','PORTING.ru.md'))]),
         (t('Keyboard and audio','Клавиатура и звук'),
          t('Keep pin assignments and bus settings in a board profile. ADV uses a TCA8418 keyboard controller and an ES8311 codec. K132 and K132-V11 need matrix scanning via 74HC138 and NS4168 audio. Test held keys, releases, shortcuts and mute.',
            'Вынеси номера выводов и настройки шин в профиль платы. У ADV клавиатурой управляет TCA8418, звуком — ES8311. Для K132 и K132-V11 нужны опрос матрицы через 74HC138 и вывод звука через NS4168. Проверь удержание и отпускание клавиш, сочетания и отключение звука.'),
          [('M5Stack · '+t('Model comparison','Сравнение моделей'),'https://docs.m5stack.com/en/core/Cardputer-Adv')]),
         (t('Storage and networking','Карта памяти и сеть'),
          t('Isolate the SD and Wi-Fi drivers from the menu. Start with a FAT32 test card and an offline boot. Check a save after a restart, then test clock sync, HTTPS downloads, an interrupted install and recovery. Each game that drives hardware directly needs its own review.',
            'Отдели драйверы microSD и Wi-Fi от меню. Начни с тестовой карты FAT32 и запуска без сети. Проверь сохранение после перезапуска, затем синхронизацию часов, загрузку по HTTPS и восстановление после обрыва. Отдельно проверь игры, которые напрямую обращаются к железу.'),
          [(t('Store format','Формат магазина'),ports+'/blob/main/store/'+t('LIVE.md','LIVE.ru.md'))]),
         (t('Experimental builds','Экспериментальные сборки'),
          t('Build a separate image for each board and include its model in the file name. Check flash size, partition boundaries, the selected boot slot and the recovery procedure. Publish the layout, checksum and hardware test results with the build.',
            'Собирай для каждой платы отдельный образ с моделью в имени файла. Проверь размер flash, границы разделов, загрузочный слот и способ восстановления. Вместе со сборкой опубликуй разметку, контрольную сумму и результаты испытаний на устройстве.'),
          [('GitHub Issues',binrepo+'/issues'),(t('Report a bug','Сообщить об ошибке'),report)])])

    add('games', t('Game Store','Магазин игр'),
        t('Games for M5Stack Cardputer ADV | DeckDuo Game Store',
          'Игры для M5Stack Cardputer ADV — магазин DeckDuo'),
        t('Press 4 in DeckDuo to open the store. Select a game with W/S and press Enter twice. GitHub is the default source. Signal Grid includes all 32 boards.',
          'Нажми 4 в DeckDuo, выбери игру клавишами W/S и дважды нажми Enter. По умолчанию магазин скачивает файлы с GitHub. Все 32 поля Signal Grid входят в комплект.'),
        t('store','store-ru'), t('Game catalogue','Каталог игр')+' · '+render,
        [(t('Download games','Скачать игры'),'#downloads'),(t('Installation guide','Как установить'),store)],
        [(t('Which games are in the store?','Какие игры есть в магазине?'),
           t('The catalogue has 23 games, including Pizzeria Simulator, The Long Drive, Terraria and Stardew Valley. Press R in the store to refresh. Game cards stay on microSD for offline use.',
             'В каталоге 23 игры, в том числе Pizzeria Simulator, The Long Drive, Terraria и Stardew Valley. Нажми R в магазине, чтобы обновить список. Карточки остаются на microSD и доступны без интернета.'),
           [(t('Live catalogue','Текущий каталог'),ports+'/blob/main/store/v2/live/catalog-data.txt'),
            (t('Recent additions','Недавние игры'),path('screenshots',lang)+'#game-ffps'),
            (t('Add a game','Добавить игру'),ports+'/blob/main/store/'+t('LIVE.md','LIVE.ru.md'))]),
         (t('Where do the textures come from?','Откуда берутся текстуры?'),
          t('DeckDuo checks the card first. Missing files for San Andreas, Vice City and Buckshot Roulette come from Cardputer-Ports-Data on GitHub unless you select a personal repository. Press R to resume, D to use DeckData on your LAN or A to return to GitHub.',
            'Сначала DeckDuo проверяет карту. Недостающие файлы для San Andreas, Vice City и Buckshot Roulette магазин берёт из Cardputer-Ports-Data на GitHub, если ты не указал свой репозиторий. R продолжает загрузку, D включает DeckData по локальной сети, A возвращает к GitHub.'),
          [(t('GitHub data source','Свой источник на GitHub'),ports+'/blob/main/store/'+t('GITHUB.md','GITHUB.ru.md')),(t('Publish your game','Опубликовать игру'),ports+'/blob/main/store/'+t('COMMUNITY.md','COMMUNITY.ru.md'))])],
        [('POSTAL Plus',t('home-postal','ru-home-postal'),t('Watch Home · 0:53','Первый уровень · 0:53'),path('screenshots',lang)+'#postal'),
         ('GTA Vice City',t('home-vc','ru-home-vc'),render,path('vice-city',lang)),
         ('GTA San Andreas',t('deckduo','home-ru'),render,readme(ports,'SA-State/')),
         ('Buckshot Roulette 3D',t('home-brm','ru-home-brm'),render,readme(ports,'BR3D-ADV/')),
         ('Geometry Dash',t('home-gd','ru-home-gd'),render,readme(ports,'GD-ADV-project/')),
         ('FR Legends',t('home-frl','ru-home-frl'),render,readme(ports,'FRL-ADV-V7/FRL-ADV/')),
         ('Wheelie Challenge',t('home-wc','ru-home-wc'),render,readme(ports,'Wheelie-ADV/')),
         ('Signal Grid',t('home-grid','ru-home-grid'),render,'#downloads')],repo=ports)

    add('bindeck','BinDeck',
        t('BinDeck RAM launcher for M5Stack Cardputer ADV | ESP32-S3',
          'BinDeck — запуск игр с microSD на M5Stack Cardputer ADV'),
        t('DeckDuo lists microSD games on the home screen. Choose with W/S and press Enter to launch. The standalone BinDeck v0.1.0 download uses a text list and works offline.',
          'Игры с microSD видны сразу на главном экране DeckDuo. Выбери игру через W/S и нажми Enter для запуска. Отдельная версия BinDeck v0.1.0 работает без сети и показывает текстовый список.'),
        t('home-vc','ru-home-vc'), t('Game selection','Выбор игры')+' · '+render,
        [(t('Download offline v0.1.0','Скачать офлайн-версию v0.1.0'),binrepo+'/releases/tag/v0.1.0'),(source,binrepo)],
        [(t('Try the HELLO demo','Как запустить HELLO'),
          t('Copy BD-EN.bin and HELLO.bin to /Firmware on your card. Eject the card, leave USB storage mode and open BD-EN.bin from your existing RAM launcher. Select HELLO.bin with W/S and press Enter twice.',
            'Скопируй BD-EN.bin и HELLO.bin в /Firmware на карте. Безопасно извлеки карту, выйди из режима USB-накопителя и открой BD-EN.bin через уже установленный RAM-лаунчер. Выбери HELLO.bin клавишами W/S и дважды нажми Enter.'),
          [(t('All launch methods','Все способы запуска'),readme(binrepo))]),
         (t('What can BinDeck run?','Какие файлы подходят?'),
          t('The offline launcher checks image segments, entry point and SHA-256. A flash firmware image cannot be launched as a RAM app. DeckDuo adds the Wi-Fi store and Remote Play to its own main menu.',
            'Офлайн-лаунчер проверяет сегменты образа, точку входа и SHA-256. Обычная прошивка для flash не запустится как RAM-приложение. Магазин Wi-Fi и Remote Play находятся в главном меню DeckDuo.'),
          [(t('Porting tutorial','Как перенести игру'),binrepo+'/blob/main/'+t('PORTING.md','PORTING.ru.md'))])],
        [(t('Game backgrounds','Фоны игр'),t('home-frl','ru-home-frl'),render,path('screenshots',lang)+'#launcher'),
         (t('Install a game','Установка игры'),t('store','store-ru'),render,path('games',lang)),
         (t('Main menu','Главное меню'),t('deckduo','home-ru'),render,path('screenshots',lang))],repo=binrepo)

    add('vice-city','GTA Vice City',
        t('GTA Vice City on M5Stack Cardputer ADV | VC3D and reVC-ADV',
          'GTA Vice City на M5Stack Cardputer ADV — VC3D и форк reVC-ADV'),
        t('VC3D is a playable adaptation of GTA Vice City for the ESP32-S3 on M5Stack Cardputer ADV. A software renderer draws the streets, vehicles and pedestrians while the game reads data from microSD.',
          'VC3D — игровая адаптация GTA Vice City для M5Stack Cardputer ADV на ESP32-S3. Город, машины и пешеходы рисуются программно, а данные подгружаются с microSD.'),
        'vice-city',t('On the road','За рулём')+' · '+device,
        [(t('VC3D project','Проект VC3D'),readme(vc)),(t('Download v0.2.0','Скачать v0.2.0'),vc+'/releases/tag/v0.2.0')],
        [(t('Has it run on real hardware?','Игра действительно работает на плате?'),
          t('Yes. The diagnostic build ran on a Cardputer ADV at 240 MHz. Driving reached about 8–10 FPS, dropping to 2.7–5 FPS during some scene changes. The gallery shows 15 frames from the device. The newer language option was tested on a PC.',
            'Да. Диагностическая сборка работала на Cardputer ADV при 240 МГц. Во время езды получалось около 8–10 кадров/с, при смене сцен — иногда 2,7–5. В галерее 15 кадров с устройства. Новую настройку языка проверили на ПК.'),
          [(t('Hardware gallery','Галерея с платы'),vc+'/blob/main/'+t('GALLERY.md','GALLERY.ru.md'))]),
         (t('What is the reVC-ADV fork?','Что такое форк reVC-ADV?'),
          t('The standalone VC3D repository holds the handheld release. The reVC-ADV fork keeps the original Potato Edition history and the Cardputer work on the cardputer-adv branch. The port uses SCM definitions and parameter handling from the upstream project.',
            'Отдельный проект VC3D содержит релиз для портативной платы. В форке reVC-ADV сохранена история Potato Edition и изменения для Cardputer в ветке cardputer-adv. Из исходного проекта взяты определения команд SCM и обработка параметров.'),
          [('reVC-ADV',fork+'/tree/cardputer-adv'),('Potato Edition',upstream)]),
         (t('Which data files do I need?','Какие данные понадобятся?'),
          t('VC3D.bin needs converted files under /Games/VC/. The store checks 41 files on microSD and fetches missing data from the shared sources.txt on GitHub, your own repository (store/mirror.py) or DeckData. Your saved game stays on the card. The release does not include the PC game.',
            'Для VC3D.bin нужны конвертированные файлы в /Games/VC/. Магазин проверяет 41 файл на microSD и получает недостающие данные из общего sources.txt на GitHub, твоего репозитория (store/mirror.py) или через DeckData. Сохранения остаются на карте. ПК-игра в релиз не входит.'),
          [(t('File list','Список файлов'),vc+'/blob/main/VC3D.TXT'),(games,path('games',lang))]),
         (t('Driving controls','Управление'),
          t('Use WASD to move or steer, F to enter a vehicle, Space for the handbrake, V for the camera and H for the horn. Press P to save progress.',
            'WASD — движение и руль, F — сесть в машину, пробел — ручник, V — камера, H — гудок. Нажми P, чтобы сохранить прогресс.'),
          [(t('Controls and tests','Управление и тесты'),readme(vc))])],
        [(t('Police patrol','Патрульная машина'),'police',device,'/images/police.png'),
         (t('Riding a motorcycle','Поездка на мотоцикле'),'motorcycle',device,'/images/motorcycle.png'),
         (t('VC3D installation','Установка VC3D'),'vice',render,path('screenshots',lang)+'#store')],repo=vc,base=fork)

    add('remote-play','Remote Play',
        t('Stream PC games to Cardputer ADV | DeckDuo Remote Play for Windows',
          'Трансляция игр с ПК на Cardputer ADV — DeckDuo Remote Play'),
        t('Remote Play streams the primary Windows display to a Cardputer ADV over your home network. The PC runs the game and receives key presses from the handheld.',
          'Remote Play передаёт изображение с основного монитора Windows на Cardputer ADV по домашней сети. Игра выполняется на ПК, а нажатия приходят с клавиатуры Cardputer.'),
        t('remote','remote-ru'), 'Remote Play · '+render,
        [(t('Download for Windows','Скачать для Windows'),assets+'RemotePlay-Windows.zip'),(t('Windows setup','Настройка Windows'),remote)],
        [(t('How do I connect?','Как подключиться?'),
          t('On Windows with Python 3.13+ and OpenSSL PSK, run Start-RemotePlay.cmd. Press 6 in DeckDuo, enter the ten digits from the PC and press Enter. Focus the game on the main monitor and press F8. Press G0 on the handheld or F12 on the PC to disconnect.',
            'На Windows с Python 3.13+ и OpenSSL PSK запусти Start-RemotePlay.cmd. Нажми 6 в DeckDuo, введи десять цифр с ПК и нажми Enter. Открой игру на основном мониторе и нажми F8. Для отключения нажми G0 на устройстве или F12 на ПК.'),
          [(t('Host files','Файлы для ПК'),binrepo+'/tree/main/RemotePlay')]),
         (t('Which resolutions work?','Какие разрешения доступны?'),
          t('Use A/D before connecting to choose 160 × 90 scaled up or native 240 × 135. Audio stays on the PC. Desktop tests cover both frame sizes and key release on disconnect. Device latency is unmeasured. The client needs DeckDuo development firmware.',
            'Перед подключением выбери через A/D режим 160 × 90 с увеличением или 240 × 135. Звук остаётся на ПК. Оба размера кадров и отпускание клавиш при обрыве проверены на ПК. Задержка на плате пока не измерена. Для клиента нужна тестовая прошивка DeckDuo.'),
          [(t('Desktop test','Проверка на ПК'),binrepo+'/blob/main/RemotePlay/test_stream.py')])],repo=binrepo+'/tree/main/RemotePlay')

    tg_guide = tg + t('', '/blob/cardputer-adv/README.ru.md')
    add('pockettg','PocketTGPlus',
        t('PocketTGPlus on Cardputer ADV | English UI and PocketTG-ADV pager',
          'PocketTGPlus на Cardputer ADV — перевод клиента и пейджер PocketTG-ADV'),
        t('PocketTGPlus is a graphical Telegram client for M5Stack Cardputer ADV with a chat list, photos, drafts, attachments and voice messages. PocketTG-EN.bin keeps the same interface with English menus.',
          'PocketTGPlus — графический Telegram-клиент для M5Stack Cardputer ADV со списком чатов, фотографиями, черновиками, вложениями и голосовыми сообщениями. В PocketTG-EN.bin сохранён тот же интерфейс с меню на английском.'),
        None,'',
        [(t('Translation guide','Как перевести клиент'),tg_guide),('english.py',tg+'/blob/cardputer-adv/tools/english.py')],
        [(t('Keep the chat interface','Как сохранить интерфейс чатов'),
          t('Use your own supported PocketTGPlus.bin with the offline converter. It translates 56 labels in a new copy and keeps both typing layouts. The graphical firmware and its source are not included in the public fork.',
            'Для перевода нужен свой PocketTGPlus.bin поддерживаемой версии. Утилита переводит 56 надписей в новой копии и сохраняет обе раскладки. Готового графического клиента и его исходников в публичном форке нет.'),
          [('PocketTG-ADV',tg_guide)]),
         (t('What is Pager-ADV.bin?','Что такое Pager-ADV.bin?'),
          t('The downloadable binary is a separate text pager based on telegram-pager-cardputer. It previews the last message and accepts reply commands through a Telegram bot. Its /pager.cfg settings apply only to the pager.',
            'В релизе лежит отдельный текстовый пейджер на основе telegram-pager-cardputer. Он показывает последнее сообщение и принимает команды для ответа через бота. Настройки /pager.cfg нужны только пейджеру.'),
          [('Pager.ino',tg+'/blob/cardputer-adv/Pager/Pager.ino'),(t('Upstream pager','Исходный пейджер'),pager)])])
    add('screenshots',t('Screenshots','Скриншоты'),
        t('DeckDuo firmware screenshots | Cardputer ADV setup, games and Remote Play',
          'Скриншоты прошивки DeckDuo для Cardputer ADV — меню, магазин и игры'),
        t('W/S changes the game and its background, A/D switches sections. Try 4 for the store, 7 for videos or 8 for the offline browser demo. Press D then Enter to open the picture, Del to return. M toggles sound.',
          'W/S меняют игру и фон, A/D переключают разделы. Нажми 4 для магазина, 7 для видео или 8 для демо браузера без сети. Нажми D, затем Enter для просмотра картинки, Del для возврата. M управляет звуком.'),
        t('deckduo','home-ru'),t('Launcher','Лаунчер')+' · '+render,
         [(t('View gallery','К галерее'),'#launcher'),
          (t('Download firmware','Скачать прошивку'),current_assets+'DeckDuo.bin')],[])
    return pages


gallery = [
    ('launcher','Game backgrounds','Фоны игр',[
        ('deckduo','GTA San Andreas','GTA San Andreas'),
        ('home-vc','GTA Vice City','GTA Vice City'),
        ('home-brm','Buckshot Roulette','Buckshot Roulette'),
        ('home-frl','FR Legends','FR Legends'),
        ('home-wc','Wheelie Challenge','Wheelie Challenge'),
        ('home-gd','Geometry Dash','Geometry Dash'),
        ('home-postal','POSTAL Plus','POSTAL Plus'),
        ('home-grid','Signal Grid','Signal Grid')]),
    *((f'game-{stem}',title,title,[
        (f'{stem}-home','DeckDuo home screen','На главном экране DeckDuo'),
        (f'{stem}-store','Game Store card','Карточка в магазине')])
      for stem,title in recent_games),
    ('game-pukey','Drunken Goddess Reflux','Drunken Goddess Reflux',[
        ('pukey-deal','First round: choosing a drink','Первый раунд: выбор напитка'),
        ('pukey-side','Exploring the bar','Исследование бара'),
        ('pukey-soul','The blessed soul','Благословенная душа'),
        ('pukey-title','Title screen · ADV 0.3.1','Главное меню · ADV 0.3.1'),
        ('pukey-home','DeckDuo home screen','На главном экране DeckDuo'),
        ('pukey-list','Drunken Goddess Reflux and Side Effects in the store','Drunken Goddess Reflux и Side Effects в магазине')]),
    ('game-sidefx','Side Effects','Side Effects',[
        ('sidefx-rival','Across the table','Соперник за столом'),
        ('sidefx-dispenser','First round: the dispenser','Первый раунд: раздача таблеток'),
        ('sidefx-items','The replicator in the inventory','Репликатор в инвентаре'),
        ('sidefx-terminal','Modifier terminal','Терминал модификаторов'),
        ('sidefx-home','DeckDuo home screen','На главном экране DeckDuo'),
        ('sidefx-store','Side Effects in the store','Side Effects в магазине')]),
    ('game-mcpe','Minecraft PE 3.0','Minecraft PE 3.0',[
        ('mcpe-flight','Flying over the lake','Полёт над озером'),
        ('mcpe-zombie','Zombie in the forest','Зомби в лесу'),
        ('mcpe-torch','Torchlight at night','Свет факела ночью'),
        ('mcpe-craft','Crafting wooden planks','Создание досок'),
        ('mcpe-home','DeckDuo home screen','На главном экране DeckDuo'),
        ('mcpe-store','Minecraft PE in the store','Minecraft PE в магазине')]),
    ('game-commute','Does Not Commute','Does Not Commute',[
        ('commute-bridge','Crossing the bridge','Поездка по мосту'),
        ('commute-brief','The dentist’s morning commute','Утренняя поездка стоматолога'),
        ('commute-future','Driving through the city of the future','Поездка по городу будущего'),
        ('commute-replay','Route replay','Повтор маршрута'),
        ('commute-home','DeckDuo home screen','На главном экране DeckDuo'),
        ('commute-store','Does Not Commute in the store','Does Not Commute в магазине')]),
    ('setup','First run','Первый запуск',[
        ('language','Language selection','Выбор языка'),
        ('clock','Network clock and UTC offset','Сетевое время и часовой пояс'),
        ('manual','Manual clock','Настройка часов вручную'),
        ('wifi','Saved Wi-Fi and offline mode','Сохранённая сеть и автономный режим')]),
    ('store','Game Store','Магазин игр',[
        ('store','Game catalogue · 23 games','Каталог игр на английском · 23 игры'),
        ('store-ru','Russian catalogue · 23 games','Каталог игр на русском · 23 игры'),
        ('install','Signal Grid and its boards','Signal Grid и игровые поля'),
        ('san-andreas','GTA San Andreas','Карточка GTA San Andreas'),
        ('sa-ru','San Andreas data size','Размер данных San Andreas'),
        ('vice','GTA Vice City · VC3D','Карточка GTA Vice City · VC3D'),
        ('roulette','Buckshot Roulette 3D','Карточка Buckshot Roulette 3D'),
        ('store-wc','Wheelie Challenge','Карточка Wheelie Challenge'),
        ('store-frl','FR Legends','Карточка FR Legends'),
        ('store-gd','Geometry Dash','Карточка Geometry Dash'),
        ('store-postal','POSTAL Plus','Карточка POSTAL Plus'),
        ('gallery','Full-screen game preview','Полноэкранный просмотр'),
        ('pair','Pairing with DeckData','Привязка DeckData'),
        ('update-progress','Automatic update with speed and ETA','Автообновление со скоростью и оставшимся временем'),
        ('installed','Installation complete','Установка завершена')]),
    ('apps','Applications · beta 18','Приложения · beta 18',[
         ('telegram','Telegram inbox with test messages','Telegram с тестовыми сообщениями')]),
    ('browser','Wi-Fi browser','Браузер по Wi-Fi',[
        ('web-en','Address bar','Адресная строка'),
        ('web-picture-en','Image preview','Миниатюра на странице'),
        ('web-s','DuckDuckGo Lite search results','Поиск в DuckDuckGo Lite'),
        ('web-d','Reading a page in Russian','Чтение сайта на русском')]),
    ('media','Media','Медиа',[
        ('media','Media browser','Медиаплеер на английском'),
        ('media-ru','Russian file browser','Медиаплеер на русском')]),
    ('remote','Remote Play','Remote Play',[
        ('remote-home','PC tab on the home screen','Вкладка «ПК» в меню'),
        ('remote','PC pairing code','Код подключения к ПК'),
        ('remote-ru','Connection and video settings','Подключение и режим качества')])]


def gallery_html(lang):
    ru = lang == 'ru'
    jump = ['<a href="#video">'+('Геймплей' if ru else 'Gameplay')+'</a>']
    jump.append('<a href="#postal">POSTAL Plus</a>')
    sections = []
    for anchor, en_title, ru_title, entries in gallery:
        title = ru_title if ru else en_title
        jump.append(f'<a href="#{anchor}">{title}</a>')
        shots = []
        for key, en, label in entries:
            if ru and anchor=='launcher':
                key='home-ru' if key=='deckduo' else 'ru-'+key
            if ru and key=='web-en':
                key='web-ru'
            if ru and key=='web-picture-en':
                key='web-picture'
            if ru and key=='store-postal':
                key='store-postal-ru'
            caption = escape(label if ru else en)
            assert (root / f'images/{key}.png').is_file()
            subject = title if anchor.startswith('game-') else 'DeckDuo'
            game = game_bins.get(en if en != 'Buckshot Roulette' else 'Buckshot Roulette 3D') if anchor=='launcher' else None
            count = download_count(lang, 'game', game+'.BIN') if game else ''
            shots.append(f'''<a href="/images/{key}.png" class="tile shot"><img src="/images/{key}.png"
  width="720" height="405" alt="{subject} — {caption}" loading="lazy"><span>{caption}</span>{count}</a>''')
        game = game_bins[en_title] if anchor.startswith('game-') else None
        count = download_count(lang, 'game', game+'.BIN') if game else ''
        sections.append(f'<section class="collection" id="{anchor}"><h2>{title}</h2>{count}<div class="tiles">{"".join(shots)}</div></section>')
    close,prev,nxt = ('Закрыть','Назад','Далее') if ru else ('Close','Previous','Next')
    return '<nav class="jump">' + ''.join(jump)+'</nav>'+films(lang)+''.join(sections)+f'''
<dialog aria-labelledby="caption">
  <button class="close" aria-label="{close}" autofocus>×</button>
  <img alt="">
  <div class="controls"><button aria-label="{prev}">←</button>
  <span id="caption" aria-live="polite"></span><button aria-label="{nxt}">→</button></div>
 </dialog><script src="/gallery.js?v=6"></script>'''


def films(lang):
    ru = lang == 'ru'
    chapters = [('intro','DeckDuo',0),('sa','GTA San Andreas',309),('vc','GTA Vice City',1224),
                ('brm','Buckshot Roulette',1671),('frl','FR Legends',2309),
                ('wheelie','Wheelie Challenge',2709),('gd','Geometry Dash',3007),('grid','Signal Grid',3617)]
    segments, playlist = [], []
    save = 'Скачать фрагмент' if ru else 'Download clip'
    for i,(slug,label,start) in enumerate(chapters):
        end = chapters[i+1][2] if i+1<len(chapters) else 3980
        stamp = f'{start//1800}:{start//30%60:02}'
        segments.append(f'<button data-cue="{start/30:.6f}" style="flex:{end-start}" title="{stamp} · {label}" aria-label="{label}"></button>')
        playlist.append(f'''<div><a href="/video/gameplay.mp4#t={start/30:.6f}" data-cue="{start/30:.6f}"><time>{stamp}</time>{label}</a>
<a href="/video/{slug}.mp4" download="{slug}.mp4" title="{save}" aria-label="{save}: {label}">↓</a></div>''')
    return f'''<section class="collection" id="video">
<h2>{'Лаунчер и семь игр' if ru else 'The launcher and seven games'}</h2>
<div class="cinema"><div>
<video id="gameplay" controls playsinline preload="none" poster="/video/gameplay.webp" src="/video/gameplay.mp4" aria-label="DeckDuo · Gameplay"></video>
<div class="timeline" hidden>{''.join(segments)}</div>
<p>{'Запись на ПК · 2:13 · Нажми на игру, чтобы перейти к ней. Стрелка скачивает отдельный клип.' if ru else 'PC capture · 2:13 · Select a chapter to play it. Use the arrow to download a single clip.'}</p>
</div><div class="chapters">{''.join(playlist)}</div></div>
<details class="launcher-film"><summary>{'Только лаунчер · 0:24 · Без звука' if ru else 'Launcher only · 0:24 · Silent'}</summary>
<video controls playsinline preload="none" poster="/video/launcher.webp" src="/video/launcher.mp4" aria-label="DeckDuo"></video></details>
<div class="actions"><a href="{assets}DeckDuo-Cardputer-Media.zip">{'Скачать 10 роликов для microSD · 9 МБ' if ru else 'Get 10 clips for microSD · 9 MB'}</a>
<a href="{binrepo}/blob/{beta}/Media/{'README.ru.md' if ru else 'README.md'}">{'Подготовить своё видео' if ru else 'Convert your video'}</a></div>
</section>
<section class="collection" id="postal">
<h2>POSTAL Plus · Home</h2>
<div class="cinema"><video controls playsinline preload="none" poster="/video/postal.webp" src="/video/postal.mp4" aria-label="POSTAL Plus · Home"></video>
<div><div class="meta">DeckDuo beta 5 · 0:53</div>
<p>{'Прохождение первого уровня на ПК. Чтобы начать на Cardputer, выбери New Game → POSTAL → Medium → Start. Нажми Enter, чтобы пропустить дневник.' if ru else 'First level captured on PC. On Cardputer, choose New Game → POSTAL → Medium → Start. Press Enter to skip the diary.'}</p>
<p>{'WASD — движение, X — шаг, Пробел — огонь, M — карта, P — пауза.' if ru else 'WASD to move, X to walk, Space to fire, M for the map and P to pause.'}</p>
<div class="actions"><a href="{path('games',lang)}#postal-download">{'Скачать игру' if ru else 'Get the game'}</a>
<a href="/video/postal.mp4" download>{'Скачать видео' if ru else 'Download video'}</a></div></div></div>
</section>'''


def firmware_archive(lang):
    russian = lang == 'ru'
    entries = []
    for rev, notes in sorted(beta_history.items(), reverse=True):
        version = f'0.2.0-beta.{rev}'
        tag = 'v'+version
        filename = f'DeckDuo-{version}.bin'
        if rev in archived_builds:
            folder = f'{binrepo}/releases/download/{archive_tag}/'
            binary, checksum = folder+filename, folder+'SHA256SUMS.txt'
            release_tag = archive_tag
        else:
            folder = f'{binrepo}/releases/download/{tag}/'
            binary, checksum = folder+'DeckDuo.bin', folder+'SHA256SUMS.txt'
            release_tag = tag
        entries.append(f'''<article class="firmware-release" id="{tag}" data-release="{tag}">
 <div class="firmware-release-row"><h3>DeckDuo {version}</h3>
 <div class="firmware-release-links">{download_count(lang, 'firmware', tag)}
 <a href="{binary}">{'Скачать BIN' if russian else 'Download BIN'}</a>
 <a href="{checksum}">SHA-256</a></div></div>
 <details{' open' if version==channel_version else ''}><summary>{'Что изменилось' if russian else 'What changed'}</summary>
 <p class="release-notes">{escape(notes[russian])}</p>
 <p><a href="{binrepo}/releases/tag/{release_tag}">GitHub Release</a></p></details>
</article>''')
    return '\n'.join(entries)


def firmware(lang):
    def t(en,ru):
        return ru if lang=='ru' else en
    heading=t('Before you start','Перед установкой')
    model=t('Look for <strong>K132-Adv</strong> on the device. Plain Cardputer and Cardputer v1.1 use different builds.',
            'Найди на корпусе маркировку <strong>K132-Adv</strong>. Для обычного Cardputer и Cardputer v1.1 этот файл не подходит.')
    fresh=t('If your device only has Bruce, M5Launcher or its original firmware, stop here. A fresh setup needs the matching bootloader and partition layout; this release does not provide a complete first-install image. Copying DeckDuo.bin to the card does not install it.',
            'Если на устройстве только Bruce, M5Launcher или заводская прошивка, дальше не переходи. Для первой установки нужны подходящие загрузчик и таблица разделов; полного образа для чистого устройства в этом релизе нет. Копирование DeckDuo.bin на карту ничего не прошивает.')
    previous=t('If you already have DeckDuo beta 14 or newer in the deckdu slot with the matching Bruce/DeckDuo 8 MiB layout, follow these steps. For older builds, see the instructions for that release.',
               'Если уже стоит DeckDuo beta 14 или новее в разделе deckdu с подходящей разметкой Bruce/DeckDuo на 8 МиБ, следуй шагам ниже. Для более старых сборок смотри инструкцию к их релизу.')
    download=t('Download the USB updater ZIP','Скачать ZIP с USB-обновлятором')
    steps=[
        t(f'<a href="{current_assets}DeckDuo-USBUpdate.zip" data-firmware-download>{download}</a> on Windows. Extract it and open the folder containing <code>USBUpdate.py</code>. Click the Explorer address bar, type <code>powershell</code> and press Enter.',
          f'<a href="{current_assets}DeckDuo-USBUpdate.zip" data-firmware-download>{download}</a> на Windows. Распакуй архив и открой папку с файлом <code>USBUpdate.py</code>. Нажми на адресную строку Проводника, введи <code>powershell</code> и нажми Enter.'),
        t('Connect Cardputer with a USB data cable. Exit Mass Storage, disconnect other removable disks and leave DeckDuo at the home screen.',
          'Подключи Cardputer кабелем USB с передачей данных. Выйди из режима USB-накопителя, отключи другие съёмные диски и оставь DeckDuo в главном меню.'),
        t('Install <a href="https://www.python.org/downloads/windows/">Python 3.12</a> if needed and tick <code>Add python.exe to PATH</code> in its installer. Run the first two commands below one at a time. Find the COM port and serial number next to <code>303A:1001</code>.',
          'Если Python ещё нет, установи <a href="https://www.python.org/downloads/windows/">Python 3.12</a> и отметь <code>Add python.exe to PATH</code> в установщике. Выполни первые две команды ниже по очереди. Найди COM-порт и серийный номер рядом с <code>303A:1001</code>.'),
        t('Replace <code>COMx</code> and <code>XX:XX:XX:XX:XX:XX</code> with your values. Run the command with <code>--status</code> first. If it shows a supported DeckDuo version, run the last command.',
          'Подставь свои значения вместо <code>COMx</code> и <code>XX:XX:XX:XX:XX:XX</code>. Сначала выполни команду с <code>--status</code>. Если она показала поддерживаемую версию DeckDuo, выполни последнюю команду.'),
        t('Wait for <code>Verified</code> and for Cardputer to restart. The updater downloads the signed image, backs up flash and writes only the DeckDuo partition. <code>Up to date</code> means you already have the latest version. Do not disconnect the cable during the update.',
          'Дождись <code>Verified</code> и перезапуска Cardputer. Утилита сама скачивает подписанный образ, делает копию flash и записывает только раздел DeckDuo. <code>Up to date</code> означает, что у тебя уже последняя версия. Не отключай кабель во время обновления.'),
    ]
    note=t('With Wi-Fi, DeckDuo checks for game updates and stages a newer signed firmware on microSD. In beta 18, writing firmware into internal flash still uses the USB updater.',
           'При запуске с Wi-Fi DeckDuo проверяет обновления игр и скачивает новую подписанную прошивку на microSD. В beta 18 для записи во внутреннюю память всё ещё нужен USB-обновлятор.')
    history=t('Firmware archive and changelog','Архив прошивок и список изменений')
    archive_help=t('Choose a version to download its BIN. The regular USB updater installs the current release; downloading an older BIN does not downgrade your device.',
                   'Выбери нужную версию и нажми «Скачать BIN». Обычный USB-обновлятор ставит актуальную прошивку; скачивание старого BIN само по себе не откатывает устройство.')
    return f'''<section class="collection firmware-guide" id="update">
 <h2>{heading}</h2><p>{model}</p>
 <p><strong>{t("DeckDuo is not installed yet.","DeckDuo ещё не установлена.")}</strong> {fresh}</p>
 <p><strong>{t("DeckDuo is already installed.","DeckDuo уже установлена.")}</strong> {previous}</p>
 <ol>{''.join(f'<li>{step}</li>' for step in steps)}</ol>
 <pre><code>python -m pip install "esptool==4.14.0" cryptography pyserial
python -m serial.tools.list_ports -v
python USBUpdate.py --port COMx --serial XX:XX:XX:XX:XX:XX --status
python USBUpdate.py --port COMx --serial XX:XX:XX:XX:XX:XX</code></pre>
 <p>{note} <a href="{binrepo}/tree/main/USBUpdate">{t("Full updater instructions","Полная инструкция к обновлятору")}</a>.</p>
</section>
<section class="collection firmware-guide" id="changelog">
 <h2>{history}</h2>
 <p>{archive_help}</p>
 <p>{t('Counts come from GitHub Releases and cover firmware BIN files. Downloads made from the old direct links are not included.',
      'Счётчики показывают загрузки BIN с GitHub Releases. Скачивания по старым прямым ссылкам в статистику не входят.')}</p>
 <div id="firmware-releases">{firmware_archive(lang)}</div>
 <p><a href="{binrepo}/releases">{t('All releases on GitHub','Все релизы на GitHub')}</a></p>
</section>'''


def downloads(lang):
    ru = lang == 'ru'
    title = 'Файлы для microSD' if ru else 'Downloads for microSD'
    help_text = ('Для установки с ресурсами открой магазин на Cardputer. Вручную распакуй ZIP в корень FAT32 или положи BIN в /Firmware и добавь данные в указанную папку.' if ru else
                 'Use the on-device store to install games with their data. For manual installation, extract the ZIP at the FAT32 root or put each BIN in /Firmware and its data in the folder shown.')
    complete = 'Игра и 32 поля' if ru else 'Game and 32 boards'
    data = 'Данные:' if ru else 'Data:'
    grab = 'Скачать' if ru else 'Download'
    bundles = {'GRID': ('Signal-Grid.zip', complete),
               'WC-RAM': ('Wheelie-Challenge.zip', 'Игра и WC169.PAK' if ru else 'Game and WC169.PAK'),
               'FRL-RAM': ('FR-Legends.zip', 'Игра и FRL217.PAK' if ru else 'Game and FRL217.PAK'),
               'GD-RAM': ('Geometry-Dash.zip', 'Игра и данные без музыки' if ru else 'Game and data, no music'),
               'POSTAL': ('POSTAL-Plus.zip', 'При обновлении пропусти Games/P1/GAME.SAV.' if ru else 'Skip Games/P1/GAME.SAV when updating.')}
    folders = {'SA-STATE': 'SA2', 'VC3D': 'VC', 'BRM-RAM': 'B3'}
    explanation = ('Счётчики показывают загрузки игровых BIN с GitHub Releases. Загрузки ZIP и установки через магазин на Cardputer не учитываются.'
                   if ru else 'Counts cover game BIN downloads from GitHub Releases. ZIP downloads and on-device store installs are not counted.')
    html = f'<section class="collection" id="downloads"><h2>{title}</h2><p>{help_text}</p><p>{explanation}</p><ul>'
    for name, game in game_bins.items():
        file = game+'.BIN'
        hint = data+' /Games/'+folders[game] if game in folders else ('Ресурсы через магазин' if ru else 'Get the resources from the store')
        zip_link = ''
        if game in bundles:
            bundle, hint = bundles[game]
            zip_link = f'<a href="/downloads/{bundle}" download aria-label="{grab} {bundle}">ZIP</a>'
        anchor = 'postal-download' if game=='POSTAL' else 'download-'+game.lower()
        html += f'''<li id="{anchor}"><div><strong>{escape(name)}</strong>
 {download_count(lang, 'game', file)}</div><span class="download-hint">{hint}</span>
 <div class="game-download-links"><a href="{game_release+file}" aria-label="{grab} {file}">{file}</a>{zip_link}</div></li>'''
    return html + '</ul></section>'


def preview_keys(lang):
    rows=[['Esc',*'1234567890','-','+','Del'],
          [None,None,'W',None,'R'],[None,None,'A','S','D']+[None]*6+['W',None,'Enter'],
          [None]*9+['M','A','S','D','Space']]
    name = 'Клавиатура Cardputer' if lang=='ru' else 'Cardputer keyboard'
    keys=''.join(f'<button type="button" data-key="{key}" aria-label="{key}" title="{key}" style="grid-area:{i+1}/{j+1}"></button>'
                 for i,row in enumerate(rows) for j,key in enumerate(row) if key)
    return f'<div class="keys" role="group" aria-label="{name}" hidden>{keys}</div>'


def compatibility(t):
    labels = [t('Model','Модель'), t('Chip','Чип'), t('Screen','Экран'), 'PSRAM', t('Status','Статус')]
    columns = ''.join(f'<th scope="col">{text}</th>' for text in labels)
    rows = []
    for model,sku,slug in [('Cardputer ADV','K132-Adv','Cardputer-Adv'),
                           ('Cardputer v1.1','K132-V11','Cardputer%20v1.1'),
                           ('Cardputer','K132','Cardputer')]:
        target = sku == 'K132-Adv'
        status = t('Beta 9 · PC tests passed','Beta 9 · проверено на ПК') if target else t('No compatible build','Нет совместимой сборки')
        cells = ''.join(f'<td data-label="{label}">{value}</td>' for label,value in
                        zip(labels[1:], ['ESP32-S3FN8', '240 × 135', t('No','Нет'), status]))
        rows.append(f'<tr><th scope="row"><a href="https://docs.m5stack.com/en/core/{slug}">{model}</a><code>{sku}</code></th>{cells}</tr>')
    return f'''<section class="collection" id="compatibility">
<h2 id="models">{t('Device compatibility','Совместимость устройств')}</h2>
<table aria-labelledby="models"><thead><tr>{columns}</tr></thead><tbody>{''.join(rows)}</tbody></table>
<p>{t('On PC we tested the menus, store, browser and media decoding. Boot, keyboard, audio, Wi-Fi and game launch still need testing on the ADV.',
      'На ПК проверены меню, магазин, браузер и декодирование медиа. На ADV ещё предстоит проверить загрузку, клавиатуру, звук, Wi-Fi и запуск игр.')}</p>
<p>{t('The offline beta 9 check compares the release file and a full 8 MiB backup. Enter the model yourself. The tool does not detect or flash the device.',
      'Для локальной проверки beta 9 нужны файл релиза и полная копия flash на 8 МиБ. Модель укажи вручную. Утилита не определяет плату и ничего не записывает.')}
<a href="{binrepo}/blob/main/check_update.py">check_update.py</a></p>
</section>
<h2 id="porting">{t('Porting DeckDuo to another board','Перенос DeckDuo на другую плату')}</h2>'''


def render(slug, lang, page, pages):
    def t(en, ru):
        return ru if lang == 'ru' else en

    def link(label, href, attrs=''):
        return f'<a href="{escape(href)}"{attrs}>{escape(label)}</a>'

    def links(items):
        return ' · '.join(link(*item) for item in items)

    here = path(slug, lang)
    url = site + here
    title = escape(page['title'])
    lead = escape(page['lead'])
    image = page['image']
    label = escape(page['caption'])
    name = escape(page['name'])
    author_data = {'@type':'Person', 'name':author, 'url':github}
    structured = {'@context':'https://schema.org', '@type':'WebPage', 'url':url,
                  'name':page['title'], 'description':page['lead'], 'inLanguage':lang,
                  'author':author_data, 'isPartOf':{'@type':'WebSite','url':site+'/', 'name':'DeckDuo'}}
    if page['repo']:
        entity = {'@type':'SoftwareSourceCode','name':page['name'], 'codeRepository':page['repo']}
        if page['base']:
            entity['isBasedOn'] = page['base']
        structured['mainEntity'] = entity
    elif not slug:
        structured['mainEntity'] = {'@type':'SoftwareApplication','name':'DeckDuo',
                                    'applicationCategory':'GameApplication','operatingSystem':'ESP-IDF',
                                    'hardwareRequirements':'M5Stack Cardputer ADV (ESP32-S3)',
                                     'softwareVersion':channel_version,
                                     'downloadUrl':f'https://raw.githubusercontent.com/{author}/Cardputer-Ports/main/store/v2/apps/deckdu.bin',
                                    'author':author_data, 'url':url, 'description':page['lead']}
    if image:
        assert (root / f'images/{image}.png').is_file()
        structured['image'] = site+'/images/'+image+'.png'
        shot = f'<img src="/images/{image}.png" width="720" height="405" alt="{name} — {label}">'
        display = f'<figure><div class="screen">{shot}</div><figcaption>{label}</figcaption></figure>'
        if slug in ('','screenshots'):
            zoom = t('Enlarge screen','Увеличить экран')
            pad = ''.join(f'<button type="button" data-key="{key}" aria-label="{key}">{text}</button>'
                          for key,text in [('Esc','Esc'),('A','←'),('W','↑'),('S','↓'),('D','→'),('Enter','Enter'),('Space',t('Space','Пробел')),('7',t('7 Media','7 Медиа')),('M',t('M Mute','M Звук'))])
            canvas = '<canvas width="240" height="135" aria-hidden="true" hidden></canvas>'
            display = f'''<figure class="preview" id="demo">
 {download_count(lang, 'total')}
 <div class="handheld">
<img src="/images/cardputer-adv.webp" class="case" alt="M5Stack Cardputer ADV" width="856" height="550" fetchpriority="high">
<a class="lcd" href="/images/{image}.png" aria-label="{zoom}">{shot}{canvas}</a>
{preview_keys(lang)}
</div>
<figcaption>
<div class="stepper" hidden>
<button type="button" data-key="W" aria-label="{t('Up','Вверх')}">↑</button>
<span aria-live="polite"><strong>GTA San Andreas</strong></span>
<button type="button" data-key="S" aria-label="{t('Down','Вниз')}">↓</button>
<button type="button" class="zoom" aria-label="{zoom}" title="{zoom}"><svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8V3h5m4 0h5v5m0 4v5h-5m-4 0H3v-5"/></svg></button>
</div>
<span class="hint" hidden>{t('Try W / S on the photo or keyboard · Tap the screen to enlarge','Нажми W / S на фото или клавиатуре · Коснись экрана для увеличения')}</span>
<span class="fallback">{label}</span>
</figcaption>
<dialog aria-label="{zoom}" id="viewer">
<button class="close" aria-label="{t('Close','Закрыть')}">×</button>
<div tabindex="-1" autofocus class="viewport">{canvas}</div>
<div class="pad">{pad}</div>
<p aria-live="polite"></p>
</dialog></figure>'''
            structured['image'] = site+'/images/deckduo-'+lang+'.jpg'
        social = f'<meta property="og:image" content="{structured["image"]}">'
    else:
        display = ''
        social = ''
    alternates = '\n'.join(f'<link rel="alternate" hreflang="{code}" href="{site+path(slug,code)}">'
                           for code in (*languages,'x-default'))
    nav = ''.join(link(t('Games','Игры') if k=='games' else p['name'],path(k,lang),' aria-current="page"' if k==slug else '')
                  for k,p in pages.items() if k)
    other = t('ru','en')
    switch = link(t('Русский','English'),path(slug,other),f' class="lang" lang="{other}" hreflang="{other}"')
    actions = ''.join(link(*item,' data-firmware-download' if item[1]==current_assets+'DeckDuo.bin' else '')
                      for item in page['actions'])
    if slug in ('','games'):
        actions += link(t('Watch gameplay','Смотреть геймплей'),path('screenshots',lang)+'#video',' class="watch"')
    sections = ''.join(f'<article><h2>{escape(h)}</h2><p>{escape(body)}</p><p>{links(refs)}</p></article>\n'
                       for h,body,refs in page['sections'])
    tiles = ''
    for game,shot,caption,href in page['cards']:
        assert (root / f'images/{shot}.png').is_file()
        count = download_count(lang, 'game', game_bins[game]+'.BIN') if game in game_bins else ''
        tiles += f'''<a class="tile" href="{escape(href)}"><img src="/images/{shot}.png" width="720" height="405"
        alt="{escape(game)} — {escape(caption)}" loading="lazy"><div><small>{escape(caption)}</small><h3>{escape(game)}</h3>{count}</div></a>'''
    if tiles:
        heading = (t('Game ports','Порты игр') if slug=='games' else
                   t('Screenshots','Скриншоты') if slug else t('Explore DeckDuo','Возможности DeckDuo'))
        tiles = f'<section class="collection"><h2>{heading}</h2><div class="tiles">{tiles}</div></section>'
    version=beta[1:].replace('-beta.', ' beta ')
    kicker = (f'<div class="meta">{t("Interactive demo","Интерактивное демо")} · {version}</div>' if slug=='screenshots'
              else '' if slug else f'<div class="meta" data-firmware-version>Cardputer ADV · {channel_version.replace("-beta.", " beta ")}</div>')
    credit = '' if slug not in ('','screenshots') else link(t('Device photo: M5Stack · interactive demo','Фото: M5Stack · интерактивное демо'),'https://docs.m5stack.com/en/core/Cardputer-Adv')
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#111417">
<title>{title}</title>
<meta name="description" content="{lead}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{url}">
{alternates}
<link rel="icon" href="/mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="/style.css?v=11">
<script src="/deck.js?v={15 if slug in ('','screenshots') else 13}" defer></script>
{('<script src="/firmware.js?v=3" defer></script>' if slug in ('','firmware','screenshots','games') else '')}
{('<script src="/films.js?v=2" defer></script>' if slug=='screenshots' else '')}
<meta property="og:title" content="{title}">
<meta property="og:description" content="{lead}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="DeckDuo">
<meta property="og:type" content="website">
<meta property="og:locale" content="{t('en_US','ru_RU')}">
{social}
<script type="application/ld+json">{json.dumps(structured,ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#content">{t('Skip to content','К содержимому')}</a>
<header>
<a href="{path('',lang)}" class="brand"><img src="/mark.svg" alt="" width="34" height="34">DeckDuo</a>
<nav id="primary">{nav}</nav>{switch}
<button id="menu" hidden aria-controls="primary" aria-expanded="false">{t('Menu','Меню')}</button>
</header>
<main id="content">
<section class="hero{' home' if not slug else ' showcase' if slug=='screenshots' else '' if image else ' text-only'}">
<div>{kicker}<h1>{name}</h1><p>{lead}</p>
<div class="actions">{actions}</div></div>
{display}
</section>
{downloads(lang) if slug=='games' else ''}
{firmware(lang) if slug=='firmware' else ''}
{compatibility(t) if slug=='devices' else ''}
{tiles}
{gallery_html(lang) if slug=='screenshots' else '<section class="body">'+sections+'</section>' if sections else ''}
</main>
<footer>{link('@'+author,github)} {link('Cardputer-Ports',readme_url(lang))} {link('GitHub Issues',binrepo+'/issues')}
 {link('reVC-ADV',fork)} {link('PocketTG-ADV',tg)} {credit} {link(t('Sitemap','Карта сайта'),'/sitemap.xml')}
 {visit_counter(lang)}</footer>
</body>
</html>
'''


def readme_url(lang):
    return ports + ('/blob/main/README.ru.md' if lang == 'ru' else '')


if __name__ == '__main__':
    sitemap = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for lang in languages:
        pages = content(lang)
        for slug, page in pages.items():
            folder = root / path(slug,lang).strip('/')
            folder.mkdir(parents=True,exist_ok=True)
            (folder/'index.html').write_text(render(slug,lang,page,pages),'utf8',newline='\n')
            ET.SubElement(ET.SubElement(sitemap,'url'),'loc').text = site+path(slug,lang)
    ET.indent(sitemap)
    with (root/'sitemap.xml').open('w', encoding='utf-8', newline='\n') as stream:
        ET.ElementTree(sitemap).write(stream,encoding='unicode',xml_declaration=True)
    print(len(sitemap),'pages')
