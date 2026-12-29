"""Render the complete site, including both language variants, without JavaScript."""
from html import escape
from pathlib import Path
import json
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parent / 'docs'
author = 'sanekaleskandrov'
site = f'https://{author}.github.io'
github = f'https://github.com/{author}'
ports, binrepo, vc, fork, tg = [github + '/' + name for name in
    ('Cardputer-Ports', 'BinDeck', 'Vice-City-Cardputer-ADV', 'reVC-ADV', 'PocketTG-ADV')]
upstream = 'https://github.com/Velipetroll/GTA_VC_POTATO_EDITION_-reVC-'
pager = 'https://github.com/pxn00/telegram-pager-cardputer'
languages = ('en', 'ru')


def path(slug, lang):
    return ('/ru/' if lang == 'ru' else '/') + (slug + '/' if slug else '')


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
    pages = {}

    def add(slug, name, title, lead, image, caption, actions, sections, cards=(), repo=None, base=None):
        pages[slug] = dict(name=name, title=title, lead=lead, image=image, caption=caption,
                           actions=actions, sections=sections, cards=cards, repo=repo, base=base)

    add('', 'DeckDuo',
        t('DeckDuo firmware for M5Stack Cardputer ADV | Games & launcher',
          'DeckDuo — игровая прошивка для M5Stack Cardputer ADV'),
        t('An experimental gaming firmware for M5Stack Cardputer ADV. Launch games from microSD, download them over Wi-Fi or play a Windows game with the handheld keyboard.',
          'Тестовая игровая прошивка для M5Stack Cardputer ADV. Запускай игры с microSD, скачивай их по Wi-Fi или управляй игрой на ПК с клавиатуры Cardputer.'),
        t('deckduo','home-ru'), t('DeckDuo home screen','Главное меню DeckDuo')+' · '+render,
        [(t('Download games','Скачать игры'),path('games',lang)+'#downloads'),(t('View screenshots','Скриншоты'),path('screenshots',lang))],
        [(t('What can I download today?','Что уже можно скачать?'),
          t('The standalone BinDeck v0.1.0 launcher and the HELLO demo are available on GitHub. The full DeckDuo firmware with network features is a development build. The BinDeck download runs in RAM and does not install DeckDuo.',
            'На GitHub опубликованы отдельный лаунчер BinDeck v0.1.0 и демо HELLO. Полная прошивка DeckDuo с сетевыми функциями пока в разработке. Файл BinDeck работает в оперативной памяти и не устанавливает DeckDuo.'),
          [(t('BinDeck downloads','Файлы BinDeck'),binrepo+'/releases/latest'),(t('Setup screenshots','Снимки настройки'),path('screenshots',lang)+'#setup')]),
         (t('Which device does it run on?','Для какого устройства сделана прошивка?'),
          t('The target is the Cardputer ADV (K132-Adv) with an ESP32-S3, a 240 × 135 display and no PSRAM. The launcher checks the RAM image before running it. Larger game files stay on a FAT32 microSD.',
            'Целевая плата — Cardputer ADV (K132-Adv) с ESP32-S3 и экраном 240 × 135, без PSRAM. Лаунчер проверяет образ перед запуском. Большие файлы игр остаются на карте microSD с FAT32.'),
          [(t('How RAM ports work','Как устроены RAM-порты'),binrepo+'/blob/main/'+t('PORTING.md','PORTING.ru.md'))]),
         (t('Home screen shortcuts','Клавиши главного меню'),
          t('Press 1 for the game library, 2 for Geometry Dash, 3 for Wi-Fi, 4 for the store and 5 for language and time. Press 6 for Remote Play. Use A/D to switch tabs and Enter to open one.',
            '1 — библиотека игр, 2 — Geometry Dash, 3 — Wi-Fi, 4 — магазин, 5 — язык и время, 6 — Remote Play. Переключай вкладки клавишами A/D и открывай их через Enter.'),
          [(t('Store instructions','Инструкция к магазину'),store)]),
         (t('Where are the forks?','Где найти форки?'),
          t('The reVC-ADV fork preserves the history of the Vice City port. PocketTG-ADV contains an English translation tool for the graphical PocketTGPlus client and a separate Telegram text pager.',
            'Форк reVC-ADV сохраняет историю порта Vice City. В PocketTG-ADV есть утилита для перевода графического клиента PocketTGPlus на английский и отдельный текстовый Telegram-пейджер.'),
          [('reVC-ADV',fork),('PocketTG-ADV',tg)])],
        [('GTA Vice City','vice-city',device,path('vice-city',lang)),
         (t('Game Store','Магазин игр'),t('store','store-ru'),render,path('games',lang)),
         ('Remote Play',t('remote','remote-ru'),render,path('remote-play',lang))])

    add('games', t('Game Store','Магазин игр'),
        t('Games for M5Stack Cardputer ADV | DeckDuo Game Store',
          'Игры для M5Stack Cardputer ADV — магазин DeckDuo'),
        t('Press 4 in DeckDuo to open the store. Select a game with W/S and press Enter twice. GitHub is the default source. Signal Grid includes all 32 boards.',
          'Нажми 4 в DeckDuo, выбери игру клавишами W/S и дважды нажми Enter. По умолчанию магазин скачивает файлы с GitHub. Все 32 поля Signal Grid входят в комплект.'),
        t('store','store-ru'), t('Game catalogue','Каталог игр')+' · '+render,
        [(t('Download games','Скачать игры'),'#downloads'),(t('Installation guide','Как установить'),store)],
        [(t('Which games are in the store?','Какие игры есть в магазине?'),
          t('The DECK2 catalogue lists Signal Grid, GTA San Andreas (SA-STATE), GTA Vice City (VC3D) and Buckshot Roulette 3D (BRM). The other ports below use their own build or launch instructions.',
            'В каталоге DECK2 есть Signal Grid, GTA San Andreas (SA-STATE), GTA Vice City (VC3D) и Buckshot Roulette 3D (BRM). Для остальных портов ниже даны отдельные инструкции по сборке или запуску.'),
          [(t('Live catalogue','Текущий каталог'),ports+'/blob/main/store/v2/index.txt'),('Signal Grid',ports+'/blob/main/store/grid.c')]),
         (t('Where do the textures come from?','Откуда берутся текстуры?'),
          t('Press A in the list for GitHub only: no PC is contacted. The store checks files on microSD, then the shared sources.txt on GitHub. There are no public data packs for both GTA ports or Buckshot Roulette 3D yet: keep your own data on the card or upload it to your GitHub repository with store/mirror.py. Press D to allow DeckData over the LAN instead.',
            'Нажми A в списке для загрузки только с GitHub: ПК не нужен. Магазин проверит файлы на microSD, затем общий список sources.txt на GitHub. Публичных комплектов для обеих GTA и Buckshot Roulette 3D пока нет: храни свои данные на карте или загрузи их в свой репозиторий GitHub через store/mirror.py. Клавиша D вместо этого разрешает DeckData по локальной сети.'),
          [(t('GitHub data source','Свой источник на GitHub'),ports+'/blob/main/store/'+t('GITHUB.md','GITHUB.ru.md')),(t('Publish your game','Опубликовать игру'),ports+'/blob/main/store/'+t('COMMUNITY.md','COMMUNITY.ru.md'))])],
        [('GTA Vice City','vice-city',device,path('vice-city',lang)),
         ('GTA San Andreas','san-andreas-game',render,readme(ports,'SA-State/')),
         ('Buckshot Roulette 3D','roulette-game',render,readme(ports,'BR3D-ADV/')),
         ('Geometry Dash','geometry-dash',render,readme(ports,'GD-ADV-project/')),
         ('FR Legends','fr-legends',device,readme(ports,'FRL-ADV-V7/FRL-ADV/')),
         ('Wheelie Challenge','wheelie',device,readme(ports,'Wheelie-ADV/'))],repo=ports)

    add('bindeck','BinDeck',
        t('BinDeck RAM launcher for M5Stack Cardputer ADV | ESP32-S3',
          'BinDeck — запуск игр с microSD на M5Stack Cardputer ADV'),
        t('Press 1 in DeckDuo to browse games by icon and launch them from microSD. The standalone BinDeck v0.1.0 download uses a text list and works offline.',
          'Нажми 1 в DeckDuo, чтобы открыть библиотеку с иконками и запустить игру с microSD. Отдельная версия BinDeck v0.1.0 работает без сети и показывает текстовый список.'),
        'deck-library', t('BinDeck in DeckDuo','BinDeck в DeckDuo')+' · '+render,
        [(t('Download offline v0.1.0','Скачать офлайн-версию v0.1.0'),binrepo+'/releases/tag/v0.1.0'),(source,binrepo)],
        [(t('Try the HELLO demo','Как запустить HELLO'),
          t('Copy BD-EN.bin and HELLO.bin to /Firmware on your card. Eject the card, leave USB storage mode and open BD-EN.bin from your existing RAM launcher. Select HELLO.bin with W/S and press Enter twice.',
            'Скопируй BD-EN.bin и HELLO.bin в /Firmware на карте. Безопасно извлеки карту, выйди из режима USB-накопителя и открой BD-EN.bin через уже установленный RAM-лаунчер. Выбери HELLO.bin клавишами W/S и дважды нажми Enter.'),
          [(t('All launch methods','Все способы запуска'),readme(binrepo))]),
         (t('What can BinDeck run?','Какие файлы подходят?'),
          t('The offline launcher checks image segments, entry point and SHA-256. A flash firmware image cannot be launched as a RAM app. DeckDuo adds the Wi-Fi store and Remote Play to its own main menu.',
            'Офлайн-лаунчер проверяет сегменты образа, точку входа и SHA-256. Обычная прошивка для flash не запустится как RAM-приложение. Магазин Wi-Fi и Remote Play находятся в главном меню DeckDuo.'),
          [(t('Porting tutorial','Как перенести игру'),binrepo+'/blob/main/'+t('PORTING.md','PORTING.ru.md'))])],
        [(t('Launch dialog','Подтверждение запуска'),'deck-launch',render,'/images/deck-launch.png'),
         (t('Image verification','Проверка образа'),'deck-verify',render,'/images/deck-verify.png'),
         (t('Main menu','Главное меню'),t('deckduo','home-ru'),render,path('screenshots',lang))],repo=binrepo)

    add('vice-city','GTA Vice City',
        t('GTA Vice City on M5Stack Cardputer ADV | VC3D and reVC-ADV',
          'GTA Vice City на M5Stack Cardputer ADV — VC3D и форк reVC-ADV'),
        t('VC3D is a playable adaptation of GTA Vice City for the ESP32-S3 on M5Stack Cardputer ADV. A software renderer draws the streets, vehicles and pedestrians while the game reads data from microSD.',
          'VC3D — игровая адаптация GTA Vice City для M5Stack Cardputer ADV на ESP32-S3. Город, машины и пешеходы рисуются программно, а данные подгружаются с microSD.'),
        'vice-city','Washington Beach · '+device,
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
        [(t('Police and traffic','Полиция и движение'),'police',device,'/images/police.png'),
         ('PCJ-600','motorcycle',device,'/images/motorcycle.png'),
         (t('VC3D installation','Установка VC3D'),'vice',render,path('screenshots',lang)+'#store')],repo=vc,base=fork)

    add('remote-play','Remote Play',
        t('Stream PC games to Cardputer ADV | DeckDuo Remote Play for Windows',
          'Трансляция игр с ПК на Cardputer ADV — DeckDuo Remote Play'),
        t('Remote Play streams the primary Windows display to a Cardputer ADV over your home network. The PC runs the game and receives key presses from the handheld.',
          'Remote Play передаёт изображение с основного монитора Windows на Cardputer ADV по домашней сети. Игра выполняется на ПК, а нажатия приходят с клавиатуры Cardputer.'),
        t('remote','remote-ru'), 'Remote Play · '+render,
        [(t('Windows setup','Настройка Windows'),remote),('RemotePlay.py',binrepo+'/blob/main/RemotePlay/RemotePlay.py')],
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
        t('Explore the new DeckDuo interface for M5Stack Cardputer ADV. These frames come from the desktop firmware renderer at 240 × 135, enlarged 3×. Network names, times and pairing digits are examples.',
          'Новый интерфейс DeckDuo для M5Stack Cardputer ADV. Кадры получены на ПК из рендера прошивки в разрешении 240 × 135 и увеличены втрое. Настройки сети, время и коды подключения на снимках демонстрационные.'),
        'remote-home',t('Remote Play tab','Вкладка Remote Play')+' · '+render,
        [(t('View gallery','К галерее'),'#setup'),(t('Device captures ↗','Кадры с платы ↗'),vc+'/blob/main/'+t('GALLERY.md','GALLERY.ru.md'))],[])
    return pages


