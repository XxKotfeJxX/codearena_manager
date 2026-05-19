# 15. Використання вкладок, панелей або індикатора прогресу

## Що реалізовано
У вашому застосунку реалізовано всі 3 елементи:
- вкладки (`ttk.Notebook`);
- панелі (`Frame/LabelFrame` з окремими зонами інтерфейсу);
- індикатор прогресу (`ttk.Progressbar`) на Dashboard.

## Де в коді
### Вкладки (Notebook)
- Створення notebook:
  - `views/app_view.py:368`
  - `views/app_view.py:369`
- Додавання вкладок:
  - `views/app_view.py:380`-`views/app_view.py:386`
- Оновлення назв вкладок:
  - `views/app_view.py:410`-`views/app_view.py:416`

### Панелі
- Основні контейнери:
  - `views/app_view.py:362`
  - `views/app_view.py:365`
- Панелі Dashboard (left/right cards):
  - `views/app_view.py:101`
  - `views/app_view.py:147`
  - `views/app_view.py:151`
  - `views/app_view.py:164`
- Панелі форм на вкладках:
  - `views/scores_view.py:54`
  - `views/settings_view.py:24`
  - `views/settings_view.py:27`
  - `views/settings_view.py:33`

### Індикатор прогресу
- Змінні прогресу:
  - `views/app_view.py:29`
  - `views/app_view.py:30`
- Віджет `Progressbar`:
  - `views/app_view.py:123`
- Оновлення значень:
  - `views/app_view.py:252`
  - `views/app_view.py:253`
  - `views/app_view.py:254`
- Розрахунок прогресу:
  - `controllers/app_controller.py:244`-`controllers/app_controller.py:247`

## Як це працює
1. `AppView` створює одну `Notebook`, у яку вставляє 7 вкладок (Dashboard, Participants, Groups, Rounds, Scores, Leaderboard, Settings).
2. Кожна вкладка — окремий клас з власним layout і callback-інтерфейсом.
3. Dashboard збирає агреговані метрики з `AppController.refresh_dashboard()`.
4. Значення `progress` розраховується як частка `Finished` раундів і подається в `Progressbar`.

## Індивідуальне завдання 15: розказати детальніше
### Навігаційна роль вкладок
Вкладки у вас не декоративні: кожна відповідає окремому підпроцесу керування турніром (учасники, групи, раунди, оцінки, рейтинг, налаштування), і це добре масштабується.

### Чому панелі важливі
Панелі (`Frame/LabelFrame`) дають ієрархію:
- верхні control bars (кнопки/фільтри),
- центральні таблиці,
- нижні службові блоки (статистика, підказки).

### Прогресбар як бізнес-індикатор
Прогрес у вас реальний, не “штучний”:
- джерело — стан раундів;
- формула — `finished / total * 100`;
- оновлення при кожному `refresh_all()`.
Це корисно для демонстрації пункту вимог про індикатор прогресу.

