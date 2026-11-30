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
   1. Install Service          zapret как служба, выбор стратегии
   2. Remove Services
   3. Install TgProxy          автозапуск + старт + tg://ссылка
   4. Remove TgProxy
   5. Check Status             статус zapret и TgProxy отдельно
```

Пункты 6–14 — оригинальные (Game Filter, IPSet, обновления, Diagnostics,
Tests). Запуск: `service.bat` → выбор цифры.


## Важное

- Распаковывать в путь **без кириллицы** (как и оригинальный zapret)
- Порт TgProxy — 1443; если занят другим прокси, смените `port` в
  `tgproxy\TgProxy_data\config.json` и выполните `tgproxyctl restart`


## Лицензии

Код сборки и патчей — MIT (см. [LICENSE](LICENSE)).
zapret и стратегии — Flowseal/zapret-discord-youtube и zapret2 (bol-van), MIT.
TgProxy ядро — Flowseal/tg-ws-proxy, MIT.
