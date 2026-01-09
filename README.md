# Fandom Perfection 🚀

"Совершенный" инструмент для полной архивации любых Fandom (Wikia) вики. 
Скорость, стиль и удобство в одном флаконе.

## ✨ Особенности
- **Параллельный скрапинг**: Благодаря асинхронности (15+ потоков) One Punch Man Wiki (2500+ страниц) скачивается за пару минут.
- **Обход блокировок**: Имитация реального браузера для предотвращения ошибок 403 Forbidden.
- **Premium UI**: Современный интерфейс на Next.js 16 с анимациями и Real-time прогрессом.
- **Умный парсинг**: Данные сохраняются не просто текстом, а в структурированном JSON (включая инфобоксы) и чистом Markdown.
- **Self-Healing Launcher**: Батник для Windows, который сам чистит порты и запускает всё в одну консоль.

## 🛠 Технологии
- **Backend**: Python 3.11+, FastAPI, HTTPX, BeautifulSoup4, Pydantic.
- **Frontend**: Next.js 16 (App Router), Tailwind CSS, Framer Motion, Lucide Icons.

## 🚀 Быстрый запуск

### Windows
1. Убедитесь, что у вас установлены [Python 3.11+](https://www.python.org/) и [Node.js](https://nodejs.org/).
2. Просто запустите файл **`launch_fandom.bat`**.

### Linux (NixOS, Arch, Debian)
1. Убедитесь, что установлены `nodejs`, `npm`, `python3` и `fuser` (обычно в пакете `psmisc`).
2. Настройте окружение (первый запуск):
   ```bash
   cd backend && python3 -m venv venv && ./venv/bin/pip install -r requirements.txt
   cd ../frontend && npm install
   ```
3. Запустите:
   ```bash
   chmod +x launch_fandom.sh
   ./launch_fandom.sh
   ```

Лаунчер сам:
- Очистит порты 1337 и 3000.
- Запустит бэкенд в фоне и фронтенд в основном окне.
- Откроет браузер через 8 секунд.

## 📦 Структура проекта
- `backend/` — Backend (API + Скрапер).
- `frontend/` — Frontend (Web UI).
- `launch_fandom.bat` — Лаунчер для Windows.

## 🤝 Поддержка
При вводе названия вики используйте только "айди" из URL. 
Например: `onepunchman` для `onepunchman.fandom.com`.
