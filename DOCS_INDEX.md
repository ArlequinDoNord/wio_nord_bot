# Индекс документации N.O.R.D.

> Единая точка входа. Когда не знаешь с чего начать — смотри сюда.
> Документы ниже созданы для ускорения работы. К ним лучше обращаться, чем держать всё в голове/grep'ать вслепую.

## 1) Карта проекта (быстрый ориентир)
| Док | Для чего | Когда читать |
|---|---|---|
| [README.md](README.md) | Короткое описание проекта: механики, роли админов, запуск. | Первое знакомство с проектом. |
| [PLAN.md](PLAN.md) | План работ и журнал задач (статус — в шапке файла). | Что сейчас в работе и что запланировано. |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Структура проекта, точки входа, связки `main.py`↔`bot/`↔`database/`, middlewares, запуск. | Перед первым знакомством с модулем/перед крупной правкой. |
| [HANDLERS.md](HANDLERS.md) | Все роутеры и хендлеры (`bot/handlers/*.py`), связи с `main.py`, фильтры `F.data`. **Генерируется** `tools/export_handlers.py`. | «Где править X?» — первое, что стоит глянуть. |
| [FSM_STATES.md](FSM_STATES.md) | Все `StatesGroup`/стейты, кто сетит/обрабатывает, привязка к `callback_data`. **Генерируется** `tools/export_states.py`. | Перед правками состояний, диалогов, многошаговых форм. |
| [MENU_MAP.md](MENU_MAP.md) | Карта кнопок/меню, навигация по городу/разделам. | Быстро сориентироваться в UX-навигации. |
| [GLOSSARY.md](GLOSSARY.md) | Единые термины проекта. | Когда сомневаешься в названии сущности/кнопки. |

## 2) БД, миграции, данные
| Док | Для чего | Когда читать |
|---|---|---|
| [db_schema.md](db_schema.md) | Читаемая схема БД. | Перед правками БД/запросов, быстрее чем `PRAGMA table_info`. |
| [MIGRATIONS.md](MIGRATIONS.md) | Подход миграций: `_ensure_column`, `ensure_*`, `seed_*`, `init_db()`. **Генерируется** `tools/export_migrations.py`. | Перед добавлением колонок/новых таблиц/миграционных правок. |
| [REGION_STATS.md](REGION_STATS.md) | История отчётов: дата (отчётные сутки) → регион → пилоты и их войска. Срез с прода 2026-11-27. | Когда нужна динамика присутствия пилотов и войск по регионам; обновляется ручной выгрузкой из `reports`. |

## 3) Тесты и качество
| Док | Для чего | Когда читать |
|---|---|---|
| [SMOKE_INDEX.md](SMOKE_INDEX.md) | Индекс всех `smoke_NNN.py`, что за что отвечает. **Генерируется** `tools/export_smokes.py`. | Перед правкой фичи — найти релевантный смоук. Перед релизом — понять покрытие. |
| [tools/run_smokes.py](tools/run_smokes.py) | Раннер смоуков (отчёт, таймауты/HANG, прогон всего пула). | Всегда перед релизом: `python tools/run_smokes.py` (с `PYTHONIOENCODING=utf-8`). |
| [tools/docs_check_sync.py](tools/docs_check_sync.py) | **Автопроверка**: напомнит если `FSM_STATES.md`/`MIGRATIONS.md`/`SMOKE_INDEX.md`/`HANDLERS.md` устарели. | Перед коммитом/перед релизом — быстрая страховка. |

## 4) Деплой, сервер, процессы
| Док | Для чего | Когда читать |
|---|---|---|
| [AGENTS.md](AGENTS.md) | **Главные правила** для работы в репозитории: ремоуты, правила релиза, кодировки, смоуки, вопрос про спойлер/интригу. Краткий чек-листовый формат. | **Начинать здесь**. Обязателен к прочтению перед любыми изменениями. |
| [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md) | Пошаговый чек-лист релиза (commit → tag на HEAD → push server/origin → проверка). | **Перед каждым деплоем**. Снижает риск косяков. |
| [SERVER_MAINTENANCE.md](SERVER_MAINTENANCE.md) | Детали прод-сервера: docker, post-receive хук, бэкапы БД, место на диске, rootless/docker, обслуживание. | При вопросах про деплой/сервер, восстановление БД, чистку. |
| [CHANGELOG.md](CHANGELOG.md) | История релизов. | Для понимания что менялось в прошлых версиях. |

## 5) Конфиг, баланс, контент
| Док | Для чего | Когда читать |
|---|---|---|
| [CONFIG_REFERENCE.md](CONFIG_REFERENCE.md) | Справочник по `config.py`. | При правках констант/настроек. |
| [BALANCE.md](BALANCE.md), [BALANCE_AUDIT.md](BALANCE_AUDIT.md), [BALANCE_ANALYSIS.md](BALANCE_ANALYSIS.md) | Балансные заметки/аудит. | При экономических/балансных правках. |
| [TEXTS_EDIT.md](TEXTS_EDIT.md) | **Правки текстов владельцем**: все игровые тексты ru/en, блоки «ТЕКУЩИЙ» и «✏️ НОВЫЙ». Применяет `tools/apply_texts.py`, гейт — `--check`. | Перед релизом и при правках текстов. |
| [TAX_HISTORY.md](TAX_HISTORY.md) | Налоговые ставки (отчёты, продажи, контракты, жильё), история смен и влияние на казну по периодам. Пересчёт — `tools/tax_report.py`. | Перед сменой ставки и при разборе казны. |
| [CLAN_HALL.md](CLAN_HALL.md) | Спека «Клан-холл»: типы зданий, склад, расширения, права, схема БД, фазы. | Перед любой работой по клановому зданию. |
| [FIRE_EVENT.md](FIRE_EVENT.md) | ТЗ события «Дни Пламенного Круговорота»: Огненный Лабиринт, враги/босс, Колодец/Древо/Сундук, скрытые паттерны ЛЛПП/ЛЛППНН, праздничная рыбалка + «Рыбак древних», лут/рецепты/Лампа Круговорота. | Перед любой работой по праздничному событию. |