gallery = [
    ('setup','First run','Первый запуск',[
        ('language','Language selection','Выбор языка'),
        ('clock','Network clock and UTC offset','Сетевое время и часовой пояс'),
        ('manual','Manual clock','Настройка часов вручную'),
        ('wifi','Saved Wi-Fi and offline mode','Сохранённая сеть и автономный режим'),
        ('home-ru','Russian home screen','Главное меню на русском'),
        ('deckduo','English home screen','Главное меню на английском')]),
    ('store','BinDeck and Game Store','BinDeck и магазин игр',[
        ('deck-library','RAM game library','Библиотека RAM-игр'),
        ('store','Game catalogue','Каталог игр на английском'),
        ('store-ru','Russian catalogue','Каталог игр на русском'),
        ('install','Signal Grid and its boards','Signal Grid и игровые поля'),
        ('san-andreas','GTA San Andreas','Карточка GTA San Andreas'),
        ('sa-ru','San Andreas data size','Размер данных San Andreas'),
        ('vice','GTA Vice City · VC3D','Карточка GTA Vice City · VC3D'),
        ('roulette','Buckshot Roulette 3D','Карточка Buckshot Roulette 3D'),
        ('gallery','Full-screen game preview','Полноэкранный просмотр'),
        ('pair','Pairing with DeckData','Привязка DeckData'),
        ('downloading','Receiving and verifying files','Загрузка и проверка файлов'),
        ('installed','Installation complete','Установка завершена')]),
    ('online','Geometry Dash Online','Geometry Dash Online',[
        ('gd-gd-ru','Game settings','Настройки игры'),
        ('gd-search-ru','Quick search','Быстрый поиск'),
        ('gd-name','Search by name','Поиск по названию'),
        ('gd-results','Online results','Результаты поиска'),
        ('gd-added','Saved level','Сохранённый уровень'),
        ('gd-newplay','Playing a downloaded level','Запуск скачанного уровня'),
        ('gd-news','News feed','Лента новостей')]),
    ('remote','Remote Play','Remote Play',[
        ('remote-home','PC tab on the home screen','Вкладка «ПК» в меню'),
        ('remote','PC pairing code','Код подключения к ПК'),
        ('remote-ru','Connection and video settings','Подключение и режим качества')])]


