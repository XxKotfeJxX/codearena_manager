# 7. Перевірка правильності введених даних (валідація)

## Що реалізовано
Валідація зосереджена в `ValidationService` і викликається контролерами перед створенням/оновленням даних. Додатково є UI-рівень перевірки вводу для `Spinbox`.

## Де в коді
- Основний сервіс валідації:
  - `services/validation_service.py:19`
- Валідація учасника:
  - `services/validation_service.py:24`
  - regex Telegram: `services/validation_service.py:22`
- Валідація раунду:
  - `services/validation_service.py:41`
- Валідація оцінок:
  - `services/validation_service.py:61`
- Валідація структури JSON стану:
  - `services/validation_service.py:85`
- Виклики з контролерів:
  - `controllers/participant_controller.py:33`
  - `controllers/participant_controller.py:55`
  - `controllers/round_controller.py:18`
  - `controllers/round_controller.py:38`
  - `controllers/score_controller.py:36`
  - `repositories/json_repository.py:35`
- UI-валідація вводу в `Spinbox`:
  - `views/scores_view.py:60`
  - `views/scores_view.py:295`
  - `views/dialogs.py:160`
  - `views/dialogs.py:213`

## Як це працює
1. View збирає дані.
2. Controller передає їх у `ValidationService`.
3. Якщо дані некоректні, повертається `(False, error_key)`.
4. `AppController` показує локалізований текст помилки через `messagebox.showerror`:
   - `controllers/app_controller.py:945`
   - `controllers/app_controller.py:952`

## Індивідуальне завдання 7
### Основні типи валідації у вашому коді
1. Форматна (regex) — Telegram:
   - `services/validation_service.py:22`
2. Обов’язкові поля:
   - `services/validation_service.py:31`
3. Належність до переліку (enum):
   - `services/validation_service.py:35`
   - `services/validation_service.py:55`
4. Діапазони чисел:
   - `services/validation_service.py:53`
   - `services/validation_service.py:74`
   - `services/validation_service.py:81`
5. Типи/структура payload:
   - `services/validation_service.py:86`
6. Валідація на рівні поля вводу:
   - `views/scores_view.py:295`
   - `views/dialogs.py:213`

### Регулярний вираз, який використовується
```python
TELEGRAM_RE = re.compile(r"^@[A-Za-z0-9_]{2,32}$")
```
`services/validation_service.py:22`

