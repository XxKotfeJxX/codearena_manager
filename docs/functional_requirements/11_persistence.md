# 11. Збереження та завантаження даних у файл

## Що реалізовано
Дані застосунку зберігаються в JSON-файл через `JsonRepository`. Підтримано:
- автозавантаження на старті;
- `Open` (вибір файлу);
- `Save`;
- `Save As`.

## Де в коді
- Модель стану для серіалізації:
  - `models/event_state.py:24` (`to_dict`)
  - `models/event_state.py:35` (`from_dict`)
- Репозиторій:
  - `repositories/json_repository.py:20` (`load`)
  - `repositories/json_repository.py:43` (`save`)
- JSON-валидація структури:
  - `repositories/json_repository.py:35`
  - `services/validation_service.py:85`
- Операції у контролері:
  - `controllers/app_controller.py:875` (`open_event`)
  - `controllers/app_controller.py:910` (`save_event`)
  - `controllers/app_controller.py:918` (`save_event_as`)
- Файлові діалоги:
  - `controllers/app_controller.py:876`
  - `controllers/app_controller.py:919`
- Шлях за замовчуванням:
  - `utils/constants.py:12`

## Як це працює
1. На старті `AppController` викликає `repository.load(DEFAULT_DATA_PATH)` (`controllers/app_controller.py:83`).
2. Якщо файла нема, репозиторій створює порожній `EventState` і одразу записує його (`repositories/json_repository.py:22`-`repositories/json_repository.py:25`).
3. При `Open` читається вибраний JSON, стан перепризначається всім підконтролерам (`controllers/app_controller.py:893`-`controllers/app_controller.py:897`).
4. При `Save/Save As` поточний стан серіалізується у JSON (`repositories/json_repository.py:46`-`repositories/json_repository.py:48`).

## Індивідуальне завдання 11
Індивідуальне завдання для цього пункту не задано.

