# Практика 06: GitHub Actions to GitHub Pages

Практика показывает деплой статического сайта на GitHub Pages через GitHub Actions.

Реальный workflow репозитория находится в корневом `.github/workflows/pages.yml` и публикует именно эту папку в ветку `gh-pages`.

## Что проверять

1. В настройках репозитория включите Pages с источником `Deploy from a branch`.
2. Выберите ветку `gh-pages` и папку `/`.
3. Сделайте push в ветку `master`.
4. Откройте workflow `Publish Practice 06 to gh-pages`.
5. После успешного выполнения откройте GitHub Pages URL из настроек репозитория.

Workflow также можно запустить вручную через `workflow_dispatch`.
