# Экзаменационная документация по лабораторным работам

Документ описывает четыре лабораторные работы, подготовленные для сдачи:

- Docker: `labs/docker/solution`
- CI/CD: `labs/ci-cd`
- Kafka: `labs/kafka/solution`
- Circuit Breaker: `labs/circuit-breaker/solution`

Цель документа - не только показать, как запустить проекты, но и подготовить ответы на вопросы преподавателя: зачем выбраны такие компоненты, как они работают внутри, какие есть trade-off, какие ошибки возможны и как их диагностировать.

## Общая картина

Все четыре лабораторные связаны общей темой cloud computing и backend-инфраструктуры:

- Docker-лаба показывает упаковку приложения и базы данных в контейнеры.
- CI/CD-лаба показывает автоматическую проверку качества кода и сборку Docker-образа.
- Kafka-лаба показывает микросервисную и событийную архитектуру.
- Circuit Breaker-лаба показывает устойчивость клиента при проблемах внешней HTTP-интеграции.

Если кратко объяснять преподавателю:

> Я сделал четыре лабораторные: контейнеризированный Todo API с PostgreSQL, CI/CD pipeline для Flask Calculator API, Kafka-систему для обработки оценок студентов и Circuit Breaker для HTTP-интеграций. Везде есть Docker/Compose, инструкции запуска, проверки и GitHub Actions workflow, который автоматически валидирует выбранный комплект лабораторных.

## Быстрые команды проверки

Из корня репозитория:

```bash
# CI/CD lab
cd labs/ci-cd
python -m pip install -r requirements.txt
python -m flake8 --config=.flake8 app.py test_app.py
python -m pytest -v --cov=app --cov-fail-under=50
docker build -t ci-cd-calculator:local .

# Docker lab
cd ../docker/solution
cp .env.example .env
docker compose config
docker compose up --build

# Kafka lab
cd ../../kafka/solution
docker compose config
docker compose up --build

# Circuit Breaker lab
cd ../../circuit-breaker/solution
python -m pip install -r requirements.txt
python -m pytest -v
docker compose config
docker compose up --build
```

Остановить Docker Compose:

```bash
docker compose down
```

Остановить и удалить volume с данными:

```bash
docker compose down -v
```

## GitHub Actions

Для выбранных лабораторных добавлен workflow:

```text
.github/workflows/labs-exam-ci.yml
```

Он запускается при push/pull request в `master`, если менялись выбранные лабораторные или сам workflow.

Что проверяется:

- CI/CD lab: установка зависимостей, flake8, pytest, coverage не ниже 50%, Docker build.
- Docker lab: `docker compose config`, Docker build API-образа.
- Kafka lab: `docker compose config`, Docker build API Service и Data Service.
- Circuit Breaker lab: pytest, Docker build client/server.

Смысл такого workflow: преподавателю можно показать, что успех не "нарисован" руками, а проверяется автоматикой в GitHub.

## Лабораторная 1. Docker

### Где находится

```text
labs/docker/solution
```

Основные файлы:

```text
labs/docker/solution/
├── app/
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── db/
│   └── init.sql
├── .env.example
├── docker-compose.yml
└── README.md
```

### Что реализовано

Реализован Todo API:

- backend: FastAPI;
- база данных: PostgreSQL;
- API контейнер: `api`;
- DB контейнер: `db`;
- сеть: `todo-network`;
- volume: `todo-db-data`;
- наружу опубликован только API на `localhost:8000`;
- PostgreSQL не имеет внешнего `ports`, поэтому доступен только внутри Docker-сети.

### Архитектура

```mermaid
flowchart LR
    user["Пользователь / curl / Postman"] -->|"HTTP :8000"| api["api container\nFastAPI Todo API"]
    api -->|"DATABASE_URL\ndb:5432"| db["db container\nPostgreSQL"]
    db --> volume["todo-db-data volume"]
    api --- network["todo-network bridge"]
    db --- network
```

### API

Сервис предоставляет CRUD для задач:

| Метод | Endpoint | Назначение |
| --- | --- | --- |
| `GET` | `/health` | Проверка доступности API и БД |
| `GET` | `/tasks` | Получить список задач |
| `POST` | `/tasks` | Создать задачу |
| `PATCH` | `/tasks/{task_id}` | Частично обновить задачу |
| `DELETE` | `/tasks/{task_id}` | Удалить задачу |

Модель задачи:

```json
{
  "id": 1,
  "title": "Prepare lab",
  "description": "Docker compose demo",
  "priority": 2,
  "completed": false
}
```

Ограничения:

- `title`: обязательный, 1-120 символов;
- `description`: до 500 символов;
- `priority`: от 1 до 5;
- `completed`: boolean.

### Запуск и демонстрация

```bash
cd labs/docker/solution
cp .env.example .env
docker compose up --build
```

Проверка health:

```bash
curl http://localhost:8000/health
```

Создание задачи:

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d "{\"title\":\"Prepare lab\",\"description\":\"Docker compose demo\",\"priority\":2}"
```

Список задач:

```bash
curl http://localhost:8000/tasks
```

Обновление:

```bash
curl -X PATCH http://localhost:8000/tasks/1 \
  -H "Content-Type: application/json" \
  -d "{\"completed\":true}"
