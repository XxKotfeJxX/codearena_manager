# 13. Операції з даними: додавання, редагування, видалення, сортування

## Що реалізовано
Операції покриті для ключових сутностей:
- Учасники: add/edit/delete/disqualify/filter/sort.
- Раунди: add/edit/delete/status change/sort.
- Оцінки: add/update/summary table/sort.
- Групи: generate/move/sort.

## Де в коді
### Учасники
- Add: `controllers/app_controller.py:610`, `controllers/participant_controller.py:32`
- Edit: `controllers/app_controller.py:623`, `controllers/participant_controller.py:50`
- Delete: `controllers/app_controller.py:657`, `controllers/participant_controller.py:67`
- Sort: `controllers/app_controller.py:294`, `controllers/app_controller.py:302`

### Раунди
- Add: `controllers/app_controller.py:715`, `controllers/round_controller.py:17`
- Edit: `controllers/app_controller.py:727`, `controllers/round_controller.py:33`
- Delete: `controllers/app_controller.py:760`, `controllers/round_controller.py:49`
- Sort: `controllers/app_controller.py:426`, `controllers/app_controller.py:434`

### Оцінки
- Save (create/update): `controllers/app_controller.py:816`, `controllers/score_controller.py:30`
- Sort summary/details: `controllers/app_controller.py:537`, `controllers/app_controller.py:545`, `controllers/app_controller.py:561`

### Групи
- Generate: `controllers/app_controller.py:675`, `controllers/group_controller.py:16`
- Move: `controllers/app_controller.py:694`, `controllers/group_controller.py:19`
- Sort: `controllers/app_controller.py:370`, `controllers/app_controller.py:378`

## Як це працює
1. Кнопка/дія з view викликає handler у `AppController`.
2. Handler звертається в спеціалізований controller.
3. Controller вносить зміну в `EventState`.
4. `refresh_all()` або точковий `refresh_*()` оновлює UI.

## Індивідуальне завдання 13: основні параметри кожної операції
### Додавання (Create)
- Вхід: `data: dict`.
- Перевірка: `ValidationService`.
- Вихід: `(ok, error_key, entity|None)`.
- Приклад: `ParticipantController.create` (`controllers/participant_controller.py:32`).

### Редагування (Update)
- Вхід: `entity_id`, `data: dict`.
- Перевірка існування + валідація.
- Вихід: `(ok, error_key|None)`.
- Приклад: `RoundController.update` (`controllers/round_controller.py:33`).

### Видалення (Delete)
- Вхід: `entity_id`.
- Повертає `bool` (чи щось видалено).
- У вас є каскадне видалення пов’язаних оцінок:
  - `controllers/participant_controller.py:70`
  - `controllers/round_controller.py:52`

### Сортування (Sort)
- Параметри:
  - `sort_column` — поле сортування.
  - `sort_reverse` — напрям.
  - `sort_key(...)` — функція ключа.
- Реалізація:
  - `controllers/app_controller.py:295`-`controllers/app_controller.py:300`
  - `controllers/app_controller.py:302`

