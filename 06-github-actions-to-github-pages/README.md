# Практика 06: GitHub Actions to GitHub Pages

Практика показывает деплой статического сайта на GitHub Pages через GitHub Actions.

Реальный workflow репозитория находится в корневом `.github/workflows/pages.yml` и публикует именно эту папку.

## Что проверять

1. В настройках репозитория включите Pages с источником `GitHub Actions`.
2. Сделайте push в ветку `master`.
3. Откройте workflow `Deploy to GitHub Pages`.
4. После успешного выполнения перейдите по URL из environment `github-pages`.

Workflow также можно запустить вручную через `workflow_dispatch`.
