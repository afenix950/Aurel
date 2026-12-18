# Sonora

**Единый хаб загрузок и обновлений музыкального плеера Sonora.**

Здесь лежат только готовые сборки (в Releases), манифесты обновлений, веб-страницы и документация.
Исходный код каждой платформы хранится в отдельном закрытом репозитории.

**Скачать:** https://afenix950.github.io/Sonora/

## Платформы

| Платформа | Закрытый репозиторий | Тег релиза | Манифест обновлений |
|---|---|---|---|
| ПК (Windows) | `Sonora-PC` | `pc-v…` | `updates/pc/latest.json` |
| Samsung TV (Tizen) | `Sonora-Tizen` | `tizen-v…` | `updates/tizen/latest.json` |
| Android TV | `Sonora-TV` | `android-tv-v…` | `updates/android-tv/latest.json` |
| Android | `Sonora-Mobile` | `android-v…` | `updates/android/latest.json` |
| iOS | `Sonora-iOS` | `ios-v…` | `updates/ios/latest.json` |
| Авто | `Sonora-Car` | `car-v…` | `updates/car/latest.json` |

## Как работают обновления

1. **CI платформы публикует сборку.** Он пушит сиротскую ветку `incoming/<platform>` из одного коммита:
   `release.json`, файлы сборки и маленький стаб-триггер.
2. **Хаб создаёт релиз и манифест.** Workflow [`publish.yml`](.github/workflows/publish.yml) проверяет
   ветку, создаёт релиз `<platform>-v<версия>` и записывает `updates/<platform>/latest.json` в `main`.
3. **Приложения обновляются сами.** Установленное приложение читает
   `https://raw.githubusercontent.com/afenix950/Sonora/main/updates/<platform>/latest.json`.
   Если версия новее, оно скачивает и ставит обновление.

**Подробнее:**

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — контракт: форматы, теги, workflow;
- [docs/ADD-PLATFORM.md](docs/ADD-PLATFORM.md) — как подключить платформу;
- [updates/HISTORY.md](updates/HISTORY.md) — история релизов.

## O'zbekcha

Bu — Sonora pleyerining barcha platformalari uchun yagona yuklab olish va yangilanish markazi.

- Bu yerda faqat tayyor fayllar, yangilanish manifestlari, veb-sahifalar va hujjatlar saqlanadi.
- Dastur kodi esa har bir platforma uchun alohida yopiq repozitoriyda turadi.
- O'rnatilgan ilovalar shu yerdan o'zini o'zi yangilaydi.

**Yuklab olish:** https://afenix950.github.io/Sonora/

---

**Автор:** Фахриддинов Анвархон (Anvarxon Faxriddinov) · Сделано с помощью Claude AI

© 2026 Фахриддинов Анвархон. Все права защищены — см. [NOTICE](NOTICE).
