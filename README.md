# Cloud Computing Practices

Набор учебных практик по контейнерам, CI/CD, gRPC, идемпотентности и Kafka. Каждая папка является отдельной практикой со своим запуском и проверкой.

| #   | Практика                                                              | Описание                          |
| --- | --------------------------------------------------------------------- | --------------------------------- |
| 01  | [background-replication](./01-background-replication)                 | ETL-пайплайн PostgreSQL → MongoDB |
| 02  | [basic-containers](./02-basic-containers)                             | Работа с Docker контейнерами      |
| 03  | [docker-app](./03-docker-app)                                         | Spring Boot в Docker              |
| 04  | [docker-nginx](./04-docker-nginx)                                     | Nginx в Docker                    |
| 05  | [github-actions-auto-tests](./05-github-actions-auto-tests)           | CI/CD автотесты                   |
| 06  | [github-actions-to-github-pages](./06-github-actions-to-github-pages) | Деплой на GitHub Pages            |
| 07  | [grpc-basic](./07-grpc-basic)                                         | gRPC сервис                       |
| 08  | [idempotency-key](./08-idempotency-key)                               | Идемпотентность                   |
| 09  | [intro](./09-intro)                                                   | Введение                          |
| 10  | [kafka-basic](./10-kafka-basic)                                       | Kafka                             |
| 11  | [kafka-scaling](./11-kafka-scaling)                                   | Масштабирование Kafka             |

## Экзаменационные лабораторные

Для сдачи очного формата подготовлен комплект из 4 лабораторных работ:

- [Docker](./labs/docker/solution) - контейнеризированный FastAPI-сервис задач с PostgreSQL.
- [CI/CD](./labs/ci-cd) - Flask-приложение с тестами, покрытием, lint и Docker-сборкой.
- [Kafka](./labs/kafka/solution) - два микросервиса с Kafka, PostgreSQL и отчетами по оценкам.
- [Circuit Breaker](./labs/circuit-breaker/solution) - HTTP-клиент с независимыми circuit breaker для двух интеграций.

Подробная документация и конспект для защиты: [labs/EXAM_GUIDE.md](./labs/EXAM_GUIDE.md).

## Быстрые проверки

```bash
cd 05-github-actions-auto-tests && mvn test
cd ../08-idempotency-key && python -m unittest -v test_app.py
cd ../09-intro && python -m unittest -v test_main.py
cd ../11-kafka-scaling && python -m unittest -v test_producer.py
```

Docker-практики проверяются через `docker build` или `docker compose up` внутри соответствующих папок. Для Python-практик с внешними сервисами сначала установите зависимости из локального `requirements.txt`.

## GitHub Actions

Корневые workflow-файлы находятся в `.github/workflows`:

- `practices-ci.yml` запускает Maven-тесты, Python unit tests, проверку Docker Compose файлов и сборку Dockerfile практик 03 и 04.
- `pages.yml` публикует статическую страницу из `06-github-actions-to-github-pages` в ветку `gh-pages`.
- `labs-exam-ci.yml` проверяет выбранные экзаменационные лабораторные: CI/CD, Docker, Kafka и Circuit Breaker.

Workflow-файлы внутри отдельных практик оставлены как учебные примеры, но GitHub запускает только workflows из корневой папки `.github/workflows`.

Для отображения сайта в GitHub Pages включите Pages в настройках репозитория и выберите источник `Deploy from a branch`, ветку `gh-pages`, папку `/`.
