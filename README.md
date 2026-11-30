# zapret-tgproxy

Объединённый дистрибутив: **zapret** (обход DPI для Discord/YouTube/сайтов)
+ **TgProxy** (локальный прокси для Telegram Desktop). Один архив, одно меню,
компоненты независимы.

Основан на [Flowseal/zapret-discord-youtube](https://github.com/Flowseal/zapret-discord-youtube)
(стратегии и бинарники — их код, скачанный из официального релиза при сборке).
Документация zapret: [их README](https://github.com/Flowseal/zapret-discord-youtube#readme).
TgProxy собран из [tgproxy](https://github.com/ReaIRyanGosling/tgproxy)
(ядро [Flowseal/tg-ws-proxy](https://github.com/Flowseal/tg-ws-proxy)).

## Что даёт

```
:: SERVICE
   1. Install Service          zapret как служба (админ), выбор стратегии
   2. Remove Services
   3. Install TgProxy          без админа: автозапуск + старт + tg://ссылка
   4. Remove TgProxy
   5. Check Status             статус zapret И статус TgProxy отдельно
```

Пункты 6–14 — оригинальные (Game Filter, IPSet, обновления, Diagnostics,
Tests). Запуск: `service.bat` → выбор цифры.

## Скачивание / сборка

Готовый архив — в [релизах](../../releases). Сборка из исходников:

```
python build.py            # out\zapret-tgproxy\ + zip
python build.py --no-zip   # только папка
```

build.py: скачивает официальный релиз zapret (версия — `ZAPRET_VERSION`),
патчит `service.bat` (патч — в коде, с защитой: если апстрим изменил
меню — сборка падает с ошибкой, а не делает молча мусор), добавляет
`tgproxy.exe` / `tgproxyctl.exe` (из локальной сборки tgproxy, путь —
`TGPROXY_DIST`), включает портативный режим, упаковывает zip.

## Компоненты

| | zapret | TgProxy |
|---|---|---|
| Что обходит | Discord, YouTube, сайты по hostlist | Telegram Desktop |
| Принцип | подмена/дробление пакетов (WinDivert) | MTProto-туннель через Cloudflare |
| Права | админ (служба) | не нужны (per-user процесс) |
| Автозапуск | служба Windows | HKCU\...\Run |

Сбой одного компонента не влияет на другой.

## Важное

- Распаковывать в путь **без кириллицы** (как и оригинальный zapret)
- Порт TgProxy — 1443; если занят другим прокси, смени `port` в
  `tgproxy\TgProxy_data\config.json` и выполни `tgproxyctl restart`
- Стратегии zapret со временем «устают» — подбирай через Run Tests (14)

## Лицензии

Код сборки и патчей — MIT (см. [LICENSE](LICENSE)).
zapret и стратегии — Flowseal/zapret-discord-youtube и zapret2 (bol-van), MIT.
TgProxy ядро — Flowseal/tg-ws-proxy, MIT.
