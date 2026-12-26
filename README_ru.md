# Пути декарбонизации секторов «Энергетика» и IPPU Казахстана

**Язык:** [Русский](README_ru.md) · [English](README.md)

Зарина Нуржанова, Аягоз Хамзина, Нурхат Жакиев  
Astana IT University, Астана, Казахстан

Материалы исследования для одной статьи: данные, скрипты, протоколы сценариев, рисунки и черновики рукописи. Название выше — рабочее.

## Вопрос исследования

Какие меры и в каком порядке приближают выбросы энергетики и промышленных процессов Казахстана к углеродной нейтральности к 2060 г. и достаточно ли для этого официальных планов?

Исследование охватывает два сектора МГЭИК с базовым 2024 г. и горизонтом 2050 г.:

- **Энергетика (сектор 1):** сжигание топлива (1.A) и утечки (1.B), 290 057 тыс. т CO2-экв. в 2024 г.;
- **Промышленные процессы и использование продукции (сектор 2, IPPU):** 15 ветвей процессных выбросов минеральной, металлургической и химической промышленности, 22 088 тыс. т CO2-экв., или 85.6% выбросов IPPU в 2024 г.

Казахстан также сравнивается с Польшей, ЮАР, Россией, Азербайджаном, Узбекистаном и Кыргызстаном.

> [!IMPORTANT]
> Все сценарии исследовательские. Это не прогноз, не траектория наименьших затрат и не оценка выполнения ОНУВ. Результаты относятся только к заявленной границе модели.

## Что готово

| Компонент | Охват | Статус |
|---|---|---|
| Исторические выбросы IPPU и три цикла отчётности | CRT 2026 (1990–2024 гг.) в сравнении с CRF 2023 и CRT 2025 | готово |
| Сопоставимость данных о деятельности IPPU | клинкер, известь, чугун и сталь, ферросплавы, алюминий, цинк | готово |
| Сценарии IPPU, 2024–2050 гг. | Baseline, Moderate, Ambitious; множители по литературе; варианты роста; чувствительность | рассчитаны по выражениям `Interp()` LEAP, воспроизведены в Python |
| Данные сектора «Энергетика» | CRT 2026 (1990–2024 гг.), баланс БНС 2021–2025 гг., драйверы спроса | готово |
| Базовый 2024 г. энергетики | 81 топливная ветвь спроса в 19 подсекторах, модули электроэнергии и тепла, 16 ветвей утечек | посчитан в LEAP 2027.1.0.2 целиком |
| Сценарии энергетики, 2024–2050 гг. | семь сценариев в двух вариантах спроса (14 расчётов) | посчитаны в Python и в LEAP 2027.1.0.2; итоги расходятся не более чем на 0.027% |
| Сравнение стран | шесть стран и мир: показатели, цели, планы по углю | первый проход готов |
| Рукопись | часть по IPPU: разделы 1–5, таблицы, рисунки 1–7, литература | черновик на английском и русском |
| Рукопись | часть по энергетике и сравнение стран | ещё не написана; материал в протоколах |

## Основные результаты

### Энергетика, тыс. т CO2-экв. (2024 г.: 289 998 во всех сценариях)

| Сценарий | Высокий спрос, 2030 | Высокий спрос, 2050 | Низкий спрос, 2030 | Низкий спрос, 2050 |
|---|---:|---:|---:|---:|
| Baseline | 351 223 | 533 058 | 327 226 | 437 847 |
| Official plans | 339 757 | 458 709 | 317 257 | 381 026 |
| Coal to gas | 340 824 | 470 400 | 317 549 | 385 971 |
| Low-carbon power | 336 001 | 421 747 | 313 992 | 352 778 |
| Efficiency | 341 512 | 474 358 | 317 891 | 387 244 |
| Methane | 343 628 | 508 499 | 319 771 | 414 427 |
| Combined | 312 831 | 296 830 | 291 506 | 244 156 |

Допущения, источники и ограничения: [протокол сценариев энергетики](docs/leap_energy_scenarios_2024_2050.md).

### IPPU, тыс. т CO2-экв. (база CRT 2026, 2024 г.: 22 088)

| Сценарий | 2030 | 2050 |
|---|---:|---:|
| Baseline | 22 088 | 22 088 |
| Moderate mitigation | 20 006 | 15 463 |
| Ambitious mitigation | 17 247 | 9 979 |

