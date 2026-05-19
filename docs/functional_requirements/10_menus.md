# 10. Використання головного або контекстного меню

## Що реалізовано
У застосунку є обидва типи меню:
- головне меню у верхній панелі (`File / View / Help`);
- контекстне меню в таблиці учасників (ПКМ).

## Де в коді
### Головне меню
- Створення меню:
  - `views/app_view.py:353`-`views/app_view.py:359`
- Перебудова і наповнення:
  - `views/app_view.py:426` (`build_menus`)
  - `views/app_view.py:442`-`views/app_view.py:447` (`File`)
  - `views/app_view.py:450`-`views/app_view.py:457` (радіо для теми)
  - `views/app_view.py:459`-`views/app_view.py:466` (радіо для мови)
  - `views/app_view.py:468`-`views/app_view.py:475` (каскади)
- Формування options і callback у контролері:
  - `controllers/app_controller.py:148` (`_build_menu`)
  - `controllers/app_controller.py:163`-`controllers/app_controller.py:179`

### Контекстне меню
- Ініціалізація:
  - `views/participants_view.py:89`
- Пункти меню:
  - `views/participants_view.py:145`-`views/participants_view.py:147`
- Прив’язка ПКМ:
  - `views/participants_view.py:149`
  - `views/participants_view.py:161`-`views/participants_view.py:165`
- Локалізація назв пунктів:
  - `views/participants_view.py:156`-`views/participants_view.py:159`
  - `controllers/app_controller.py:219`-`controllers/app_controller.py:223`

## Як це працює
1. При зміні мови контролер перебудовує меню `_build_menu()`, тому підписи оновлюються динамічно.
2. Для theme/language використані `add_radiobutton(...)`, тому видно поточний вибір.
3. Контекстне меню відкривається тільки якщо є рядок під курсором (`identify_row`).

## Індивідуальне завдання 10 (детально)
### Де саме "юзається"
- Верхнє меню: `AppView.build_menus(...)` + `AppController._build_menu(...)`.
- Контекстне меню: тільки у вкладці participants (`ParticipantsView`).

### Основні параметри `tk.Menu`
- `tearoff=False` — прибирає відривне меню (використано всюди, напр. `views/app_view.py:354`).
- `add_command(label=..., command=...)` — звичайний пункт.
- `add_separator()` — розділювач.
- `add_cascade(label=..., menu=...)` — вкладене підменю.
- `add_radiobutton(...)` — взаємовиключний вибір (тема/мова).
- `entryconfig(index, label=...)` — динамічна зміна підпису (контекстне меню).
- `tk_popup(x, y)` — відкрити меню у координатах курсора.

### Чому це корисно у вашій архітектурі
- Меню не дублює логіку: усі дії ведуть у методи `AppController`.
- Локалізація меню приходить з тих самих ключів `LocalizationService`, що й решта UI.

