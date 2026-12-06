# Система управления резюме и вакансиями для кадровых агентств

Прототип (MVP) к курсовой работе по дисциплине «Архитектура клиент-серверных приложений»
(РТУ МИРЭА, кафедра ИиППО). Тема 17: разработка архитектуры системы управления резюме
и вакансиями для кадровых агентств.

Система построена по микросервисной архитектуре: три сервиса на FastAPI, у каждого своя
база PostgreSQL, единая точка входа — API-шлюз Nginx, клиентское приложение — React SPA.

![Диаграмма компонентов](docs/figures/components.png)

## Стек

| Слой | Технологии |
|---|---|
| Серверная часть | Python 3.11, FastAPI, SQLAlchemy 2.0, Pydantic, python-jose (JWT), bcrypt |
| Базы данных | PostgreSQL 15 — по одной на сервис (`auth_db`, `resume_db`, `vacancy_db`) |
| Клиент | React 18, TypeScript, Vite, React Router, axios |
| Инфраструктура | Docker, Docker Compose, Nginx, GitHub Actions |
| Диаграммы | PlantUML (исходники в `docs/diagrams`): UML, DFD, ER |

## Сервисы и маршрутизация

| Префикс | Сервис | Назначение |
|---|---|---|
| `/api/auth/*` | Auth Service | регистрация, вход, JWT, роли `candidate` / `recruiter` / `admin`, блокировка пользователей |
| `/api/resumes/*` | Resume Service | резюме и навыки, поиск кандидатов по навыкам, городу, стажу, зарплате |
| `/api/vacancies/*`, `/api/applications/*` | Vacancy Service | вакансии, отклики и их статусы |
| `/` | frontend | статическая сборка React |

Токен JWT (HS256) проверяется каждым сервисом самостоятельно по общему секрету — без
обращения к Auth Service. Сервисы не обращаются к чужим базам: связи между ними идут
только через идентификаторы в запросах.

## Быстрый старт

Требуется Docker Desktop (или Docker Engine с плагином Compose).

```bash
git clone <URL репозитория>
cd recruitment-system
docker compose up --build
```

После запуска восьми контейнеров:

- клиентское приложение — http://localhost
- Swagger UI сервисов — http://localhost/api/auth/docs, http://localhost/api/resumes/docs, http://localhost/api/vacancies/docs
- администратор — `admin@example.com` / `change-me-in-production` (задаётся в `docker-compose.yml`)
- базы данных для DBeaver/psql — `localhost:5433` (auth_db), `5434` (resume_db), `5435` (vacancy_db), пользователь и пароль `postgres`

Остановить: `docker compose down`; вместе с данными — `docker compose down -v`.

### Если `npm install` в контейнере идёт слишком долго

Соберите статику на хосте и используйте образ без сборки:

```bash
cd frontend && npm install && npm run build && cd ..
mv frontend/Dockerfile frontend/Dockerfile.build
mv frontend/Dockerfile.prebuilt frontend/Dockerfile
docker compose up --build
```

## Проверка

Модульные тесты (SQLite, PostgreSQL не нужен):

```bash
cd services/auth && pip install -r requirements.txt pytest httpx && pytest -v
```

Аналогично для `services/resume` и `services/vacancy` — всего 14 тестов.

Сквозной сценарий через API-шлюз (регистрация → резюме → вакансия → поиск → отклик →
повторный отклик 409 → статус `invited` → отказы 401/403):

```bash
./scripts_e2e.sh http://localhost
```

## Структура репозитория

```
recruitment-system/
├── docker-compose.yml        # 8 контейнеров: nginx, frontend, 3 сервиса, 3 базы
├── nginx/nginx.conf          # маршрутизация по префиксам
├── services/
│   ├── auth/                 # каждый сервис: app/{models,schemas,repositories,services,routers}
│   ├── resume/               #   + dependencies.py (сессия БД, JWT, роли), tests/
│   └── vacancy/
├── frontend/                 # Vite + React + TypeScript
├── docs/
│   ├── diagrams/             # исходники диаграмм (PlantUML, .puml) и общий стиль
│   └── figures/              # готовые изображения диаграмм
├── scripts_e2e.sh            # сквозной сценарий проверки
└── .github/workflows/ci.yml  # тесты трёх сервисов + сборка образов
```

Внутри сервиса — паттерны MVC (models / routers / services), Repository, DTO
(Pydantic-модели) и Dependency Injection (`Depends` FastAPI).

## Диаграммы

Исходники всех диаграмм — в `docs/diagrams/*.puml` (общий стиль — `_style.iuml`),
готовые изображения — в `docs/figures`. Перерисовка (нужны Java и Graphviz):

```bash
cd docs/diagrams
java -jar plantuml.jar -tpng -charset UTF-8 fig_*.puml
```

Рисунок 2.3 в отчёте составлен из двух диаграмм — `fig_2_3a_sequence_apply` и
`fig_2_3b_sequence_search`.

## Масштабирование

Сервисы не хранят состояние, поэтому дополнительные экземпляры запускаются штатно:

```bash
docker compose up --scale resume-service=3
```

## Лицензия

MIT — см. `LICENSE`.