Значения не включают F-газы, ПФУ алюминия, несколько малых источников IPPU и сжигание топлива в промышленности. Категория 2.A.4 оставлена без мер сокращения. Подробно: [протокол сценариев IPPU](docs/leap_scenarios_2023_2050.md) и [черновик рукописи](docs/manuscript_full_ru.md).

### Сравнение стран

В 2025 г. уголь дал 58.2% электроэнергии Казахстана (Польша 50.6%, ЮАР 81.3%, мир 33.1%). В сценарии официальных планов выработка на угле в Казахстане снижается на 19–38% к 2050 г.; Польша планирует снижение на 42–49% к 2030 г. Выбросы IPPU на человека: 1.25 т CO2-экв. в Казахстане, 1.67 т в России, 0.62 т в Польше и 0.47 т в ЮАР. Подробно: [сравнение стран](docs/country_comparison.md).

## Навигация

| Чтобы… | Читать |
|---|---|
| понять вопросы, охват и вклад | [план исследования](research_design_ru.md) |
| посмотреть сценарии энергетики | [протокол сценариев энергетики](docs/leap_energy_scenarios_2024_2050.md) |
| понять устройство модели энергетики | [структура модели](docs/leap_energy_model_structure.md) и [порядок сборки](docs/leap_energy_build_runbook.md) |
| сравнить Казахстан с другими странами | [сравнение стран](docs/country_comparison.md) |
| прочитать статью | [рукопись](docs/article_full_ru.md) и [приложение](docs/article_full_supplement_ru.md) |
| прочитать прежний черновик по IPPU | [рукопись](docs/manuscript_full_ru.md) |
| посмотреть сценарии и чувствительность IPPU | [протокол сценариев IPPU](docs/leap_scenarios_2023_2050.md) и [обоснование сценариев](docs/scenario_rationale.md) |
| проверить происхождение данных и хэши | [журнал получения данных](docs/data_acquisition_log.md) и [реестр источников](data/metadata/source_registry.csv) |
| проверить литературу | [библиотека BibTeX](docs/references.bib) и [журнал проверки](data/metadata/references_check.csv) |
| найти все документы | [указатель документации](docs/README.md) |
| найти все рисунки | [указатель рисунков](figures/README_ru.md) |

## Воспроизведение

Исходные файлы хранятся локально в `data/raw/` и с репозиторием не распространяются. Их нужно скачать по адресам из [`source_registry.csv`](data/metadata/source_registry.csv) и [`energy_source_manifest.csv`](data/metadata/energy_source_manifest.csv) и сверить с записанными SHA-256. Скрипты не изменяют файлы в `data/raw/`.

Требования: Python 3.11 с `openpyxl` и `matplotlib`; `pypdf` и `PyMuPDF` нужны только утилитам для PDF; `python-calamine` и команда `bsdtar` — только скрипту `analyze_energy_decline_2018_2024.py` (`python-calamine` нужен и для `analyze_country_ippu_comparison.py`). Скрипты запускаются из корня репозитория.

