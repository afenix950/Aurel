# Aurel

**Единый хаб загрузок и обновлений музыкального плеера Aurel.**

Здесь лежат только готовые сборки (в Releases), манифесты обновлений, веб-страницы и документация.
Исходный код каждой платформы хранится в отдельном закрытом репозитории.

**Скачать:** https://zyrvane.github.io/Aurel/

## Платформы

| Платформа | Закрытый репозиторий | Тег релиза | Манифест обновлений |
|---|---|---|---|
| ПК (Windows) | `Aurel-PC` | `pc-v…` | `updates/pc/latest.json` |
| Samsung TV (Tizen) | `Aurel-Tizen` | `tizen-v…` | `updates/tizen/latest.json` |
| Android TV | `Aurel-TV` | `android-tv-v…` | `updates/android-tv/latest.json` |
| Android | `Aurel-Mobile` | `android-v…` | `updates/android/latest.json` |
| iOS | `Aurel-iOS` | `ios-v…` | `updates/ios/latest.json` |
| Авто | `Aurel-Car` | `car-v…` | `updates/car/latest.json` |

## Как работают обновления

1. **CI платформы публикует сборку.** Он пушит сиротскую ветку `incoming/<platform>` из одного коммита:
   `release.json`, файлы сборки и маленький стаб-триггер.
2. **Хаб создаёт релиз и манифест.** Workflow [`publish.yml`](.github/workflows/publish.yml) проверяет
   ветку, создаёт релиз `<platform>-v<версия>` и записывает `updates/<platform>/latest.json` в `main`.
3. **Приложения обновляются сами.** Установленное приложение читает
   `https://raw.githubusercontent.com/zyrvane/Aurel/main/updates/<platform>/latest.json`.
   Если версия новее, оно скачивает и ставит обновление.

**Подробнее:**

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — контракт: форматы, теги, workflow;
- [docs/ADD-PLATFORM.md](docs/ADD-PLATFORM.md) — как подключить платформу;
- [updates/HISTORY.md](updates/HISTORY.md) — история релизов.

## O'zbekcha

Bu — Aurel pleyerining barcha platformalari uchun yagona yuklab olish va yangilanish markazi.

- Bu yerda faqat tayyor fayllar, yangilanish manifestlari, veb-sahifalar va hujjatlar saqlanadi.
- Dastur kodi esa har bir platforma uchun alohida yopiq repozitoriyda turadi.
- O'rnatilgan ilovalar shu yerdan o'zini o'zi yangilaydi.

**Yuklab olish:** https://zyrvane.github.io/Aurel/

---

**Автор:** zyrvane · Сделано с помощью Claude AI

© 2026 zyrvane. Все права защищены — см. [NOTICE](NOTICE).
