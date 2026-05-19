# 5. Оформлення елементів інтерфейсу (колір, шрифт, відступи)

## Що реалізовано
Оформлення централізоване через `ThemeService`: палітра тем + `ttk.Style` для кнопок, лейблів, таблиць, скролбарів, вкладок, прогресбару, радіокнопок і чекбоксів.

## Де в коді
- Підключення/застосування теми:
  - `controllers/app_controller.py:53`
  - `controllers/app_controller.py:189`
  - `services/theme_service.py:23`
- Базовий стиль:
  - `services/theme_service.py:38`
- Кнопки:
  - `services/theme_service.py:82` (`TButton`)
  - `services/theme_service.py:98` (`Accent.TButton`)
  - `services/theme_service.py:110` (`Danger.TButton`)
- Текст/шрифти:
  - `services/theme_service.py:67`
  - `services/theme_service.py:74`
  - `services/theme_service.py:78`
- Таблиці/скрол/прогрес:
  - `services/theme_service.py:158` (`Treeview`)
  - `services/theme_service.py:170` (`TScrollbar`)
  - `services/theme_service.py:171` (`TProgressbar`)
- Відступи у view:
  - `views/app_view.py:362`
  - `views/participants_view.py:13`
  - `views/scores_view.py:54`
  - `views/dialogs.py:55`

## Як це працює
1. `ThemeService` повертає палітру вибраної теми (`services/theme_service.py:20`, `services/theme_service.py:184`).
2. Через `style.configure/style.map` стилі застосовуються глобально до всіх ttk-віджетів.
3. У view для віджета вказується `style="..."`, або використовується дефолтний стиль класу.
4. Для окремих `tk.Label/tk.Canvas` колір задається локально через `bg/fg/fill`.

## Індивідуальне завдання 5
### Основні параметри оформлення
- Колір: `background`, `foreground`, `fieldbackground`.
- Шрифт: `font=("Family", size, "style")`.
- Відступи: `padding` (ttk-стиль), `padx/pady` (геометрія).
- Рамки: `borderwidth`, `relief`, `bordercolor`.

### Як поміняти колір тексту
```python
# services/theme_service.py
style.configure("TLabel", foreground="#0f172a")
style.configure("CardMeta.TLabel", foreground="#334155")
```

### Як поміняти відступи
```python
# Кнопки
style.configure("TButton", padding=(20, 12))

# Окремий контейнер
self.main_container = ttk.Frame(self.root, style="App.TFrame", padding=20)
```

### Як змінити колір конкретного тексту на Canvas
```python
self.preview_canvas.create_text(..., fill=palette["text"])
# див. views/settings_view.py:97
```

