# 9. Використання власного діалогового вікна

## Що реалізовано
Є два кастомні `Toplevel`-діалоги:
- `ParticipantDialog` для додавання/редагування учасника;
- `RoundDialog` для додавання/редагування раунду.

## Де в коді
- Реалізація діалогів:
  - `views/dialogs.py:26` (`ParticipantDialog`)
  - `views/dialogs.py:121` (`RoundDialog`)
- Використання в головному контролері:
  - `controllers/app_controller.py:611` (add participant)
  - `controllers/app_controller.py:634` (edit participant)
  - `controllers/app_controller.py:716` (add round)
  - `controllers/app_controller.py:738` (edit round)
- Модальність і UX:
  - `views/dialogs.py:37` (`transient`)
  - `views/dialogs.py:38` (`grab_set`)
  - `views/dialogs.py:49` / `views/dialogs.py:143` (центрування)
  - `views/dialogs.py:51` / `views/dialogs.py:145` (Enter)
  - `views/dialogs.py:52` / `views/dialogs.py:146` (Esc)

## Як це працює
1. Контролер створює діалог і чекає закриття:
   - `self.root.wait_window(dialog)` (`controllers/app_controller.py:612`, `controllers/app_controller.py:717`).
2. Діалог повертає `result`-словник (`views/dialogs.py:104`, `views/dialogs.py:204`).
3. Controller передає `result` у відповідний CRUD-метод.
4. При успіху робиться `refresh_all()`.

## Індивідуальне завдання 9: де у проєкті використовуються користувацькі діалоги
### Визначення
- `views/dialogs.py` — власна реалізація UI діалогів, не `messagebox`.

### Точки запуску
- Учасники:
  - `controllers/app_controller.py:610`
  - `controllers/app_controller.py:623`
- Раунди:
  - `controllers/app_controller.py:715`
  - `controllers/app_controller.py:727`

### Висновок
Кастомні діалоги у вас використовуються для структурованого вводу форми (кілька полів + валідація/конвертація labels->values), чого не дають стандартні `messagebox`.

