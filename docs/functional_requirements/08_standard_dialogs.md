# 8. Використання стандартних діалогових вікон

## Що реалізовано
Використані стандартні діалоги Tkinter:
- `messagebox` (`showinfo/showwarning/showerror/askyesno`);
- `filedialog` (`askopenfilename/asksaveasfilename`).

## Де в коді
- Імпорт:
  - `controllers/app_controller.py:7`
- Підтвердження (`askyesno`):
  - `controllers/app_controller.py:662`
  - `controllers/app_controller.py:765`
  - `controllers/app_controller.py:865`
- Інформаційні:
  - `controllers/app_controller.py:680`
  - `controllers/app_controller.py:707`
  - `controllers/app_controller.py:826`
  - `controllers/app_controller.py:833`
  - `controllers/app_controller.py:844`
  - `controllers/app_controller.py:862`
  - `controllers/app_controller.py:916`
- Попередження:
  - `controllers/app_controller.py:943`
- Помилки:
  - `controllers/app_controller.py:85`
  - `controllers/app_controller.py:890`
  - `controllers/app_controller.py:914`
  - `controllers/app_controller.py:952`
- Вибір файлу:
  - `controllers/app_controller.py:876`
- Збереження файлу:
  - `controllers/app_controller.py:919`

## Як це працює
1. Контролер запускає потрібний діалог у момент дії користувача (видалення, збереження, відкриття).
2. Для `askyesno` обробляється `True/False` перед виконанням операції.
3. Для `filedialog` шлях перевіряється: якщо порожній, операція скасовується.

## Індивідуальне завдання 8: де у проєкті використовуються стандартні діалоги
Найконцентрованіше місце: `controllers/app_controller.py`.

- Повідомлення/помилки/підтвердження: `messagebox.*`
- Вибір файлу: `filedialog.askopenfilename(...)`
- Вибір шляху збереження: `filedialog.asksaveasfilename(...)`

Тобто стандартні діалоги використовуються як для UX-підтверджень, так і для файлових операцій.

