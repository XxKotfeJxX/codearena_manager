# 1. Текстові повідомлення + перемикання 2 мов (UA/EN)

## Що реалізовано
У застосунку реалізована централізована локалізація через `LocalizationService`: усі видимі тексти беруться з ключів (`t("...")`), а мова перемикається динамічно через меню або вкладку налаштувань.

## Де в коді
- Словники перекладів:
  - `services/localization_service.py:65` (`_build_translations`)
  - `services/localization_service.py:67` (блок `"en"`)
  - `services/localization_service.py:253` (блок `"uk"`)
- Вибір поточної мови та API перекладу:
  - `services/localization_service.py:18`
  - `services/localization_service.py:22`
  - `services/localization_service.py:29`
- Список доступних мов:
  - `utils/constants.py:14`
- Застосування мови до інтерфейсу:
  - `controllers/app_controller.py:181`
  - `controllers/app_controller.py:184`
  - `controllers/app_controller.py:185`
- Перемикання через меню:
  - `views/app_view.py:459`
  - `views/app_view.py:461`
  - `controllers/app_controller.py:857`
- Оновлення текстів вкладок/заголовка:
  - `views/app_view.py:407`
  - `views/app_view.py:410`
  - `views/app_view.py:418`
- Збереження мови в стані:
  - `models/event_state.py:21`
  - `models/event_state.py:30`
  - `models/event_state.py:41`
  - `data/codearena_data.json:392`

## Як це працює
1. При старті стан читається з JSON, у т.ч. `current_language` (`controllers/app_controller.py:49`, `models/event_state.py:41`).
2. Контролер викликає `_apply_language(...)` (`controllers/app_controller.py:77`, `controllers/app_controller.py:181`).
3. `LocalizationService.set_language(...)` міняє активну мову (`services/localization_service.py:22`).
4. View-частина оновлює текст усіх елементів (`views/app_view.py:407` + `update_texts` підвкладок).
5. При збереженні події мова пишеться назад у JSON (`repositories/json_repository.py:43`, `models/event_state.py:30`).

## Індивідуальне завдання 1: як додати ще одну мову
1. Додайте код мови в `LANGUAGES`:
   - `utils/constants.py:14`
2. Додайте третій словник перекладів у `_build_translations()`:
   - `services/localization_service.py:65`
3. Приберіть жорстко прошиті перевірки тільки `("uk", "en")` і перевіряйте по `LANGUAGES`:
   - `controllers/app_controller.py:92`
   - `controllers/app_controller.py:899`
4. Після цього нова мова автоматично з’явиться:
   - у меню мови (`views/app_view.py:461`)
   - у settings-радіокнопках (`views/settings_view.py:50`)

Приклад ідеї перевірки:
```python
# controllers/app_controller.py
from utils.constants import LANGUAGES

if state.current_language not in LANGUAGES:
    state.current_language = DEFAULT_LANGUAGE
```

