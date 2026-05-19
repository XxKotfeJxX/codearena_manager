# 12. Прокручування даних за допомогою смуги прокрутки

## Що реалізовано
У всіх таблицях застосовано вертикальні скролбари `ttk.Scrollbar`, прив’язані до `Treeview`.

## Де в коді
- Participants:
  - `views/participants_view.py:83`
  - `views/participants_view.py:84`
- Groups:
  - `views/groups_view.py:47`
  - `views/groups_view.py:48`
- Rounds:
  - `views/rounds_view.py:55`
  - `views/rounds_view.py:56`
- Scores:
  - `views/scores_view.py:134`
  - `views/scores_view.py:135`
- Leaderboard:
  - `views/leaderboard_view.py:47`
  - `views/leaderboard_view.py:48`

## Як це працює
Типовий шаблон однаковий:
1. Створюється `Scrollbar(..., command=self.tree.yview)`.
2. `Treeview` отримує `yscrollcommand=scrollbar.set`.
3. Обидва віджети розміщуються поруч у контейнері.

## Стилізація скролу
Глобально стиль задається в `ThemeService`:
- `services/theme_service.py:170`

## Індивідуальне завдання 12: як стилізовувати елемент прокрутки
### Варіант 1: через ttk стиль (вже є у вас)
```python
style.configure(
    "TScrollbar",
    background=palette["panel"],   # колір "повзунка"
    troughcolor=palette["bg"],     # колір доріжки
    borderwidth=0,
    arrowsize=12,
)
```
Посилання: `services/theme_service.py:170`.

### Варіант 2: окремий кастомний стиль
```python
style.configure("Custom.Vertical.TScrollbar", background="#334155", troughcolor="#0f172a")
scroll = ttk.Scrollbar(parent, orient=tk.VERTICAL, style="Custom.Vertical.TScrollbar", command=tree.yview)
```
Тоді цей стиль застосовується тільки до конкретного скролбару.