```

Удаление:

```bash
curl -X DELETE http://localhost:8000/tasks/1
```

### Как работает код

В `app/main.py`:

- `FastAPI(title="Docker Lab Todo API")` создает HTTP-приложение.
- `DATABASE_URL` берется из переменной окружения.
- `get_connection()` открывает соединение с PostgreSQL через `psycopg`.
- `ensure_schema()` на старте создает таблицу `tasks`, если ее еще нет.
- Pydantic-модели валидируют входные данные:
  - `TaskCreate`;
  - `TaskUpdate`;
  - `Task`.
- SQL-запросы используют параметризованные значения `%s`, чтобы не собирать пользовательские значения строковой конкатенацией.

Важно: в `PATCH` динамически собирается список обновляемых колонок, но имена колонок берутся не из пользовательской строки напрямую, а из Pydantic-модели `TaskUpdate`. Поэтому набор колонок ограничен полями модели.

### Dockerfile

Dockerfile приложения:

- берет базовый образ Python;
- копирует `requirements.txt`;
- устанавливает зависимости;
- копирует код приложения;
- запускает Uvicorn/FastAPI;
- открывает порт `8000`.

Основная идея Dockerfile: образ должен собираться из исходников и зависимостей, а не зависеть от локального состояния компьютера.

### Docker Compose

В `docker-compose.yml` описаны два сервиса.

`api`:

- собирается из `./app`;
- получает переменные окружения из `.env`;
- публикует порт `8000:8000`;
- зависит от `db` с условием `service_healthy`;
- подключен к `todo-network`.

`db`:

- использует `postgres:16-alpine`;
- получает настройки из `.env`;
- хранит данные в `todo-db-data`;
- выполняет `db/init.sql` при первом создании volume;
- имеет healthcheck через `pg_isready`;
- не публикует порт наружу.

### Теория Docker

Docker - платформа контейнеризации. Она позволяет упаковать приложение с зависимостями в образ и запускать его в изолированном контейнере.

Ключевые термины:

- Image/образ - неизменяемый шаблон, из которого создаются контейнеры.
- Container/контейнер - запущенный экземпляр образа.
- Dockerfile - инструкция сборки образа.
- Layer/слой - результат отдельной инструкции Dockerfile, кэшируется Docker.
- Registry - хранилище образов, например Docker Hub или GitHub Container Registry.
- Volume - управляемое Docker-хранилище для данных, живущее отдельно от контейнера.
- Network - виртуальная сеть Docker, через которую контейнеры общаются по DNS-именам сервисов.
- Port forwarding - проброс порта с хоста внутрь контейнера, например `8000:8000`.

### Контейнер против виртуальной машины

Виртуальная машина включает полноценную гостевую ОС и виртуализирует железо. Контейнер разделяет ядро ОС хоста, но изолирует процессы, файловую систему, сеть и переменные окружения.

Контейнеры легче, быстрее стартуют и удобны для доставки backend-сервисов, но не являются полной заменой VM в задачах, где нужна полноценная изоляция ОС.

### Dockerfile: основные инструкции

- `FROM` - базовый образ.
- `WORKDIR` - рабочая директория внутри образа.
- `COPY` - копирует файлы с хоста в образ.
- `RUN` - выполняется на этапе сборки образа.
- `CMD` - команда по умолчанию при запуске контейнера.
- `ENTRYPOINT` - фиксированная точка входа контейнера.
- `EXPOSE` - документирует порт внутри контейнера.
- `ENV` - задает переменную окружения в образе/контейнере.

Разница `RUN`, `CMD`, `ENTRYPOINT`:

- `RUN` выполняется при `docker build` и создает слой образа.
- `CMD` выполняется при `docker run`, но может быть переопределен.
- `ENTRYPOINT` тоже выполняется при `docker run`, но обычно фиксирует исполняемый файл, а `CMD` задает аргументы.

### Docker Compose: теория

Docker Compose нужен для описания многоконтейнерной системы в YAML.

Он решает задачи:

- запуск нескольких сервисов одной командой;
- создание общей сети;
- настройка volume;
- передача переменных окружения;
- описание зависимостей между сервисами;
- healthcheck;
- сборка локальных образов.

Почему в Docker-лабе используется Compose: API и база данных должны запускаться вместе, но в разных контейнерах.

### Почему база без `ports`

По требованиям наружу должен быть доступен только API. PostgreSQL нужен только backend-приложению. Если открыть БД наружу, увеличивается поверхность атаки: к ней сможет подключаться не только API, но и внешний клиент.

Контейнер `api` обращается к БД по имени сервиса:

```text
db:5432
```

Это работает за счет DNS внутри Docker network.

### Volume

Если удалить контейнер PostgreSQL без volume, данные пропадут. Volume отделяет жизненный цикл данных от жизненного цикла контейнера.

В лабораторной:

```yaml
volumes:
  - todo-db-data:/var/lib/postgresql/data
```

Данные PostgreSQL сохраняются в volume `todo-db-data`.

### Healthcheck

Healthcheck проверяет, что сервис не просто запущен как процесс, а реально готов принимать запросы.

Для PostgreSQL:

```yaml
healthcheck:
  test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER} -d $${POSTGRES_DB}"]
```

API стартует после того, как БД стала healthy:

```yaml
depends_on:
  db:
    condition: service_healthy
```

### Что могут спросить по Docker

**Почему приложение и БД в разных контейнерах?**
Это разделение ответственности. API и БД имеют разные зависимости, разные lifecycle, разные требования к хранению данных. Так проще обновлять, масштабировать и диагностировать систему.

**Почему PostgreSQL не проброшен наружу?**
По требованиям наружу доступен только API. База нужна только внутри Docker-сети. Это безопаснее.

**Что делает volume?**
Сохраняет данные PostgreSQL независимо от удаления контейнера.

**Что такое bridge network?**
Это виртуальная сеть Docker, где контейнеры могут обращаться друг к другу по именам сервисов.

**Чем образ отличается от контейнера?**
Образ - шаблон. Контейнер - запущенный экземпляр образа.

**Где лежат пароли?**
В `.env`, а в git хранится только `.env.example`. В реальном production секреты лучше хранить в secret manager или переменных окружения CI/CD.

**Почему используется healthcheck?**
Чтобы API не пытался подключиться к БД до ее готовности.

**Что будет при `docker compose down -v`?**
Compose остановит контейнеры и удалит volume, значит данные БД будут потеряны.

## Лабораторная 2. CI/CD

### Где находится

```text
labs/ci-cd
```

Основные файлы:

```text
labs/ci-cd/
├── .dockerignore
├── .flake8
├── .github/workflows/ci-cd.yml
├── .gitlab-ci.yml
├── Dockerfile
├── app.py
├── requirements.txt
├── test_app.py
└── README.MD
```

В корне репозитория для реального GitHub Actions также есть:

```text
.github/workflows/labs-exam-ci.yml
```

### Что реализовано

Реализован Flask Calculator API и CI/CD pipeline.

API содержит:

- `GET /health`;
- `POST /add`;
- `POST /subtract`;
- `POST /multiply`;
- `POST /divide`;
- `POST /power`;
- `POST /sqrt`.

Pipeline проверяет:

- установку зависимостей;
- lint через flake8;
- тесты через pytest;
- coverage через pytest-cov;
- Docker build;
- учебный Docker push через secrets в workflow лабораторной.

### Архитектура pipeline

```mermaid
flowchart LR
    push["push / pull request"] --> checkout["actions/checkout"]
    checkout --> deps["Install dependencies"]
    deps --> lint["flake8 lint"]
    deps --> tests["pytest + coverage"]
    lint --> docker["docker build"]
    tests --> docker
    docker --> result["CI result"]
