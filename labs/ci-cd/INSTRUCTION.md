# Инструкция по запуску приложения

## Описание

Простое Flask-приложение "Calculator API", которое предоставляет REST API для выполнения математических операций:
- Сложение, вычитание, умножение, деление
- Возведение в степень
- Квадратный корень
- Health check

## Требования

- Python 3.11+
- Docker (опционально)
- Учетная запись Docker Hub (для CI/CD)

## Локальный запуск

### 1. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 2. Запуск приложения

```bash
python app.py
```

Приложение будет доступно по адресу: http://localhost:5000

### 3. Проверка работоспособности

```bash
curl http://localhost:5000/health
```

Ожидаемый ответ:
```json
{"status": "healthy"}
```

## Использование API

### Health Check
```bash
curl http://localhost:5000/health
```

### Сложение
```bash
curl -X POST http://localhost:5000/add \
  -H "Content-Type: application/json" \
  -d '{"a": 5, "b": 3}'
```

### Вычитание
```bash
curl -X POST http://localhost:5000/subtract \
  -H "Content-Type: application/json" \
  -d '{"a": 10, "b": 4}'
```

### Умножение
```bash
curl -X POST http://localhost:5000/multiply \
  -H "Content-Type: application/json" \
  -d '{"a": 4, "b": 5}'
```

### Деление
```bash
curl -X POST http://localhost:5000/divide \
  -H "Content-Type: application/json" \
  -d '{"a": 20, "b": 4}'
```

### Возведение в степень
```bash
curl -X POST http://localhost:5000/power \
  -H "Content-Type: application/json" \
  -d '{"base": 2, "exponent": 8}'
```

### Квадратный корень
```bash
curl -X POST http://localhost:5000/sqrt \
  -H "Content-Type: application/json" \
  -d '{"number": 25}'
```

## Запуск тестов

### Запуск всех тестов
```bash
pytest -v
```

### Запуск тестов с покрытием
```bash
pytest --cov=app --cov-report=term --cov-report=html -v
```

Отчет о покрытии будет доступен в папке `htmlcov/`

### Проверка покрытия с минимальным порогом (50%)
```bash
pytest --cov=app --cov-fail-under=50 -v
```

## Запуск линтера

```bash
flake8 --config=.flake8 app.py test_app.py
```

## Docker

### Сборка образа
```bash
docker build -t calculator-api:latest .
```

### Запуск контейнера
```bash
docker run -p 5000:5000 calculator-api:latest
```

### Проверка работы контейнера
```bash
curl http://localhost:5000/health
```

## CI/CD Pipeline

Проект настроен с CI/CD pipeline для GitLab CI (`.gitlab-ci.yml`) и GitHub Actions (`.github/workflows/ci-cd.yml`).

### Stages:
1. **build** - проверка сборки приложения
2. **lint** - запуск линтера flake8
3. **test** - запуск тестов с проверкой покрытия (минимум 50%)
4. **docker_build** - сборка Docker образа
5. **docker_push** - публикация образа в Docker Hub

### Настройка секретов для Docker Hub

#### GitLab CI:
В Settings > CI/CD > Variables добавить:
- `DOCKER_HUB_USERNAME` - имя пользователя Docker Hub
- `DOCKER_HUB_PASSWORD` - пароль или токен Docker Hub

#### GitHub Actions:
В Settings > Secrets and variables > Actions добавить:
- `DOCKER_HUB_USERNAME` - имя пользователя Docker Hub
- `DOCKER_HUB_TOKEN` - токен доступа Docker Hub

## Структура проекта

```
.
├── app.py                 # Основное приложение Flask
├── test_app.py           # Тесты pytest
├── requirements.txt      # Зависимости Python
├── Dockerfile            # Конфигурация Docker
├── .dockerignore         # Исключения для Docker
├── .flake8              # Конфигурация линтера
├── .gitlab-ci.yml       # GitLab CI/CD pipeline
├── .github/workflows/   # GitHub Actions workflows
│   └── ci-cd.yml
├── INSTRUCTION.md       # Эта инструкция
└── README.MD            # Техническое задание
```
