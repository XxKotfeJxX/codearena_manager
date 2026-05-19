# 2. Реакція додатка на натискання кнопки

## Що реалізовано
Кожна функціональна кнопка у вкладках підв’язана до callback-методу контролера. Ланцюг: `Button -> set_actions(...) -> AppController handler -> зміна state -> refresh`.

## Де в коді
- Прив’язка кнопок у view:
  - `views/participants_view.py:127`
  - `views/groups_view.py:96`
  - `views/rounds_view.py:81`
  - `views/scores_view.py:174`
  - `views/leaderboard_view.py:65`
  - `views/settings_view.py:70`
- Централізована підв’язка всіх callback:
  - `controllers/app_controller.py:98` (`_bind_actions`)
- Приклади обробників:
  - `controllers/app_controller.py:610` (`on_add_participant`)
  - `controllers/app_controller.py:657` (`on_delete_participant`)
  - `controllers/app_controller.py:675` (`on_generate_groups`)
  - `controllers/app_controller.py:816` (`on_save_score`)
  - `controllers/app_controller.py:836` (`on_save_settings`)

## Як це працює на прикладі "Save Score"
1. Кнопка створюється у `ScoresView` (`views/scores_view.py:116`).
2. У `set_actions` їй задається `command=on_save` (`views/scores_view.py:175`).
3. У `_bind_actions` передається `self.on_save_score` (`controllers/app_controller.py:124`, `controllers/app_controller.py:125`).
4. Обробник читає форму, валідовує, зберігає, показує діалог і робить `refresh_all` (`controllers/app_controller.py:816`-`controllers/app_controller.py:827`).

## Індивідуальне завдання 2: параметри кнопки + зміна кольору
### Основні параметри кнопки
- `text` — підпис.
- `command` — функція при кліку.
- `style` — стиль ttk (`"Accent.TButton"`, `"Danger.TButton"`).
- `state` — стан (`normal`, `disabled`).
- Геометрія: `grid(...)`/`pack(...)` + `padx/pady/sticky/fill`.

### Де у вас це видно
- `views/participants_view.py:58` (`style="Accent.TButton"`)
- `views/participants_view.py:64` (`style="Danger.TButton"`)
- `services/theme_service.py:98` (`Accent.TButton`)
- `services/theme_service.py:110` (`Danger.TButton`)

### Як змінити колір кнопки (через стиль)
```python
# services/theme_service.py
style.configure(
    "Accent.TButton",
    background="#ff7a00",   # новий фон
    foreground="#ffffff",   # колір тексту
)
style.map(
    "Accent.TButton",
    background=[("active", "#e06d00"), ("pressed", "#c85f00")],
)
```
Після цього всі кнопки з `style="Accent.TButton"` автоматично зміняться.

