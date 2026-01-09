# Fandom Perfection Scraper

"Совершенный" скрапер для Fandom (Wikia), построенный на базе MediaWiki API.

## Особенности
- **Async**: Высокая скорость работы благодаря `httpx` и `asyncio`.
- **Beautiful CLI**: Удобный интерфейс с прогресс-барами и таблицами (`rich` + `typer`).
- **Structured Data**: Автоматический парсинг инфобоксов в JSON.
- **Formated Export**: Поддержка экспорта в JSON и Markdown (удобно для Obsidian).
- **Images**: Возможность автоматического скачивания изображений.
- **Categories**: Массовое скачивание всех страниц из категории.

## Установка

1. Склонируйте репозиторий (или создайте папку).
2. Создайте виртуальное окружение:
   ```bash
   python -m venv venv
   source venv/bin/activate  # или .\venv\Scripts\activate на Windows
   ```
3. Установите зависимости:
   ```bash
   pip install httpx beautifulsoup4 rich typer loguru pydantic pydantic-settings markdownify
   ```

## Использование

### Скачать одну страницу (в Markdown)
```bash
python main.py page harrypotter "Harry Potter" --format md --output hp_wiki
```

### Скачать страницу с изображениями
```bash
python main.py page harrypotter "Hermione Granger" --images --output hermione
```

### Скачать все страницы из категории (лимит 5)
```bash
python main.py category harrypotter "Gryffindors" --limit 5 --output gryffindors
```

### Поиск страниц
```bash
python main.py search harrypotter "Voldemort"
```

## Структура проекта
- `main.py`: Точка входа.
- `fandom_scraper/core.py`: Логика скрапинга и парсинга.
- `fandom_scraper/cli.py`: Интерфейс командной строки.
- `fandom_scraper/models.py`: Pydantic модели данных.