```

В учебном `labs/ci-cd/.github/workflows/ci-cd.yml` jobs разделены так:

- `build`;
- `lint`;
- `test`;
- `docker_build`;
- `docker_push`.

В корневом `.github/workflows/labs-exam-ci.yml` CI/CD-лаба проверяется отдельным job `ci-cd-lab`.

### Запуск локально

```bash
cd labs/ci-cd
python -m pip install -r requirements.txt
python -m flake8 --config=.flake8 app.py test_app.py
python -m pytest -v --cov=app --cov-report=term --cov-report=xml --cov-fail-under=50
docker build -t ci-cd-calculator:local .
```

Запуск API:

```bash
python app.py
```

Проверка:

```bash
curl http://localhost:5000/health

curl -X POST http://localhost:5000/add \
  -H "Content-Type: application/json" \
  -d "{\"a\":2,\"b\":3}"
```

### Как работает Flask API

В `app.py`:

- создается Flask-приложение `app = Flask(__name__)`;
- бизнес-логика вынесена в чистые функции:
  - `add`;
  - `subtract`;
  - `multiply`;
  - `divide`;
  - `power`;
  - `sqrt`;
- endpoints читают JSON через `request.get_json()`;
- при ошибке возвращается HTTP `400`;
- при успехе возвращается JSON с `result`.

Почему хорошо, что бизнес-логика вынесена в функции:

- ее можно тестировать отдельно без HTTP;
- endpoints остаются тонкими;
- проще понять, где ошибка: в математике или в HTTP-слое.

### Тесты

В `test_app.py` есть:

- unit-тесты математических функций;
- тесты ошибок, например деление на ноль и корень из отрицательного числа;
- тесты Flask endpoints через `app.test_client()`;
- проверки status code и JSON-ответов.

Unit test проверяет отдельную функцию без внешних зависимостей.

Интеграционный тест проверяет взаимодействие нескольких частей, например Flask endpoint + JSON parsing + бизнес-функция.

В этой лабораторной тесты endpoint ближе к lightweight integration tests, потому что они проверяют HTTP-слой через тестовый клиент Flask.

### Coverage

Coverage показывает, какая доля строк кода была выполнена тестами.

Команда:

```bash
pytest --cov=app --cov-report=term --cov-report=xml --cov-fail-under=50
```

Что значит:

- `--cov=app` - измерять покрытие модуля `app`;
- `--cov-report=term` - вывести отчет в терминал;
- `--cov-report=xml` - создать `coverage.xml`;
- `--cov-fail-under=50` - упасть, если coverage ниже 50%.

Важно: высокий coverage не гарантирует отсутствие багов. Он лишь показывает, что код был выполнен тестами. Плохие тесты могут покрыть строки, но не проверить правильное поведение.

### Linter

flake8 проверяет стиль и часть типичных ошибок:

- слишком длинные строки;
- неиспользуемые импорты;
- синтаксические проблемы;
- нарушения PEP8;
- потенциально опасные или неаккуратные конструкции.

Конфиг:

```text
labs/ci-cd/.flake8
```

Почему linter нужен в CI: он делает качество кода воспроизводимым. Не нужно вручную спорить о стиле: pipeline либо проходит, либо нет.

### Docker build в CI

Docker build в pipeline проверяет, что приложение реально можно собрать в образ.

Даже если тесты прошли, Docker build может упасть, если:

- забыли добавить файл в build context;
- ошибка в Dockerfile;
- dependency не устанавливается;
- неправильная команда запуска;
- `.dockerignore` исключил нужный файл.

### Docker push

В учебном workflow `labs/ci-cd/.github/workflows/ci-cd.yml` есть job `docker_push`.

Он:

- запускается только на push в `master` или `main`;
- логинится в Docker Hub через secrets;
- собирает и пушит образ с тегами:
  - `${{ github.sha }}`;
  - `latest`.

Почему push не должен выполняться на каждом pull request:

- PR может быть из чужой ветки или fork;
- секреты не должны раскрываться непроверенному коду;
- registry не должен засоряться образами из каждого PR.

### Теория CI/CD

CI - Continuous Integration, непрерывная интеграция. Основная идея: каждый push или pull request автоматически проверяется.

CD может означать:

- Continuous Delivery - код автоматически готовится к релизу, но выкладка может подтверждаться вручную.
- Continuous Deployment - успешный pipeline автоматически выкладывает код в окружение.

В этой лабораторной реализована CI-часть и учебная часть delivery через сборку/push Docker-образа.

### GitHub Actions: основные понятия

- Workflow - YAML-файл в `.github/workflows`.
- Event - событие, которое запускает workflow: `push`, `pull_request`, `workflow_dispatch`.
- Job - набор шагов, выполняющихся на runner.
- Step - отдельное действие или shell-команда.
- Runner - машина, где выполняется job, например `ubuntu-latest`.
- Action - переиспользуемый шаг, например `actions/checkout@v4`.
- Artifact - файл, сохраняемый после workflow, например `coverage.xml`.
- Secret - секретное значение, доступное workflow безопасно.

### Почему workflow внутри `labs/ci-cd/.github/workflows` учебный

GitHub Actions запускает workflows только из корневой папки:

```text
.github/workflows
```

Файл внутри `labs/ci-cd/.github/workflows/ci-cd.yml` нужен как учебный пример для лабораторной. Реальная проверка репозитория идет через:

```text
.github/workflows/labs-exam-ci.yml
```

### Что могут спросить по CI/CD

**Что такое CI?**
Автоматическая проверка каждого изменения: установка зависимостей, сборка, тесты, линтер.

**Что такое CD?**
Автоматическая подготовка или выкладка релиза. В лабораторной это сборка и возможный push Docker-образа.

**Почему pipeline должен падать при coverage ниже 50%?**
Это требование качества. Если тестов недостаточно, изменение не должно считаться успешно проверенным.

**Зачем нужны artifacts?**
Чтобы сохранить результаты job после завершения pipeline, например `coverage.xml`.

**Чем job отличается от step?**
Job - большая единица работы на runner. Step - команда или action внутри job.

**Что такое secret?**
Защищенная переменная, например Docker Hub token. Ее нельзя хранить в коде.

**Почему Docker image тегируется SHA коммита?**
SHA делает образ привязанным к конкретной версии исходного кода. Это улучшает воспроизводимость и откаты.

**Почему нужен lint отдельно от тестов?**
Тесты проверяют поведение, lint проверяет качество и стиль кода. Это разные классы проблем.

**Что будет, если тесты не проходят?**
Pipeline падает, следующие зависимые jobs не должны считаться успешными.

## Лабораторная 3. Kafka

### Где находится

```text
labs/kafka/solution
```

Основные файлы:

```text
labs/kafka/solution/
├── api-service/
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── data-service/
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── db/
│   └── init.sql
├── docker-compose.yml
└── README.md
```

### Что реализовано

Реализована микросервисная система для оценок студентов:

- `api-service` - внешний HTTP API;
- `data-service` - consumer Kafka и API для чтения данных;
- `postgres` - база данных;
- `kafka` - брокер сообщений;
- `zookeeper` - координатор для Kafka-образа Confluent 7.6.1.

Данные:

- студент;
- группа;
- предмет;
- оценка.

База данных:

- `students`;
- `grades`;
- связь: `grades.student_id -> students.id`.

Отчеты:

- `top-students`;
- `subject-average`;
- `group-average`.

### Архитектура

```mermaid
flowchart LR
    user["Пользователь / curl / Postman"] -->|"HTTP :8000"| api["api-service\nFastAPI"]
    api -->|"produce event"| kafka["Kafka topic\nstudent-grades"]
    kafka -->|"consume event"| data["data-service\nKafkaConsumer + FastAPI"]
    data -->|"INSERT / SELECT"| db["PostgreSQL\nstudents + grades"]
    api -->|"HTTP внутри сети"| data