## Правило «перед правкой»
- **Хендлер/навигация** → [HANDLERS.md](HANDLERS.md) + [MENU_MAP.md](MENU_MAP.md)
- **Состояния/диалоги** → [FSM_STATES.md](FSM_STATES.md)
- **БД/миграции** → [db_schema.md](db_schema.md) + [MIGRATIONS.md](MIGRATIONS.md)
- **Новая фича/регресс** → поиск по [SMOKE_INDEX.md](SMOKE_INDEX.md), запустить релевантный смоук
- **Релиз** → [AGENTS.md](AGENTS.md) → [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md) → [SERVER_MAINTENANCE.md](SERVER_MAINTENANCE.md)

## Автогенерация
Если меняли `bot/handlers/`, `utils/states.py`, `main.py`, `database/db.py`, `config.py`, `smoke_*.py` — достаточно одной команды:

```powershell
.\.venv\Scripts\python.exe tools\docs_check_sync.py --fix
```

Либо точечно по скриптам:

```powershell
.\.venv\Scripts\python.exe tools\export_handlers.py
.\.venv\Scripts\python.exe tools\export_states.py
.\.venv\Scripts\python.exe tools\export_migrations.py
.\.venv\Scripts\python.exe tools\export_smokes.py
.\.venv\Scripts\python.exe tools\export_config.py
```

`tools/export_balance.py` печатает Markdown в stdout из базы (`BALANCE.md` вручную не перезаписывает). Разделы `BALANCE.md` 13–15 (лимиты казны, сроки годности, разделка) и пометки устаревших снимков написаны вручную — при пересборке их нужно перенести.

## 7) Полный реестр документов
Здесь перечислены **все** `*.md` в корне репозитория. `tools/docs_check_sync.py` падает, если появился файл, которого нет в этом списке. Новый документ — сначала строка сюда.

Типы: **авто** — генерируется скриптом, руками не править; **живой** — ведётся вручную при изменениях; **справочник** — актуален, пока не меняется код; **снимок/история** — срез на дату, помечен и не обновляется.

| Файл | Тип | Кто обновляет / правило |
|---|---|---|
| [AGENTS.md](AGENTS.md) | живой | Правила агента и релиза. Менять только по решению владельца. |
| [README.md](README.md) | живой | Кратко о проекте; при новых механиках и ролях. |
| [PLAN.md](PLAN.md) | живой | Шапка и «Текущий статус» — при каждом релизе. Длинные журналы — историческая часть. |
| [CHANGELOG.md](CHANGELOG.md) | живой | Каждый релиз (секция `## vX.Y.Z`). |
| [ARCHITECTURE.md](ARCHITECTURE.md) | живой | При изменении структуры модулей, middleware, FSM-хранилища. |
| [GLOSSARY.md](GLOSSARY.md) | живой | Новые термины игры и кнопки. |
| [MENU_MAP.md](MENU_MAP.md) | живой | При добавлении или переименовании reply-кнопок. |
| [HANDLERS.md](HANDLERS.md) | авто | `tools/export_handlers.py` (через `docs_check_sync --fix`). |
| [FSM_STATES.md](FSM_STATES.md) | авто | `tools/export_states.py`. |
| [db_schema.md](db_schema.md) | живой | При новых таблицах и колонках (сверка с `init_db`). |
| [MIGRATIONS.md](MIGRATIONS.md) | авто | `tools/export_migrations.py`. |
| [SMOKE_INDEX.md](SMOKE_INDEX.md) | авто | `tools/export_smokes.py`. |
| [CONFIG_REFERENCE.md](CONFIG_REFERENCE.md) | авто | `tools/export_config.py`. |
| [TEXTS_EDIT.md](TEXTS_EDIT.md) | авто + владелец | Правит владелец; проверка `apply_texts.py --check`. |
| [BALANCE.md](BALANCE.md) | живой | Балансные числа из `config.py` и `utils/cutting.py`; разделы 13–15 вручную. |
| [BALANCE_ANALYSIS.md](BALANCE_ANALYSIS.md) | снимок/история | Старый анализ баланса; перекрыт `BALANCE.md`. Кандидат в архив. |
| [BALANCE_AUDIT.md](BALANCE_AUDIT.md) | снимок/история | Журнал решений по балансу; номера строк устарели. |
| [TAX_HISTORY.md](TAX_HISTORY.md) | справочник | Ставки и история смен; пересчёт `tools/tax_report.py`. |
| [CLAN_HALL.md](CLAN_HALL.md) | живой | Спека клан-холла; при изменении клановых зданий. |
| [FIRE_EVENT.md](FIRE_EVENT.md) | снимок/история | ТЗ события «Дни Пламенного Круговорота» (проведено 30.10–~06.11). |
| [REGION_STATS.md](REGION_STATS.md) | снимок/история | Срез отчётов с прода (2026-11-27); содержит ники и ID — не публиковать. |
| [SERVER_MAINTENANCE.md](SERVER_MAINTENANCE.md) | живой | Сервер, бэкапы, хук деплоя. |
| [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md) | живой | Чек-лист релиза; при изменении процесса. |
| [DOCS_INDEX.md](DOCS_INDEX.md) | живой | Этот реестр. |

Правило: если меняешь поведение, которое описано в документе, обнови его в том же коммите. Автодоки не править руками — `docs_check_sync.py --fix`.
