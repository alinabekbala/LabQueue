# LabQueue — запись на защиту лабораторных

Учебный веб-проект (СРС 1, «Разработка веб-приложений», КазНУ). Автор: Бекбала А.Е., группа: Компьютерная инженерия 23-03, курс: 4.
Преподаватель: Иманбек Р.К.

Сервис помогает записываться на слоты защиты лабораторных работ и вести учёт результатов:
преподаватель создаёт слоты, студент записывается и прикладывает ссылку на репозиторий,
преподаватель выставляет статус («Ожидает защиты», «Зачтено», «На доработку»).

## Возможности

- Регистрация, вход и выход (встроенный `django.contrib.auth`, свои страницы и формы).
- Две роли: **студент** и **преподаватель** (`is_staff`).
- Слоты: просмотр с фильтром по дисциплине; создание, редактирование, удаление — только преподаватель.
- Записи на защиту: полный CRUD. Студент видит и правит только свои записи, преподаватель — все и меняет статус.
- Серверная валидация: лимит мест, ссылка только на github.com / gitlab.com, номер лабы 1–20,
  ФИО из двух слов, запрет дубля записи, запрет слота в прошлом.
- Админ-панель Django для дисциплин и преподавателей.
- Сессии и cookies (ЛЗ 8): запоминание фильтра, недавние слоты, автозаполнение формы, тёмная тема, «запомнить меня», страница `/state/`. Подробности в [docs/LAB8.md](docs/LAB8.md).
- Динамические компоненты и события (ЛЗ 9): partial-карточки, `inclusion_tag`, свой фильтр шаблона, компоненты по роли, JSON-счётчик мест, смена статуса без перезагрузки. Подробности в [docs/LAB9.md](docs/LAB9.md).
- Списки данных (ЛЗ 10): поиск, фильтры, сортировка по колонкам и пагинация для слотов и записей, индексы. Подробности в [docs/LAB10.md](docs/LAB10.md).
- Клиентская интерактивность (ЛЗ 11): списки, удаление и проверка записи через fetch/AJAX без перезагрузки страницы. Подробности в [docs/LAB11.md](docs/LAB11.md).
- Безопасность (ЛЗ 12): анализ уязвимостей и защитные механизмы Django (XSS, SQL Injection, CSRF, доступ, CSP). Подробности в [docs/LAB12.md](docs/LAB12.md).
- 187 автотестов, покрытие кода 96%.

## Запуск (Windows, PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo      # демо-данные и тестовые пользователи
python manage.py runserver
```

Открыть http://127.0.0.1:8000/

| Роль | Логин | Пароль |
|---|---|---|
| Преподаватель | `teacher` | `teacher12345` |
| Студент | `student` | `student12345` |

(Только для демонстрации. Секретный ключ берётся из переменной окружения `DJANGO_SECRET_KEY`.)

Тесты: `python manage.py test`

## Тесты

Запуск всех тестов одной командой: `python manage.py test`

Отчёт о покрытии:

```powershell
coverage run manage.py test
coverage report
```

Для сценарных тестов один раз: `pip install playwright` и `playwright install chromium` (без Playwright они пропускаются).

Виды тестов:

- **Unit**: `ModelTests`, `FormTests` (main/tests.py)
- **Integration**: `ViewTests`, test_lists, test_security (Client + БД)
- **Scenario (e2e)**: main/test_scenarios.py (браузер Playwright)

Результат: 187 тестов, покрытие 96%.

## Структура проекта

```
manage.py                 запуск команд Django
mysite/
  settings.py             настройки (БД SQLite, приложения, язык, часовой пояс, вход)
  urls.py                 корневые маршруты: /admin/ и include('main.urls')
main/
  models.py               модели = таблицы БД (ORM)
  migrations/             история схемы БД (0001_initial.py)
  forms.py                формы и серверная валидация
  views.py                логика обработки запросов (CRUD, права)
  urls.py                 маршруты приложения
  admin.py                регистрация моделей в админке
  tests.py, test_state.py автотесты
  state.py                имена ключей сессии и cookies (ЛЗ 8)
  filters.py              формы поиска, фильтров и сортировки списков (ЛЗ 10)
  templatetags/slot_tags.py  свои теги и фильтры шаблонов (ЛЗ 9, ЛЗ 10)
  static/main/js/dynamic.js  события, fetch и AJAX (ЛЗ 9, ЛЗ 11)
  context_processors.py   передаёт тему оформления во все шаблоны
  management/commands/seed_demo.py   демо-данные
  templates/main/         HTML-шаблоны (все наследуют base.html)
  static/main/css/        стили
docs/er-diagram.mmd       ER-диаграмма (Mermaid)
```

## Как работает запрос

`браузер → mysite/urls.py → main/urls.py → main/views.py → models.py (ORM → SQLite) → шаблон .html → ответ`

## ER-диаграмма

![ER-диаграмма](docs/er-diagram.png)

Исходный код диаграммы (Mermaid, он же в `docs/er-diagram.mmd`):

```mermaid
erDiagram
    SUBJECT ||--o{ LABSLOT : "1 : N  имеет слоты"
    TEACHER ||--o{ LABSLOT : "1 : N  ведёт слоты"
    LABSLOT ||--o{ SUBMISSION : "1 : N  принимает записи"
    USER |o--o{ SUBMISSION : "1 : N  оставляет записи"

    SUBJECT {
        int id PK
        string title
        string code
        text description
    }
    TEACHER {
        int id PK
        string full_name
        string email
        string telegram_chat_id
    }
    LABSLOT {
        int id PK
        int subject_id FK
        int teacher_id FK
        datetime date_time
        string classroom
        int max_students
    }
    SUBMISSION {
        int id PK
        int slot_id FK
        int student_id FK
        string student_name
        string group_name
        int lab_number
        string github_url
        string status
        datetime created_at
    }
    USER {
        int id PK
        string username
        string email
        bool is_staff
    }
```

## Модель данных

- `Subject` 1—N `LabSlot`, `Teacher` 1—N `LabSlot`, `LabSlot` 1—N `Submission`, `User` 1—N `Submission`.
- Внешние ключи с `on_delete=CASCADE` (удаление слота удаляет записи на него);
  у `Submission.student` — `SET_NULL`, чтобы запись не терялась при удалении пользователя.
- Ограничения: `PositiveIntegerField` + `MinValueValidator`/`MaxValueValidator`, `choices` для статуса,
  `auto_now_add` для даты записи.