def gallery_html(lang):
    ru = lang == 'ru'
    jump = []
    sections = []
    for anchor, en_title, ru_title, entries in gallery:
        title = ru_title if ru else en_title
        jump.append(f'<a href="#{anchor}">{title}</a>')
        shots = []
        for key, en, label in entries:
            caption = escape(label if ru else en)
            assert (root / f'images/{key}.png').is_file()
            shots.append(f'''<a href="/images/{key}.png" class="tile shot"><img src="/images/{key}.png"
 width="720" height="405" alt="DeckDuo — {caption}" loading="lazy"><span>{caption}</span></a>''')
        sections.append(f'<section class="collection" id="{anchor}"><h2>{title}</h2><div class="tiles">{"".join(shots)}</div></section>')
    close,prev,nxt = ('Закрыть','Назад','Далее') if ru else ('Close','Previous','Next')
    return '<nav class="jump">'+' · '.join(jump)+'</nav>'+''.join(sections)+f'''
<dialog aria-labelledby="caption">
  <button class="close" aria-label="{close}" autofocus>×</button>
  <img alt="">
  <div class="controls"><button aria-label="{prev}">←</button>
  <span id="caption" aria-live="polite"></span><button aria-label="{nxt}">→</button></div>
</dialog><script src="/gallery.js"></script>'''


