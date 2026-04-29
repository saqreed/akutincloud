# Практика 04: Docker Nginx

Статическая страница собирается в Docker-образ на базе Nginx.

## Сборка и запуск

```bash
docker build -t docker-nginx-demo .
docker run --rm -p 8080:80 docker-nginx-demo
```

Откройте `http://localhost:8080` и проверьте, что страница отдается контейнером Nginx.