```

### Поток записи

1. Пользователь отправляет `POST /grades` в `api-service`.
2. `api-service` валидирует JSON через Pydantic `GradeEvent`.
3. `api-service` сериализует событие в JSON и отправляет его в Kafka topic `student-grades`.
4. `data-service` читает событие из Kafka.
5. `data-service` сохраняет студента в таблицу `students`.
6. `data-service` сохраняет оценку в таблицу `grades`.
7. Пользователь может выполнить поиск или получить отчет через `api-service`.

### Поток чтения

1. Пользователь вызывает `GET /grades` или `GET /reports/{report_name}` у `api-service`.
2. `api-service` делает внутренний HTTP-запрос в `data-service`.
3. `data-service` читает данные из PostgreSQL.
4. Ответ возвращается пользователю через `api-service`.

### API

`api-service`, внешний порт `8000`:

| Метод | Endpoint | Назначение |
| --- | --- | --- |
| `GET` | `/health` | Проверка API Service |
| `POST` | `/grades` | Добавить оценку через Kafka |
| `GET` | `/grades?student=...&subject=...` | Поиск оценок |
| `GET` | `/reports/top-students` | Топ студентов по средней оценке |
| `GET` | `/reports/subject-average` | Средняя оценка по предметам |
| `GET` | `/reports/group-average` | Средняя оценка по группам |

`data-service` наружу не опубликован. Он доступен только внутри Docker-сети.

### Запуск и демонстрация

```bash
cd labs/kafka/solution
docker compose up --build
```

Kafka стартует не мгновенно. Если первый запрос упал из-за подключения к Kafka, нужно подождать 20-30 секунд и повторить.

Добавление данных:

```bash
curl -X POST http://localhost:8000/grades \
  -H "Content-Type: application/json" \
  -d "{\"student_name\":\"Ivan Petrov\",\"group_name\":\"IKBO-01\",\"subject\":\"Math\",\"grade\":5}"

curl -X POST http://localhost:8000/grades \
  -H "Content-Type: application/json" \
  -d "{\"student_name\":\"Anna Smirnova\",\"group_name\":\"IKBO-01\",\"subject\":\"Math\",\"grade\":4}"

curl -X POST http://localhost:8000/grades \
  -H "Content-Type: application/json" \
  -d "{\"student_name\":\"Ivan Petrov\",\"group_name\":\"IKBO-01\",\"subject\":\"Cloud Computing\",\"grade\":5}"