```bash
# IPPU: извлечение кадастра и сравнение представлений
python scripts/extract_ippu_emissions.py
python scripts/extract_ippu_emissions.py --inventory crt2026
python scripts/extract_ippu_activity_data.py
python scripts/extract_ippu_activity_data.py --inventory crt2026
python scripts/extract_crt_subcategory_emissions.py --inventory crt2025
python scripts/extract_crt_subcategory_emissions.py --inventory crt2026
python scripts/extract_crt_2a4_subcategories.py
python scripts/extract_crt_2a4_subcategories.py --inventory crt2026
python scripts/compare_unfccc_versions.py
python scripts/compare_unfccc_versions.py --pair crt2025_crt2026
python scripts/compare_unfccc_versions.py --pair three_submissions
python scripts/extract_bns_2021.py
python scripts/compare_bns_unfccc_2021.py
python scripts/analyze_ippu_timeseries.py
python scripts/analyze_ippu_timeseries.py --inventory crt2026

# IPPU: сценарии и чувствительность
python scripts/build_leap_parameters.py --inventory crt2026
python scripts/analyze_leap_scenarios.py
python scripts/analyze_leap_scenarios.py --inventory crt2026
python scripts/analyze_leap_sensitivity.py

# Энергетика: данные, базовый год и сценарии
python scripts/extract_energy_balance.py
python scripts/extract_energy_crt.py
python scripts/extract_energy_crt.py --inventory crt2026
python scripts/extract_energy_drivers.py
python scripts/compare_energy_balance_crt.py
python scripts/analyze_energy_decline_2018_2024.py
python scripts/build_leap_energy_branch_plan.py 2024 --inventory crt2026
python scripts/build_leap_energy_scenario_parameters.py
python scripts/analyze_leap_energy_scenarios.py
python scripts/analyze_leap_energy_scenario_summary.py
python scripts/analyze_energy_gap_to_strategy.py
python scripts/analyze_energy_scenario_sensitivity.py
python scripts/analyze_energy_supporting_checks.py
python scripts/analyze_policy_coverage.py

# IPPU при том же росте промышленности, что в энергетике
python scripts/analyze_leap_ippu_common_growth.py

# Сравнение стран
python scripts/extract_country_comparison.py
python scripts/analyze_country_comparison.py
python scripts/analyze_country_ippu_comparison.py

# Новые рисунки общей статьи
python scripts/plot_article_figures.py

# Числа рукописи по IPPU против CSV
python scripts/check_manuscript_numbers.py

# Собрать статью из docs/article (--docx также создаёт черновики Word; нужны pandoc и python-docx)
python scripts/build_article_full.py --docx

# Числа, нумерация и ссылки статьи
python scripts/check_article_numbers.py
```

Эта последовательность выполнена 23 декабря 2026 г. и воспроизвела все файлы в `data/processed/`, `data/metadata/`, `figures/` и `outputs/` без изменений. Скрипты `build_leap_energy_model.py`, `reconcile_leap_energy_base_year.py`, `build_leap_energy_scenarios.py` и `reconcile_leap_energy_scenarios.py` требуют Windows с установленной LEAP и в последовательность не входят. Скрипт `analyze_energy_scenario_sensitivity.py` добавлен и проверен повторным запуском 24 декабря 2026 г.

Файлы IPPU с суффиксом `_crt2026` построены на кадастре CRT 2026 и являются основной версией. Файлы без суффикса построены на CRT 2025; они сохранены, потому что рукопись сравнивает два представления и две базы модели.

## Структура

```text
.
├── data/
│   ├── raw/          # исходные файлы без изменений (только локально)
│   ├── processed/    # воспроизводимые CSV: извлечения, сравнения, результаты сценариев
│   └── metadata/     # реестр источников, параметры, значения из литературы, таблицы соответствия
├── docs/             # двуязычная документация, протоколы, черновик рукописи, references.bib
├── figures/          # рисунки 1–13 и указатель
├── outputs/          # файлы обмена с LEAP
├── scripts/          # извлечение, сравнение, сценарии и контроль качества
├── research_design_ru.md
└── research_design_en.md
```

## Источники

- UNFCCC: CRT 2026 и NID 2026 Казахстана; CRT 2025, CRF 2023, NID 2025 и NIR 2023 для сравнения представлений;
- Бюро национальной статистики Республики Казахстан (БНС): статистика производства, топливно-энергетический баланс, драйверы спроса;
- официальные планы Казахстана и стран сравнения (ОНУВ, стратегии, энергетические планы);
- Our World in Data и Ember для межстрановых показателей;
- Руководящие принципы МГЭИК 2006 г. и Уточнение 2019 г.; ПГП МГЭИК AR5 за 100 лет (CO2 = 1, CH4 = 28, N2O = 265);
- опубликованные траектории для сценарных допущений (МЭА, МГЭИК AR6, EU BREF, отраслевые дорожные карты, исследования по Казахстану) — в [references.bib](docs/references.bib) и таблицах рычагов в `data/metadata/`.

## Открытые задачи

1. Согласовать с соавторами: набор сценариев, вариант низкого спроса, нужны ли затраты, как сочетаются сценарии IPPU и энергетики.
2. Заполнить в [рукописи](docs/article_full_ru.md) заявления с пометкой «заполняют авторы» и выбрать журнал.
3. Сверить цель по метану с текстом ОНУВ Казахстана; получить ОНУВ Узбекистана (3.0) и Азербайджана (2023 г.).

## Использование

При использовании рисунка или числа ссылайтесь на первичный источник и сохраняйте год представления, единицы и набор ПГП, указанные в таблице.
