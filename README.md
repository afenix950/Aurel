# Aurel

**Единый хаб загрузок и обновлений музыкального плеера Aurel.**

Здесь лежат только готовые сборки (в Releases), манифесты обновлений, веб-страницы и документация.
Исходный код каждой платформы хранится в отдельном закрытом репозитории.

**Скачать:** https://afenix950.github.io/Aurel/

## Платформы

| Платформа | Закрытый репозиторий | Тег релиза | Манифест обновлений |
|---|---|---|---|
| ПК (Windows) | `Aurel-PC` | `pc-v…` | `updates/pc/latest.json` |
| Samsung TV (Tizen) | `Aurel-Tizen` | — | только исходный код, пакеты не выпускаются |
| Android TV | `Aurel-TV` | `tv-v…` | `updates/tv/latest.json` |
| Android | `Aurel-Mobile` | `mobile-v…` | `updates/mobile/latest.json` |
| iOS | `Aurel-iOS` | — | только исходный код, пакеты не выпускаются |
| Авто | `Aurel-Car` | `auto-v…` | `updates/auto/latest.json` |

Папки `updates/android`, `updates/android-tv` и `updates/car` заморожены на 2.3.1: их читают версии до 3.0.0, которые предлагают перейти на Aurel 3.0.

## Как работают обновления

1. **CI платформы публикует сборку.** Он пушит сиротскую ветку `incoming/<platform>` из одного коммита:
   `release.json`, файлы сборки и маленький стаб-триггер.
2. **Хаб создаёт релиз и манифест.** Workflow [`publish.yml`](.github/workflows/publish.yml) проверяет
   ветку, создаёт релиз `<platform>-v<версия>` и записывает `updates/<platform>/latest.json` в `main`.
3. **Приложения обновляются сами.** Установленное приложение читает
   `https://raw.githubusercontent.com/afenix950/Aurel/main/updates/<platform>/latest.json`.
   Если версия новее, оно скачивает и ставит обновление.

**Подробнее:**

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — контракт: форматы, теги, workflow;
- [docs/ADD-PLATFORM.md](docs/ADD-PLATFORM.md) — как подключить платформу;
- [updates/HISTORY.md](updates/HISTORY.md) — история релизов.

---

**Автор:** Фахриддинов Анвархон · Сделано с помощью Claude AI

© 2026 Фахриддинов Анвархон. Все права защищены — см. [NOTICE](NOTICE).
