# 🧟 Zombie Game Leaderboard Server

Простой HTTP сервер таблицы лидеров.

## Деплой на Railway (бесплатно)

1. Зарегистрируйся на [railway.app](https://railway.app)
2. Нажми **New Project** → **Deploy from GitHub repo**
3. Создай репозиторий на GitHub и залей файлы из этой папки:
   - `main.py`
   - `Procfile`
4. Railway автоматически запустит сервер
5. Скопируй URL (вида `https://xxx-production.up.railway.app`)
6. Вставь URL в `main.py` игры:
   ```python
   ONLINE_LEADERBOARD_URL = "https://xxx-production.up.railway.app"
   ```

## Локальный запуск

```bash
python main.py
```

## API

| Метод | URL | Описание |
|---|---|---|
| GET | `/leaderboard` | Получить топ-20 игроков |
| POST | `/submit` | Отправить результат игрока |

### POST /submit
```json
{
  "name": "ник",
  "wave": 12,
  "kills": 749,
  "money": 12000,
  "hats": 3,
  "platform": "PC"
}
```

### GET /leaderboard
```json
[
  {"name": "ник", "wave": 12, "kills": 749, "money": 12000, "hats": 3, "platform": "PC"},
  ...
]
```