def downloads(lang):
    ru = lang == 'ru'
    title = 'Файлы для microSD' if ru else 'Downloads for microSD'
    help_text = ('Распакуй ZIP в корень карты FAT32. Отдельные BIN положи в /Firmware. Для них нужны свои игровые данные в указанных папках.' if ru else
                 'Extract the ZIP to the root of a FAT32 card. Put individual BIN files in /Firmware and your own game data in the folders shown.')
    complete = 'Игра и 32 поля' if ru else 'Game and 32 boards'
    data = 'Свои данные' if ru else 'Own data'
    grab = 'Скачать' if ru else 'Download'
    rows = [('Signal Grid', 'Signal-Grid.zip', complete),
            ('GTA San Andreas', 'SA-STATE.BIN', data+' /Games/SA2'),
            ('GTA Vice City', 'VC3D.BIN', data+' /Games/VC'),
            ('Buckshot Roulette 3D', 'BRM-RAM.BIN', data+' /Games/B3')]
    html = f'<section class="collection" id="downloads"><h2>{title}</h2><p>{help_text}</p><ul>'
    for name,file,hint in rows:
        href = ('/downloads/'+file if file.endswith('.zip') else
                f'https://raw.githubusercontent.com/{author}/Cardputer-Ports/main/store/v2/{file}')
        html += f'''<li><strong>{name}</strong><span>{hint}</span>
<a href="{href}" download="{file}" aria-label="{grab} {file}"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16" stroke="currentColor" fill="none" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M8 1v9M4 6l4 4 4-4M2 11v3h12v-3"/></svg>{file}</a></li>'''
    return html + '</ul></section>'