```

Поиск:

```bash
curl "http://localhost:8000/grades?student=Ivan"
curl "http://localhost:8000/grades?subject=Math"
```

Отчеты:

```bash
curl http://localhost:8000/reports/top-students
curl http://localhost:8000/reports/subject-average
curl http://localhost:8000/reports/group-average
```

### Как работает `api-service`

В `api-service/main.py`:

- FastAPI принимает HTTP-запросы.
- `GradeEvent` описывает входные данные и валидирует:
  - имя студента;
  - группу;
  - предмет;
  - оценку от 1 до 5.
- `KafkaProducer` создается через `@lru_cache`, чтобы не пересоздавать producer на каждый запрос.
- `POST /grades` отправляет событие в Kafka и возвращает `202 Accepted`.
- `GET /grades` и `GET /reports/{report_name}` проксируют запросы в `data-service`.

Почему `202 Accepted`: запись еще не обязательно попала в БД в момент ответа. Событие принято и поставлено в очередь Kafka. Обработка происходит асинхронно.

### Как работает `data-service`

В `data-service/main.py`:

- на startup вызывается `ensure_schema()`;
- создается фоновый поток `threading.Thread`;
- поток запускает `KafkaConsumer`;
- consumer читает сообщения из topic `student-grades`;
- каждое событие сохраняется в PostgreSQL;
- HTTP API `data-service` умеет искать оценки и строить отчеты.

Важная часть: consumer работает в отдельном daemon-потоке, поэтому FastAPI может одновременно отдавать HTTP-запросы и читать Kafka.

### База данных

Таблица `students`:

```sql
CREATE TABLE students (
    id SERIAL PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    group_name VARCHAR(40) NOT NULL,
    UNIQUE(name, group_name)
);
```

Таблица `grades`:

```sql
CREATE TABLE grades (
    id SERIAL PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES students(id),
    subject VARCHAR(120) NOT NULL,
    grade INTEGER NOT NULL CHECK (grade BETWEEN 1 AND 5),
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);
```

Почему две таблицы:

- требования лабораторной: минимум две связанные таблицы;
- нормализация: студент хранится один раз, оценки ссылаются на него;
- можно агрегировать оценки по студенту и группе.

Почему есть `UNIQUE(name, group_name)`: один и тот же студент в одной группе не должен дублироваться как отдельная сущность.

### Отчеты

`top-students`:

- группировка по студенту;
- средняя оценка;
- сортировка по средней оценке;
- `LIMIT 10`.

`subject-average`:

- группировка по предмету;
- средняя оценка;
- количество оценок.

`group-average`:

- группировка по группе;
- средняя оценка;
- количество оценок.

### Теория Kafka

Kafka - распределенный брокер сообщений и event streaming platform. Он используется, когда нужно асинхронно передавать события между сервисами.

Ключевые сущности:

- Broker - сервер Kafka.
- Topic - логическая категория сообщений.
- Partition - часть topic, упорядоченный append-only log.
- Producer - отправляет сообщения в topic.
- Consumer - читает сообщения из topic.
- Consumer group - группа consumers, которые совместно читают topic.
- Offset - позиция consumer в partition.
- Message/Event - запись в Kafka.
- Key - ключ сообщения, влияет на выбор partition и порядок сообщений с одинаковым key.
- Value - полезная нагрузка сообщения.

### Почему Kafka, а не прямой HTTP

Прямой HTTP:

- сервис-отправитель зависит от доступности сервиса-получателя;
- если получатель упал, запрос может потеряться;
- высокая связность сервисов.

Kafka:

- отправитель публикует событие в broker;
- получатель читает событие, когда готов;
- сервисы слабее связаны;
- можно добавить новых consumers без изменения producer;
- события можно переобрабатывать с нужного offset.

Trade-off:

- система становится сложнее;
- появляется eventual consistency;
- нужно следить за offset, consumer lag, сериализацией и схемами сообщений.

### Topic и partition

Topic - именованный поток сообщений. Partition - физически упорядоченный лог внутри topic.

Порядок гарантируется только внутри одной partition. Если topic имеет несколько partitions, глобальный порядок по всему topic не гарантируется.

В лабораторной порядок не критичен, потому что оценки являются независимыми событиями.

### Offset

Offset - номер сообщения внутри partition.

Consumer group хранит, какие offset уже прочитаны. Если consumer перезапустится, он продолжит читать с сохраненного offset.

В коде:

```python
enable_auto_commit=True
auto_offset_reset="earliest"
```

`enable_auto_commit=True` означает, что Kafka client автоматически сохраняет offset.
`auto_offset_reset="earliest"` означает, что если offset для группы еще нет, чтение начинается с самых ранних сообщений.

### Consumer group

Consumer group позволяет масштабировать обработку.

Если в группе несколько consumers и topic имеет несколько partitions, Kafka распределит partitions между consumers. Одну partition внутри одной group одновременно читает только один consumer.

В лабораторной:

```text
KAFKA_GROUP_ID=grades-data-service
```

Это значит, что экземпляры `data-service` логически являются одной группой обработчиков.

### Delivery semantics

Основные варианты гарантий доставки:

- At most once - сообщение может потеряться, но не будет обработано дважды.
- At least once - сообщение не потеряется, но может быть обработано повторно.
- Exactly once - сообщение будет обработано ровно один раз в рамках поддерживаемой транзакционной модели.

В лабораторной фактически ближе к at least once, потому что consumer может обработать сообщение, а затем при сбое offset может быть не сохранен. В результате сообщение потенциально обработается повторно.

Чтобы защищаться от дублей в production, обычно используют:

- idempotency key;
- уникальный event id;
- уникальные constraints в БД;
- транзакционную обработку;
- ручной commit offset после успешной записи.

### Сериализация

В лабораторной сообщения сериализуются в JSON:

```python
value_serializer=lambda value: json.dumps(value).encode("utf-8")
```

Плюсы JSON:

- просто читать;
- удобно демонстрировать;
- не требует schema registry.

Минусы JSON:

- нет строгой схемы на уровне брокера;
- сложнее эволюционировать формат;
- больше размер сообщений, чем у бинарных форматов.

В production часто используют Avro, Protobuf или JSON Schema вместе со Schema Registry.

### Kafka listeners

В compose:

```yaml
KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://kafka:9092,PLAINTEXT_HOST://localhost:29092
```

Зачем два listener:

- `kafka:9092` - адрес для контейнеров внутри Docker-сети;
- `localhost:29092` - адрес для клиента на хост-машине при отладке.

Если advertised listener настроен неправильно, клиент может подключиться к broker, но получить от него недоступный адрес для дальнейшего общения.

### Zookeeper

В этой лабораторной используется Kafka-образ, которому нужен Zookeeper.

Zookeeper исторически использовался Kafka для:

- хранения metadata кластера;
- координации broker;
- отслеживания состояния.

В новых версиях Kafka есть KRaft mode без Zookeeper, но многие учебные и готовые Docker Compose примеры все еще используют связку Kafka + Zookeeper.

### Eventual consistency

После `POST /grades` API возвращает `202`, но данные могут появиться в `GET /grades` не мгновенно. Причина: запись идет асинхронно через Kafka.

Это называется eventual consistency: система не обязана стать согласованной мгновенно, но должна прийти к согласованному состоянию через короткое время.

### Что могут спросить по Kafka

**Зачем здесь Kafka?**
Чтобы отделить прием HTTP-запроса от записи в БД и показать событийную микросервисную архитектуру.

**Почему `POST /grades` возвращает 202?**
Потому что событие принято в очередь, а запись в БД выполняется асинхронно.

**Что такое topic?**
Именованный поток сообщений, например `student-grades`.

**Что такое consumer group?**
Группа consumers, которые совместно читают topic и делят partitions между собой.

**Что такое offset?**
Позиция consumer в partition.

**Почему возможны дубли?**
Если consumer записал данные в БД, но offset не был надежно зафиксирован до сбоя, сообщение может быть прочитано снова.

**Как бороться с дублями?**
Добавлять event id и idempotent обработку, уникальные constraints, ручной commit offset после успешной транзакции.

**Почему Data Service не опубликован наружу?**
Внешний вход один - API Service. Data Service является внутренним сервисом, чтобы не раскрывать лишний интерфейс.

**Почему API Service не пишет напрямую в БД?**
Чтобы разделить ответственность: API принимает команды и публикует события, Data Service владеет моделью чтения/записи в БД.

**Какие три отчета реализованы?**
Топ студентов, среднее по предметам, среднее по группам.

**Что будет, если Kafka недоступна?**
`POST /grades` не сможет отправить событие и вернет ошибку. В production добавляют retries, timeout, circuit breaker, outbox pattern.

## Лабораторная 4. Circuit Breaker

### Где находится

```text
labs/circuit-breaker/solution
```

Основные файлы:

```text
labs/circuit-breaker/solution/
├── client/
│   ├── Dockerfile
│   ├── __init__.py
│   ├── api_client.py
│   ├── circuit_breaker.py
│   └── main.py
├── server/
│   ├── Dockerfile
│   └── main.py
├── tests/
│   └── test_circuit_breaker.py
├── docker-compose.yml
├── requirements.txt
└── README.md
```

### Что реализовано

Реализована система из клиента и двух внешних HTTP-сервисов:

- `client` - FastAPI API, доступен снаружи на `localhost:8000`;
- `primary-server` - нестабильная интеграция, каждый третий запрос возвращает HTTP 500;
- `secondary-server` - стабильная интеграция.

В клиенте:

- есть класс `CircuitBreaker`;
- есть класс `ApiClient`;
- retry инкапсулирован внутри `ApiClient`;
- для `primary` и `secondary` созданы разные экземпляры `CircuitBreaker`;
- Circuit Breaker не singleton.

### Архитектура

```mermaid
flowchart LR
    user["Пользователь / curl"] -->|"GET /call/primary"| client["client\nFastAPI"]
    user -->|"GET /call/secondary"| client
    client -->|"ApiClient + retry + CircuitBreaker"| primary["primary-server\nможет отдавать 500"]
    client -->|"ApiClient + retry + CircuitBreaker"| secondary["secondary-server\nстабильный"]
