# 6. Введення даних з вибором значень (combo, radio, checkbox, slider)

## Що реалізовано
У проєкті присутні всі потрібні типи елементів введення:
- випадаючі списки (`ttk.Combobox`);
- радіокнопки (`ttk.Radiobutton`);
- прапорці (`ttk.Checkbutton`);
- повзунок (`ttk.Scale`);
- також `Spinbox`, `Entry`, `Text`.

## Де в коді
- `Combobox`:
  - `views/participants_view.py:46`
  - `views/participants_view.py:52`
  - `views/groups_view.py:64`
  - `views/rounds_view.py:35`
  - `views/scores_view.py:45`
  - `views/scores_view.py:51`
  - `views/leaderboard_view.py:25`
  - `views/dialogs.py:68`
  - `views/dialogs.py:72`
- `Radiobutton`:
  - `views/settings_view.py:56`
- `Checkbutton`:
  - `views/participants_view.py:55`
- `Scale` (повзунок):
  - `views/scores_view.py:91`
- Значення і двосторонній зв’язок:
  - `views/scores_view.py:25`
  - `views/scores_view.py:199`
  - `controllers/app_controller.py:782`

## Як це працює
1. Контроли прив’язані до `StringVar/IntVar/BooleanVar/DoubleVar`.
2. При зміні значень працюють `bind(...)` і `trace_add(...)` (наприклад, фільтри, перерахунок total).
3. Дані збираються через `get_form_data()` і передаються в контролер (`views/scores_view.py:199`, `controllers/app_controller.py:817`).

## Індивідуальне завдання 6: синхронізація поля штрафу і повзунка
У вас це вже зроблено двонапрямно:

1. Якщо рухати повзунок:
   - `Scale` викликає `_on_penalty_slider_changed` (`views/scores_view.py:97`, `views/scores_view.py:306`).
   - Метод ставить значення в `score_vars["penalty"]` (`views/scores_view.py:316`).

2. Якщо змінити числове поле штрафу (`Spinbox`):
   - На `score_vars["penalty"]` підписаний `trace_add` (`views/scores_view.py:180`).
   - Викликається `_sync_penalty_slider` (`views/scores_view.py:321`), який оновлює `penalty_slider_var` (`views/scores_view.py:331`).

3. Щоб не було рекурсії, використовується прапорець `_syncing_penalty`:
   - `views/scores_view.py:23`
   - `views/scores_view.py:307`
   - `views/scores_view.py:322`