def preview_keys(lang, home):
    ru = lang == 'ru'
    keys = [(home,'Меню' if ru else 'Home'),('deck-library','BinDeck'),
            ('gd-search-ru' if ru else 'gd-name','Geometry Dash'),('wifi','Wi-Fi'),
            ('store-ru' if ru else 'store','Магазин' if ru else 'Store'),
            ('language','Язык' if ru else 'Language'),('remote-ru' if ru else 'remote','Remote Play')]
    name = 'Выбрать экран прошивки' if ru else 'Choose firmware screen'
    buttons = ''
    for i,(src,caption) in enumerate(keys):
        assert (root / f'images/{src}.png').is_file()
        key = str(i) if i else ('Меню' if ru else 'Home')
        buttons += f'<button type="button" data-shot="{src}" aria-label="{key} {caption}" title="{caption}" aria-pressed="{str(not i).lower()}">{key}</button>'
    return f'<div class="keys" role="group" aria-label="{name}" hidden>{buttons}</div>'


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
                                    'author':author_data, 'url':url, 'description':page['lead']}
    if image:
        assert (root / f'images/{image}.png').is_file()
        structured['image'] = site+'/images/'+image+'.png'
        keys = '' if slug else preview_keys(lang, image)
        display = f'<figure><div class="screen"><img src="/images/{image}.png" width="720" height="405" alt="{name} — {label}">{keys}</div><figcaption aria-live="polite">{label}</figcaption></figure>'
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
    actions = ''.join(link(*item) for item in page['actions'])
    sections = ''.join(f'<article><h2>{escape(h)}</h2><p>{escape(body)}</p><p>{links(refs)}</p></article>\n'
                       for h,body,refs in page['sections'])
    tiles = ''
    for game,shot,caption,href in page['cards']:
        assert (root / f'images/{shot}.png').is_file()
        tiles += f'''<a class="tile" href="{escape(href)}"><img src="/images/{shot}.png" width="720" height="405"
        alt="{escape(game)} — {escape(caption)}" loading="lazy"><div><small>{escape(caption)}</small><h3>{escape(game)}</h3></div></a>'''
    if tiles:
        heading = (t('Game ports','Порты игр') if slug=='games' else
                   t('Screenshots','Скриншоты') if slug else t('Explore DeckDuo','Возможности DeckDuo'))
        tiles = f'<section class="collection"><h2>{heading}</h2><div class="tiles">{tiles}</div></section>'
    kicker = '' if slug else '<div class="meta">M5Stack Cardputer ADV</div>'
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{lead}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{url}">
{alternates}
<link rel="icon" href="/mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="/style.css?v=2">
<script src="/deck.js" defer></script>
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
<header>
<a href="{path('',lang)}" class="brand"><img src="/mark.svg" alt="" width="34" height="34">DeckDuo</a>
<nav id="primary">{nav}</nav>{switch}
<button id="menu" hidden aria-controls="primary" aria-expanded="false">{t('Menu','Меню')}</button>
</header>
<main>
<section class="hero{' home' if not slug else '' if image else ' text-only'}">
<div>{kicker}<h1>{name}</h1><p>{lead}</p>
<div class="actions">{actions}</div></div>
{display}
</section>
{downloads(lang) if slug=='games' else ''}
{tiles}
{gallery_html(lang) if slug=='screenshots' else '<section class="body">'+sections+'</section>'}
</main>
<footer>{link('@'+author,github)} {link('Cardputer-Ports',readme_url(lang))}
{link('reVC-ADV',fork)} {link('PocketTG-ADV',tg)} {link(t('Sitemap','Карта сайта'),'/sitemap.xml')}</footer>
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