```

### API

| Метод | Endpoint | Назначение |
| --- | --- | --- |
| `GET` | `/health` | Проверка клиента |
| `GET` | `/call/{integration_name}` | Вызвать `primary` или `secondary` |
| `GET` | `/circuits` | Посмотреть состояние circuit breakers |

Внешние server endpoints:

| Метод | Endpoint | Назначение |
| --- | --- | --- |
| `GET` | `/health` | Проверка сервера |
| `GET` | `/service` | Основной endpoint интеграции |
| `POST` | `/failure/on` | Включить постоянный отказ |
| `POST` | `/failure/off` | Выключить постоянный отказ |

### Запуск и демонстрация

```bash
cd labs/circuit-breaker/solution
docker compose up --build
```

Успешная интеграция:

```bash
curl http://localhost:8000/call/secondary
```

Нестабильная интеграция:

```bash
curl http://localhost:8000/call/primary
curl http://localhost:8000/call/primary
curl http://localhost:8000/call/primary
```

Состояние circuit breakers:

```bash
curl http://localhost:8000/circuits
```

Локальные тесты:

```bash
python -m pip install -r requirements.txt
python -m pytest -v
```

### Как работает `CircuitBreaker`

Файл:

```text
client/circuit_breaker.py
```

Состояния:

- `closed` - все нормально, запросы пропускаются;
- `open` - интеграция считается проблемной, запросы не отправляются;
- `half_open` - после таймаута пропускается пробный запрос.

Поля:

- `failure_threshold` - сколько ошибок нужно для открытия circuit;
- `recovery_timeout_seconds` - через сколько секунд можно попробовать восстановиться;
- `state` - текущее состояние;
- `failure_count` - количество подряд ошибок;
- `opened_at` - время открытия circuit.

Метод `call(operation)`:

1. вызывает `_before_call()`;
2. если circuit открыт и timeout не прошел, выбрасывает `CircuitOpenError`;
3. если можно выполнять запрос, вызывает operation;
4. при ошибке увеличивает счетчик ошибок;
5. при успехе сбрасывает счетчик и переводит circuit в `closed`.

### Состояния Circuit Breaker

```mermaid
stateDiagram-v2
    [*] --> CLOSED
    CLOSED --> OPEN: ошибок >= threshold
    OPEN --> HALF_OPEN: прошел recovery timeout
    HALF_OPEN --> CLOSED: пробный запрос успешен
    HALF_OPEN --> OPEN: пробный запрос упал
```

В текущей реализации:

- `primary` и `secondary` имеют `failure_threshold=2`;
- `recovery_timeout_seconds=15`;
- `retries=1`, то есть одна повторная попытка после первой ошибки.

### Как работает `ApiClient`

Файл:

```text
client/api_client.py
```

`ApiClient` отвечает за:

- имя интеграции;
- базовый URL;
- timeout HTTP-запроса;
- количество retries;
- вызов внешнего HTTP API;
- передачу операции в Circuit Breaker.

Почему это важно: по заданию Circuit Breaker не должен напрямую ходить во внешний сервис. Он должен быть инфраструктурным механизмом, который оборачивает операцию. Вызов внешнего API инкапсулирован в `ApiClient`.

### Почему Circuit Breaker не singleton

У каждой интеграции своя надежность:

- `primary` может падать;
- `secondary` может работать стабильно.

Если сделать один общий singleton Circuit Breaker на все интеграции, ошибка `primary` могла бы заблокировать `secondary`. Это неправильно.

В коде:

```python
primary_client = ApiClient(
    name="primary",
    circuit_breaker=CircuitBreaker(...)
)

