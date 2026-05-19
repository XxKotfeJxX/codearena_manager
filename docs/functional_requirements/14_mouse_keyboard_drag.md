# 14. Взаємодія з мишкою або клавіатурою (перетягування елементів)

## Що реалізовано
У вас реалізовано:
- drag&drop учасника між групами у вкладці `Groups`;
- контекстний клік ПКМ у вкладці `Participants`;
- гарячі клавіші (`Ctrl+S`, `Ctrl+O`, `Ctrl+N`, `Delete`).

## Де в коді
### Drag&drop у Groups
- Прив’язка mouse events:
  - `views/groups_view.py:100`
  - `views/groups_view.py:101`
  - `views/groups_view.py:102`
- Логіка drag:
  - `views/groups_view.py:160` (`_on_drag_start`)
  - `views/groups_view.py:184` (`_on_drag_motion`)
  - `views/groups_view.py:197` (`_on_drag_release`)
- Передача переміщення в контролер:
  - `controllers/app_controller.py:710`

### Гарячі клавіші
- Реєстрація:
  - `views/app_view.py:401`
  - `views/app_view.py:402`
  - `views/app_view.py:403`
  - `views/app_view.py:405`
- Дія `Delete` по активній вкладці:
  - `controllers/app_controller.py:935`

## Як це працює
1. На `ButtonPress-1` запам’ятовується джерело drag (participant/group).
2. На `B1-Motion` після порогу руху стартує drag-сесія і показується ghost.
3. На `ButtonRelease-1` визначається target-row і group_id.
4. Якщо група валідна та відрізняється від source — викликається move і refresh.

## Індивідуальне завдання 14: як реалізована ghost card
### Де
- Створення ghost-вікна: `views/groups_view.py:230`
- Позиціювання: `views/groups_view.py:275`
- Закриття: `views/groups_view.py:280`

### Механіка
1. Ghost — це `tk.Toplevel` без рамки:
   - `overrideredirect(True)` (`views/groups_view.py:242`)
   - `attributes("-topmost", True)` (`views/groups_view.py:243`)
2. Стиль береться з поточної теми через `ttk.Style.lookup(...)`:
   - `views/groups_view.py:234`-`views/groups_view.py:239`
3. Усередині малюється компактна “картка” з ім’ям та метаданими:
   - `views/groups_view.py:249`-`views/groups_view.py:270`
4. На кожному русі миші ghost зміщується за курсором:
   - `views/groups_view.py:278`
5. Після release ghost знищується:
   - `views/groups_view.py:284`

