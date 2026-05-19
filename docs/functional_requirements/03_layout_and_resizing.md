# 3. Правильне розташування та розтягування елементів

## Що реалізовано
У проєкті використано комбінований підхід `grid + pack`: верхній рівень (вкладки, карточки, панелі) розтягується через `fill/expand`, внутрішня сітка форм керується `grid`, а в Dashboard задані `weight` для адаптивного розподілу ширини.

## Де в коді
- Головний контейнер і вкладки:
  - `views/app_view.py:363`
  - `views/app_view.py:366`
  - `views/app_view.py:369`
- Адаптивна сітка Dashboard:
  - `views/app_view.py:61`
  - `views/app_view.py:62`
  - `views/app_view.py:63`
  - `views/app_view.py:102`
  - `views/app_view.py:148`
- Розташування елементів форми через `grid`:
  - `views/participants_view.py:38`
  - `views/participants_view.py:56`
  - `views/rounds_view.py:24`
  - `views/rounds_view.py:39`
- Розтягування таблиць і скролів:
  - `views/participants_view.py:68`
  - `views/participants_view.py:86`
  - `views/participants_view.py:87`
  - `views/scores_view.py:119`
  - `views/scores_view.py:137`

## Як це працює
1. Вікно має мінімальний розмір (`views/app_view.py:347`), тому layout не “ламається” при стисканні.
2. `Notebook` і основні фрейми мають `fill=tk.BOTH, expand=True`, отже займають доступний простір.
3. Усередині фреймів `grid(..., sticky=...)` задає точне вирівнювання контролів.
4. `columnconfigure(..., weight=...)` у Dashboard дає пропорційне розтягування колонок.

## Індивідуальне завдання 3
### Як вирівняти текст вліво
- Для `grid`: `sticky="w"` (приклад: `views/participants_view.py:38`).
- Для `pack`: `anchor="w"` (приклад: `views/app_view.py:121`).
- Для текстових віджетів/лейблів: `justify="left"` (приклад: `views/app_view.py:161`).

### Як замінити `pack` на `grid` (приклад)
Було:
```python
frame.pack(fill=tk.BOTH, expand=True)
```
Стає:
```python
parent.grid_rowconfigure(0, weight=1)
parent.grid_columnconfigure(0, weight=1)
frame.grid(row=0, column=0, sticky="nsew")
```

### Основні параметри `grid`
- `row`, `column` — позиція.
- `rowspan`, `columnspan` — об’єднання.
- `sticky` — притискання (`n/s/e/w`).
- `padx`, `pady`, `ipadx`, `ipady` — відступи.

### Основні параметри `pack`
- `side` — сторона (`LEFT/RIGHT/TOP/BOTTOM`).
- `fill` — напрямок розтягування (`X/Y/BOTH`).
- `expand` — чи займати вільний простір.
- `anchor` — вирівнювання.
- `padx`, `pady` — зовнішні відступи.