secondary_client = ApiClient(
    name="secondary",
    circuit_breaker=CircuitBreaker(...)
)
```

То есть каждый `ApiClient` имеет собственный breaker.

### Retry и Circuit Breaker

Retry и Circuit Breaker решают разные проблемы.

Retry:

- помогает при кратковременном сбое;
- повторяет запрос;
- может увеличить нагрузку на уже проблемный сервис.

Circuit Breaker:

- прекращает запросы к проблемному сервису;
- быстро возвращает ошибку клиенту;
- дает внешнему сервису время восстановиться.

Их часто используют вместе:

- короткий retry для случайной сетевой ошибки;
- circuit breaker для серии повторяющихся ошибок.

### HTTP коды в этой лабораторной

- `200` - успешный ответ.
- `500` - ошибка внешнего сервера.
- `502 Bad Gateway` - клиент попытался вызвать интеграцию, но она упала.
- `503 Service Unavailable` - circuit breaker открыт, запрос к интеграции даже не выполнялся.
- `404` - неизвестное имя интеграции.

### Тесты Circuit Breaker

В `tests/test_circuit_breaker.py` проверяется:

1. Circuit открывается после достижения threshold.
2. Открытый circuit fail-fast и не вызывает operation.
3. После recovery timeout успешный half-open вызов закрывает circuit.

Это важные тесты именно бизнес-логики паттерна, а не только HTTP-обвязки.

### Теория Circuit Breaker

Circuit Breaker - паттерн устойчивости распределенных систем. Он защищает систему от каскадных отказов.

Проблема:

- один сервис начинает тормозить или падать;
- клиенты продолжают слать запросы;
- растут timeout, очередь запросов, потребление threads/connections;
- отказ распространяется дальше по системе.

Circuit Breaker решает это так:

- считает ошибки;
- после порога открывается;
- перестает слать запросы во внешний сервис;
- через timeout позволяет один или несколько пробных запросов;
- если восстановление успешно, закрывается.

### Fail-fast

Fail-fast означает быстро вернуть ошибку, не тратя ресурсы на заведомо плохой вызов.

Когда circuit открыт, клиент не ждет timeout внешнего сервиса. Он сразу возвращает `503`.

### Timeout

Timeout ограничивает время ожидания ответа от внешнего сервиса. Без timeout запрос может зависнуть надолго и занять worker/thread.

В `ApiClient` используется:

```python
timeout_seconds=2.0
```

### Fallback

Fallback - альтернативное поведение при недоступности интеграции:

- вернуть cached response;
- вернуть дефолтное значение;
- поставить задачу в очередь;
- показать частичный ответ.

В текущей лабораторной fallback не реализован, потому что задание требует показать обработку ошибок и Circuit Breaker. Вместо fallback возвращается понятная HTTP-ошибка.

### Bulkhead

Bulkhead - паттерн изоляции ресурсов. Например, разные интеграции используют разные thread pools или connection pools. Тогда зависшая интеграция не забирает все ресурсы приложения.

В лабораторной bulkhead не реализован, но сама идея отдельных Circuit Breaker для разных интеграций похожа по смыслу: сбой одной интеграции не должен ломать другую.

### Что могут спросить по Circuit Breaker

**Зачем нужен Circuit Breaker?**
Чтобы не продолжать нагружать падающий внешний сервис и не тратить ресурсы клиента на заведомо неуспешные запросы.

**Какие состояния у Circuit Breaker?**
Closed, open, half-open.

**Что происходит в closed?**
Запросы проходят. Ошибки считаются.

**Что происходит в open?**
Запросы не отправляются во внешний сервис. Клиент быстро получает ошибку.

**Что происходит в half-open?**
После recovery timeout пропускается пробный запрос. Если он успешен, circuit закрывается. Если нет, снова открывается.

**Чем retry отличается от circuit breaker?**
Retry повторяет запрос. Circuit Breaker запрещает новые запросы после серии ошибок.

**Почему Circuit Breaker не должен быть singleton?**
У разных внешних интеграций разные состояния. Падение одной интеграции не должно блокировать другую.

**Почему нужен ApiClient?**
Чтобы отделить вызов внешнего API от инфраструктурного паттерна Circuit Breaker и не смешивать ответственности.

**Что значит fail-fast?**
Быстро вернуть ошибку без попытки выполнить заведомо проблемный вызов.

## Общие вопросы по всем лабораторным

### Почему почти везде Docker

Docker делает окружение воспроизводимым:

- одинаковый запуск на локальной машине, CI и сервере;
- зависимости описаны явно;
- меньше проблемы "у меня работает";
- проще запускать несколько сервисов.

### Почему используется Docker Compose, а не просто `docker run`

Compose удобнее для систем из нескольких сервисов:

- одна команда запуска;
- декларативное описание сервисов;
- сети и volumes создаются автоматически;
- переменные окружения и healthcheck описаны рядом с сервисом.

### Что такое микросервис

Микросервис - небольшой сервис с отдельной ответственностью, который взаимодействует с другими сервисами по сети.

Плюсы:

- независимая разработка;
- независимый деплой;
- можно масштабировать отдельные части;
- проще менять технологии внутри одного сервиса.

Минусы:

- сложнее инфраструктура;
- сетевые ошибки;
- согласованность данных сложнее;
- нужны observability, retries, timeouts, tracing, CI/CD.

### Что такое REST API

REST API - стиль HTTP API, где ресурсы доступны через URL, а операции выражаются HTTP-методами.

Методы:

- `GET` - чтение;
- `POST` - создание или команда;
- `PUT` - полная замена ресурса;
- `PATCH` - частичное обновление;
- `DELETE` - удаление.

HTTP status codes:

- `200 OK` - успех;
- `201 Created` - создан ресурс;
- `202 Accepted` - запрос принят, обработка может быть асинхронной;
- `204 No Content` - успех без тела ответа;
- `400 Bad Request` - ошибка входных данных;
- `404 Not Found` - ресурс не найден;
- `500 Internal Server Error` - ошибка сервера;
- `502 Bad Gateway` - ошибка upstream-сервиса;
- `503 Service Unavailable` - сервис временно недоступен.

### Что такое healthcheck endpoint

Healthcheck endpoint нужен, чтобы понять состояние сервиса.

Простой healthcheck проверяет, что процесс жив:

```http
GET /health
```

Более полезный healthcheck проверяет зависимости:

- БД;
- Kafka;
- внешние сервисы;
- доступность файлов/секретов.

В Docker-лабе `/health` проверяет соединение с PostgreSQL.

### Что такое переменные окружения

Переменные окружения позволяют конфигурировать приложение без изменения кода.

Примеры:

- `DATABASE_URL`;
- `KAFKA_BOOTSTRAP_SERVERS`;
- `KAFKA_TOPIC`;
- `PRIMARY_URL`;
- `SECONDARY_URL`.

Почему это важно:

- один и тот же образ можно запускать в разных окружениях;
- секреты не нужно хардкодить;
- конфигурация отделяется от кода.

### Почему нельзя хранить секреты в git

Git хранит историю. Если пароль попал в commit, его сложно полностью удалить. Поэтому:

- в git можно хранить `.env.example`;
- реальные `.env` должны быть в `.gitignore`;
- production secrets хранятся в CI/CD secrets или secret manager.

### Что такое observability

Observability - способность понимать состояние системы по внешним сигналам.

Основные сигналы:

- logs;
- metrics;
- traces.

В учебных лабораторных observability минимальная: health endpoints, логи контейнеров, результаты CI. В production добавляют structured logs, Prometheus metrics, distributed tracing.

### Что такое graceful shutdown

Graceful shutdown - корректное завершение сервиса:

- перестать принимать новые запросы;
- завершить текущие запросы;
- закрыть соединения с БД/Kafka;
- сохранить состояние.

В Kafka-лабе есть `stop_event` для фонового consumer-потока, но для production можно сделать более строгую остановку consumer с ручным закрытием.

### Что такое idempotency

Идемпотентность означает, что повторное выполнение операции дает тот же эффект, что и однократное.

Примеры:

- `GET` обычно идемпотентен;
- `DELETE /resource/1` обычно идемпотентен по смыслу;
- `POST /payment` не идемпотентен без idempotency key;
- `POST /grades` в Kafka-лабе может создать дубликат оценки при повторной обработке события.

Для Kafka и очередей idempotency особенно важна, потому что at least once обработка допускает повторы.

## Как защищать работы устно

### Короткий рассказ на 1 минуту

> В Docker-лабе я сделал FastAPI Todo API и PostgreSQL в двух контейнерах. API опубликован наружу, база доступна только внутри Docker-сети, данные лежат в volume, запуск идет через Docker Compose.
>
> В CI/CD-лабе я сделал Flask Calculator API, тесты pytest, flake8, coverage threshold 50%, Dockerfile и GitHub Actions workflow. Pipeline падает при ошибке тестов, линтера, сборки или недостаточном покрытии.
>
> В Kafka-лабе я сделал API Service, Data Service, Kafka и PostgreSQL. API принимает оценки и публикует события в Kafka, Data Service читает события, пишет их в БД и строит три отчета.
>
> В Circuit Breaker-лабе я сделал клиент с двумя HTTP-интеграциями. Для каждой интеграции отдельный Circuit Breaker, вызовы идут через ApiClient, есть retry, open/half-open/closed состояния и тесты логики.

### Что показать преподавателю

1. Открыть репозиторий и показать структуру `labs`.
2. Показать `README.md` в каждой `solution`.
3. Показать `.github/workflows/labs-exam-ci.yml`.
4. Открыть успешный GitHub Actions run.
5. Локально запустить одну-две команды проверки:
   - `docker compose config`;
   - `pytest`;
   - `curl /health`.
6. Для Kafka показать добавление оценки и отчет.
7. Для Circuit Breaker показать `/circuits` и несколько вызовов `primary`.

### Какие слабые места честно назвать

Нормально проговорить ограничения:

- Docker-лаба использует простую схему миграции через `CREATE TABLE IF NOT EXISTS`, для production лучше Alembic/Flyway/Liquibase.
- Kafka-лаба использует auto commit offsets, для production лучше контролировать commit после успешной транзакции в БД.
- Kafka-сообщения в JSON без schema registry, для production лучше Avro/Protobuf/JSON Schema.
- Circuit Breaker хранит состояние в памяти процесса, при горизонтальном масштабировании каждый instance будет иметь свой breaker state.
- Нет полноценного observability stack, потому что это учебные лабораторные.

Такой ответ выглядит сильнее, чем попытка утверждать, что учебный проект полностью production-ready.

## Частые проблемы и диагностика

### Docker Compose не стартует

Проверить:

```bash
docker compose config
docker compose ps
docker compose logs
```

Если порт занят:

```bash
netstat -ano | findstr :8000
```

Решение: остановить процесс или поменять внешний порт в compose.

### API не видит PostgreSQL

Проверить:

- имя сервиса в `DATABASE_URL`;
- что контейнеры в одной сети;
- что БД healthy;
- logs PostgreSQL.

В Docker-сети нужно использовать имя сервиса `db`, а не `localhost`.

### Kafka producer не подключается

Проверить:

- Kafka еще не успела стартовать;
- `KAFKA_BOOTSTRAP_SERVERS`;
- advertised listeners;
- logs Kafka.

Внутри Docker-сети нужно использовать `kafka:9092`.

### Данные в Kafka-лабе не появились сразу

Это нормально для асинхронной архитектуры. Нужно подождать consumer и повторить `GET /grades`.

Если данные не появляются:

```bash
docker compose logs data-service
docker compose logs kafka
docker compose logs postgres
```

### Circuit Breaker не открывается

Проверить:

- сколько ошибок подряд реально произошло;
- `failure_threshold`;
- не был ли успешный запрос, который сбросил счетчик;
- какой endpoint вызывается: `primary` или `secondary`.

### GitHub Actions не запустился

Проверить:

- workflow лежит в `.github/workflows`;
- push был в ветку `master`;
- изменились файлы, подходящие под `paths`;
- Actions включены в настройках репозитория.

## Мини-шпаргалка терминов

| Термин | Кратко |
| --- | --- |
| Docker image | Шаблон для запуска контейнера |
| Docker container | Запущенный экземпляр образа |
| Dockerfile | Инструкция сборки образа |
| Docker Compose | Описание многоконтейнерной системы |
| Volume | Постоянное хранилище данных Docker |
| Bridge network | Виртуальная сеть Docker для контейнеров |
| Port forwarding | Проброс порта хоста в контейнер |
| CI | Автоматическая проверка изменений |
| CD | Автоматическая доставка/деплой |
| Runner | Машина, где выполняется CI job |
| Artifact | Файл-результат CI job |
| Secret | Защищенная переменная CI |
| Coverage | Доля кода, выполненная тестами |
| Kafka broker | Сервер Kafka |
| Topic | Именованный поток сообщений |
| Partition | Упорядоченная часть topic |
| Offset | Позиция consumer в partition |
| Producer | Отправитель сообщений |
| Consumer | Читатель сообщений |
| Consumer group | Группа consumers, совместно читающих topic |
| At least once | Сообщение не теряется, но возможны дубли |
| Eventual consistency | Согласованность достигается не мгновенно |
| Circuit Breaker | Паттерн защиты от каскадных отказов |
| Closed | Circuit пропускает запросы |
| Open | Circuit блокирует запросы |
| Half-open | Circuit пропускает пробный запрос |
| Retry | Повтор запроса после ошибки |
| Timeout | Максимальное время ожидания ответа |
| Fail-fast | Быстро вернуть ошибку без долгого ожидания |

## Итог

Комплект лабораторных покрывает базовые темы курса:

- контейнеризация и изоляция сервисов;
- автоматическая проверка качества кода;
- событийная коммуникация через broker;
- устойчивость распределенных систем.

Главная логика защиты: не просто показать, что команды запускаются, а объяснить, почему система устроена именно так:

- Docker отделяет окружение от машины разработчика.
- CI/CD делает качество проверяемым и воспроизводимым.
- Kafka снижает связанность сервисов и дает асинхронную обработку.
- Circuit Breaker защищает систему от каскадных отказов.
