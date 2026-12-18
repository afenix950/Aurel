# Как подключить платформу к хабу

Как устроен хаб, описано в [ARCHITECTURE.md](ARCHITECTURE.md). Чтобы подключиться, платформе нужно
одно: **запушить ветку `incoming/<platform>`**, в которой лежат `release.json`, файлы сборки и стаб-триггер.
Всё остальное — релиз, манифест и история — делает workflow хаба.

Ниже два способа: из CI платформы (§1) и вручную (§2).

---

## 1. Из CI платформы (GitHub Actions + deploy key)

У каждой платформы **свой** deploy key на хабе, с правом записи. Его приватная часть хранится
секретом `HUB_DEPLOY_KEY` в закрытом репозитории платформы. Ключ создаётся один раз на компьютере,
где выполнен `gh auth login`.

**Пример для `pc` / `Sonora-PC` (PowerShell):**

```powershell
ssh-keygen -t ed25519 -N '""' -C "sonora-hub incoming/pc" -f hub_pc
gh repo deploy-key add hub_pc.pub --repo afenix950/Sonora --title "incoming/pc (Sonora-PC CI)" --allow-write
Get-Content hub_pc -Raw | gh secret set HUB_DEPLOY_KEY --repo afenix950/Sonora-PC
Remove-Item hub_pc, hub_pc.pub     # ключ больше нигде не хранится
```

> В PowerShell 5.1 пустая passphrase пишется как `-N '""'`, в bash — как `-N ""`.
> Отозвать ключ: `gh repo deploy-key list --repo afenix950/Sonora`, затем `gh repo deploy-key delete <id> --repo afenix950/Sonora`.

### Шаг workflow в репозитории платформы

Этот шаг ставится в конец job, после сборки. Нужны bash, git, ssh, jq и curl — всё это есть на
`ubuntu-latest`.

Если сборка идёт на `windows-latest`, надёжнее вынести публикацию в отдельный маленький job на
`ubuntu-latest`. Он получает сборку через `actions/upload-artifact` / `actions/download-artifact`.
Причина: SSH в Git Bash на Windows иногда отказывается работать с ключом, ссылаясь на права файла.

```yaml
      - name: Publish to Sonora hub
        shell: bash
        env:
          HUB_DEPLOY_KEY: ${{ secrets.HUB_DEPLOY_KEY }}
          PLATFORM: pc                                   # id платформы
          VERSION: ${{ steps.version.outputs.version }}  # 2.3.0 — semver, без +build
          NOTES: ${{ steps.version.outputs.notes }}      # «что нового», можно пусто
        run: |
          set -euo pipefail
          # 1) SSH-ключ только на время шага; ключ хоста GitHub — опубликованный, не ssh-keyscan
          key="$RUNNER_TEMP/hub_key"
          printf '%s\n' "$HUB_DEPLOY_KEY" > "$key" && chmod 600 "$key"
          echo "github.com ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl" > "$RUNNER_TEMP/known_hosts"
          export GIT_SSH_COMMAND="ssh -i '$key' -o IdentitiesOnly=yes -o UserKnownHostsFile='$RUNNER_TEMP/known_hosts'"

          # 2) сиротский коммит: release.json + файлы (+ latest.json для pc) + стаб-триггер
          out="$RUNNER_TEMP/incoming"; rm -rf "$out"; mkdir -p "$out/.github/workflows"
          cp dist/Sonora_${VERSION}_x64-setup.exe dist/latest.json "$out/"   # ← ваши файлы
          curl -fsSL https://raw.githubusercontent.com/afenix950/Sonora/main/tools/incoming-workflow.yml \
               -o "$out/.github/workflows/publish.yml"
          jq -n --arg p "$PLATFORM" --arg v "$VERSION" --arg n "$NOTES" \
                '{platform: $p, version: $v, notes: $n}' > "$out/release.json"

          # 3) force-push в incoming/<platform>
          cd "$out"
          git init -q
          git -c core.autocrlf=false add -A
          git -c user.name="Sonora CI" -c user.email="afenix950@users.noreply.github.com" \
              commit -q -m "release: $PLATFORM $VERSION"
          git push -f git@github.com:afenix950/Sonora.git "HEAD:refs/heads/incoming/$PLATFORM"
          rm -f "$key"
```

То же самое одной командой, через скрипт хаба:

```bash
curl -fsSL https://raw.githubusercontent.com/afenix950/Sonora/main/tools/push-incoming.sh -o "$RUNNER_TEMP/push-incoming.sh"
HUB_REMOTE=git@github.com:afenix950/Sonora.git \
  bash "$RUNNER_TEMP/push-incoming.sh" "$PLATFORM" "$VERSION" "$NOTES" dist/Sonora_${VERSION}_x64-setup.exe dist/latest.json
```

SSH-переменные (`GIT_SSH_COMMAND`) при этом задаются так же, как в пункте 1 шага выше.

**Как проверить, что всё сработало:**

- Workflow хаба запустится через несколько секунд: https://github.com/afenix950/Sonora/actions
- Готовый манифест:

  ```
  https://raw.githubusercontent.com/afenix950/Sonora/main/updates/<platform>/latest.json
  ```

### Что важно для `pc` (Tauri)

- **`latest.json` для Tauri собирает PC-CI** и кладёт в ту же ветку. Хаб записывает его на `main`, оставив в `notes` русский текст.
- **`url` в `latest.json` должен вести в релиз хаба:**
  `https://github.com/afenix950/Sonora/releases/download/pc-v<version>/<файл>`.
  Файл с этим именем должен быть в той же ветке, иначе workflow остановится с ошибкой.
- **`version` в `latest.json` должен совпадать с `release.json`.**
- **Имена файлов — только `A-Z a-z 0-9 . _ -`.**
  Если `productName` содержит пробел, переименуйте установщик перед публикацией.
- **Адрес обновлений в `tauri.conf.json`:**
  `plugins.updater.endpoints = ["https://raw.githubusercontent.com/afenix950/Sonora/main/updates/pc/latest.json"]`.
- **Кнопка «Скачать» на сайте** берёт `platforms["windows-x86_64"].url`.
  Удобнее всего, если это сам `…-setup.exe`; в Tauri v2 так и есть по умолчанию.

### Что важно для остальных платформ

- **`latest.json` не нужен** — хаб сгенерирует `{version, notes, pub_date, url, sha256, size, file}`
  по первому файлу. Если в `release.json` есть `versionCode`, `minSdk` или `notes_i18n`, они попадут в манифест
  (так публикуют Android-приложения — см. `tools/publish-hub.ps1` в их репозиториях).
- **Основной файл:** если файлов несколько, укажите его в `release.json` полем `"file"`.
- **Проверка на клиенте:** после скачивания сверьте `sha256` и `size` (см. ARCHITECTURE §3.3).

---

## 2. Вручную, с компьютера, где выполнен `gh auth login`

Git использует токен gh. Чтобы пушить стаб в `.github/workflows`, токену нужен scope `workflow`.
Если его нет, выполните `gh auth refresh -s workflow`.

**Windows (PowerShell):**

```powershell
Invoke-WebRequest https://raw.githubusercontent.com/afenix950/Sonora/main/tools/push-incoming.ps1 -OutFile push-incoming.ps1
powershell -ExecutionPolicy Bypass -File .\push-incoming.ps1 -Platform tizen -Version 2.1.0 -Notes "Что нового" -Files .\Sonora.wgt
```

**bash** (нужен `jq`):

```bash
curl -fsSL https://raw.githubusercontent.com/afenix950/Sonora/main/tools/push-incoming.sh -o push-incoming.sh
bash push-incoming.sh tizen 2.1.0 "Что нового" ./Sonora.wgt
```

### Повторить публикацию, ничего не пуша

Откройте Actions → **Publish** → **Run workflow** и укажите `platform`. Workflow возьмёт текущее
содержимое `incoming/<platform>`. Из терминала то же самое:

```powershell
gh workflow run publish.yml --repo afenix950/Sonora -f platform=tizen
```

---

## 3. Чек-лист новой платформы

- [ ] Выбран `id` (§1 ARCHITECTURE) и добавлен в таблицы README и ARCHITECTURE.
- [ ] На странице загрузок (`index.html`, массив `PLATFORMS`) есть карточка с этим `id`.
- [ ] Deploy key добавлен на хаб (`--allow-write`), секрет `HUB_DEPLOY_KEY` — в репозиторий платформы.
- [ ] Шаг «Publish to Sonora hub» стоит в CI платформы.
- [ ] Приложение читает `https://raw.githubusercontent.com/afenix950/Sonora/main/updates/<id>/latest.json`,
      а 404 считает «обновлений нет».
- [ ] Первый релиз опубликован, workflow зелёный, карточка на сайте показывает версию.

---

Автор: Фахриддинов Анвархон · Сделано с помощью Claude AI
