# 4. Заголовок та центрування головного вікна

## Що реалізовано
Головне вікно має локалізований заголовок, початковий розмір, мінімальний розмір і кастомне центрування (з вертикальним офсетом).

## Де в коді
- Створення `Tk`:
  - `main.py:11`
- Заголовок:
  - `views/app_view.py:346`
  - `views/app_view.py:408` (оновлення після зміни мови)
- Розмір і мінімальний розмір:
  - `views/app_view.py:347`
  - `views/app_view.py:348`
  - `utils/constants.py:36`
  - `utils/constants.py:38`
- Відкладене центрування після побудови UI:
  - `views/app_view.py:389`
- Формула центрування:
  - `views/app_view.py:391`
  - `views/app_view.py:396`
  - `views/app_view.py:398`
  - `views/app_view.py:399`

## Як це працює
1. Спочатку виставляється розмір вікна (`views/app_view.py:348`).
2. Після повної побудови інтерфейсу викликається `after_idle(...)`, щоб центр рахувався по фактичному вікну (`views/app_view.py:389`).
3. Координати `x` і `y` обчислюються відносно розміру екрану (`views/app_view.py:393`-`views/app_view.py:399`).
4. `y_offset` дає можливість зсунути вікно трохи вище центру (`views/app_view.py:397`).

## Індивідуальне завдання 4
### Як виконується центрування
```python
screen_width = self.root.winfo_screenwidth()
screen_height = self.root.winfo_screenheight()
x = (screen_width - width) // 2
y = (screen_height - height) // 2
self.root.geometry(f"{width}x{height}+{x}+{y}")
```

### Як перемістити вікно у лівий верхній кут
```python
self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+0+0")
```
Або в центр-методі примусово:
```python
x = 0
y = 0
self.root.geometry(f"{width}x{height}+{x}+{y}")
```

