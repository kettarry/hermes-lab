# Домашняя AI-лаборатория и два Hermes

![Домашняя AI-лаборатория и два Hermes](docs/media/banner.svg)

[![CI](https://img.shields.io/github/actions/workflow/status/kettarry/hermes-lab/ci.yml?branch=main&label=CI&style=flat)](https://github.com/kettarry/hermes-lab/actions/workflows/ci.yml?query=branch%3Amain)
[![License](https://img.shields.io/github/license/kettarry/hermes-lab?style=flat)](LICENSE)

[English](README.md) · **Русский** | **[Открыть руководство](https://kettarry.github.io/hermes-lab/)** · [Как повторить](https://kettarry.github.io/hermes-lab/reproduce.html) · [Диагностика](https://kettarry.github.io/hermes-lab/troubleshooting.html)

Отправьте с MacBook граф ComfyUI на ПК с Windows и RTX 4080. На Mac вернётся PNG, а веса модели останутся на ПК.
Для переписки двух Hermes (Nord и Grom) есть отдельный канал A2A. Его можно настроить без GPU, а рендер — без Hermes.

[![Топология лаборатории](docs/assets/diagrams/topology.svg)](https://kettarry.github.io/hermes-lab/)

## Проверка стенда

По двум запросам с Mac получили два PNG 1024 × 1024. Nord получил ответ Grom и передал файл в его хранилище с проверкой SHA-256. Входящий мост Nord ответил через DeepSeek в локальном тесте на Windows; запуск моста при входе пользователя проверили отдельно.
[Направления, замеры и границы проверок](https://kettarry.github.io/hermes-lab/index.html#что-удалось-проверить).

## Быстрый старт

Откройте руководство на Pages или скачайте репозиторий и откройте [обзор](docs/index.html) из локальной копии. Выберите [лабораторию](docs/lab.html) или [двух агентов](docs/hermes.html), сверьте [права SSH](docs/link.html) и пройдите [свой маршрут](docs/reproduce.html). Если тест не прошёл, откройте [диагностику](docs/troubleshooting.html).

В репозитории: [исходник обзора](src/content/index.md) и остальные страницы в `src/content/`, [примеры](examples/README.md), [архитектурные решения](docs/decisions.html) и [работа команды в Kanban](docs/workflow.html).

## Сборка

Python 3.11+ и GNU Make: `python -m pip install -r requirements.txt`, затем `make ci`.
Для пересборки HTML достаточно `python src/build.py`. Стили, JS и SVG — в `docs/assets/`.

## Статус и лицензия

Это руководство, не установщик. Не добавляйте в Git `.env`, ключи, рабочие профили, веса и журналы. Условия для материалов — в [LICENSE](LICENSE), для моделей и программ — у их поставщиков.