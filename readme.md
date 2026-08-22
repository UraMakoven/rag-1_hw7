### переделал чат-бот из прошлой домашки (hw6) на langgraph.

#### для запуска нужно

- создать окружение для питона

```
python3 -m venv env
```

- установить зависимости для python с помощью

```
install.sh
```

- если не запускался `install.sh` то нужно активировать окружение

```
source env/bin/activate
```

- запустить скрипт чат-бота

```
python3 scripts/langgraph_flow.py
```

- но проще сразу запустить тесты

```
python3 tests/run_tests.py
```

#### схема получилась такая:

![LangGraph workflow](graph.png)

роуты остались такие:

```
"vacation_workflow",      # заявка на отпуск
"business_trip_workflow", # заявка на командировку
"clarification"           # не попали ни в один из роутов, выдаем подсказку и продолжаем разговор
```

тулзы:

```
check_vacation_balance(), # проверка количества доступных дней отпуска.
create_vacation_request(...), # создание заявки на отпуск

check_business_trip_policy(...), # проверка разрешенных параметров для командировок.
create_business_trip_request(...), # создание заявки на командировку
```

стейт (добавил отдельные классы для отпуска и командировки):

```
lass VacationData(TypedDict):
    start_date: date | None     # дата начала отпуска
    end_date: date | None       # дата окончания отпуска
    available_days: int | None  # доступно дней отпуска
    requested_days: int | None  # запрошено дней отпуска

class BusinessTripData(TypedDict):
    start_date: date | None  # дата начала командировки
    end_date: date | None    # дата окончания командировки
    destination: str | None  # направление
    purpose: str | None      # цель
```

_и соотвественно теперь сам стейт_

```
user_goal: # запрос пользователя,

selected_route: # выбранный роут
current_step: # текущий щаг

vacation: VacationData # данные для отпуска
business_trip: BusinessTripData # данные для командировки

tool_calls: # вызовы тулов
observations: # принимаемое решение
executed_nodes: # добавил для трассировки вызовов, чтобы проверить правильную работу flow

confirmation_required: # нужно подтверждение от пользователя
confirmed: # подтверждение получено

final_answer: # финальный ответ, в реальной системе в стейте его хранить не нужно, в этой версии тоже оставил тут
finished: # текущая сессия завершена.
```

### результаты работы:

---

## TEST: test_clarification_then_vacation

## Dialog

**User:** привет

**Assistant:** Уточните, пожалуйста, что вы хотите оформить:

1. Отпуск
2. Командировку

**User:** хочу в отпуск

**Assistant:** Укажите дату начала отпуска в формате ДД.ММ.ГГГГ.

**User:** 01.10.2026

**Assistant:** Укажите дату окончания отпуска в формате ДД.ММ.ГГГГ.

**User:** 10.10.2026

**Assistant:** Проверьте данные заявки:

Отпуск: 2026-10-01 — 2026-10-10
Количество дней: 10

Подтвердить оформление?
Ответьте «да» или «нет».

**User:** да

**Assistant:** Заявка на отпуск успешно создана.

Номер заявки: VAC-2026-001
Период: 2026-10-01 — 2026-10-10
Количество дней: 10

## Workflow

**Selected route:** `vacation`

**Executed nodes:** `classify_request → clarification → classify_request → vacation_workflow → vacation_workflow → vacation_workflow → vacation_workflow`

## Tool calls

- `check_vacation_balance`
- `create_vacation_request`
  - Args: `{'start_date': datetime.date(2026, 10, 1), 'end_date': datetime.date(2026, 10, 10)}`

## Final state

```
{'user_goal': 'да',
 'selected_route': 'vacation',
 'current_step': 'finished',
 'vacation': {'start_date': datetime.date(2026, 10, 1),
              'end_date': datetime.date(2026, 10, 10),
              'available_days': 14,
              'requested_days': 10},
 'business_trip': {'start_date': None,
                   'end_date': None,
                   'destination': None,
                   'purpose': None},
 'tool_calls': [{'tool': 'check_vacation_balance', 'args': {}},
                {'tool': 'create_vacation_request',
                 'args': {'start_date': datetime.date(2026, 10, 1),
                          'end_date': datetime.date(2026, 10, 10)}}],
 'observations': [{'tool': 'check_vacation_balance',
                   'result': {'available_days': 14}},
                  {'tool': 'create_vacation_request',
                   'result': {'request_id': 'VAC-2026-001',
                              'status': 'created',
                              'start_date': datetime.date(2026, 10, 1),
                              'end_date': datetime.date(2026, 10, 10)}}],
 'executed_nodes': ['classify_request',
                    'clarification',
                    'classify_request',
                    'vacation_workflow',
                    'vacation_workflow',
                    'vacation_workflow',
                    'vacation_workflow'],
 'confirmation_required': False,
 'confirmed': True,
 'final_answer': 'Заявка на отпуск успешно создана.\n'
                 '\n'
                 'Номер заявки: VAC-2026-001\n'
                 'Период: 2026-10-01 — 2026-10-10\n'
                 'Количество дней: 10',
 'finished': True}
```

## Final answer

Заявка на отпуск успешно создана.

Номер заявки: VAC-2026-001
Период: 2026-10-01 — 2026-10-10
Количество дней: 10

---

[PASS] test_clarification_then_vacation

[PASS] clarification

---

## TEST: test_vacation_success

## Dialog

**User:** хочу в отпуск

**Assistant:** Укажите дату начала отпуска в формате ДД.ММ.ГГГГ.

**User:** 01.10.2026

**Assistant:** Укажите дату окончания отпуска в формате ДД.ММ.ГГГГ.

**User:** 10.10.2026

**Assistant:** Проверьте данные заявки:

Отпуск: 2026-10-01 — 2026-10-10
Количество дней: 10

Подтвердить оформление?
Ответьте «да» или «нет».

**User:** да

**Assistant:** Заявка на отпуск успешно создана.

Номер заявки: VAC-2026-001
Период: 2026-10-01 — 2026-10-10
Количество дней: 10

## Workflow

**Selected route:** `vacation`

**Executed nodes:** `classify_request → vacation_workflow → vacation_workflow → vacation_workflow → vacation_workflow`

## Tool calls

- `check_vacation_balance`
- `create_vacation_request`
  - Args: `{'start_date': datetime.date(2026, 10, 1), 'end_date': datetime.date(2026, 10, 10)}`

## Final state

```
{'user_goal': 'да',
 'selected_route': 'vacation',
 'current_step': 'finished',
 'vacation': {'start_date': datetime.date(2026, 10, 1),
              'end_date': datetime.date(2026, 10, 10),
              'available_days': 14,
              'requested_days': 10},
 'business_trip': {'start_date': None,
                   'end_date': None,
                   'destination': None,
                   'purpose': None},
 'tool_calls': [{'tool': 'check_vacation_balance', 'args': {}},
                {'tool': 'create_vacation_request',
                 'args': {'start_date': datetime.date(2026, 10, 1),
                          'end_date': datetime.date(2026, 10, 10)}}],
 'observations': [{'tool': 'check_vacation_balance',
                   'result': {'available_days': 14}},
                  {'tool': 'create_vacation_request',
                   'result': {'request_id': 'VAC-2026-001',
                              'status': 'created',
                              'start_date': datetime.date(2026, 10, 1),
                              'end_date': datetime.date(2026, 10, 10)}}],
 'executed_nodes': ['classify_request',
                    'vacation_workflow',
                    'vacation_workflow',
                    'vacation_workflow',
                    'vacation_workflow'],
 'confirmation_required': False,
 'confirmed': True,
 'final_answer': 'Заявка на отпуск успешно создана.\n'
                 '\n'
                 'Номер заявки: VAC-2026-001\n'
                 'Период: 2026-10-01 — 2026-10-10\n'
                 'Количество дней: 10',
 'finished': True}
```

## Final answer

Заявка на отпуск успешно создана.

Номер заявки: VAC-2026-001
Период: 2026-10-01 — 2026-10-10
Количество дней: 10

---

[PASS] test_vacation_success

[PASS] vacation_success

---

## TEST: test_business_trip_success

## Dialog

**User:** хочу в командировку

**Assistant:** Укажите дату начала командировки в формате ДД.ММ.ГГГГ.

**User:** 01.11.2026

**Assistant:** Укажите дату окончания командировки в формате ДД.ММ.ГГГГ.

**User:** 05.11.2026

**Assistant:** Введите город назначения командировки.

**User:** Бухарест

**Assistant:** Введите цель командировки.

**User:** встреча с клиентом

**Assistant:** Проверьте данные заявки:

Период: 2026-11-01 — 2026-11-05
Направление: Бухарест
Цель: встреча с клиентом

Подтвердить оформление?
Ответьте «да» или «нет».

**User:** да

**Assistant:** Заявка на командировку успешно создана.

Номер заявки: TRIP-2026-001
Период: 2026-11-01 — 2026-11-05
Направление: Бухарест
Цель: встреча с клиентом

## Workflow

**Selected route:** `business_trip`

**Executed nodes:** `classify_request → business_trip_workflow → business_trip_workflow → business_trip_workflow → business_trip_workflow → business_trip_workflow → business_trip_workflow`

## Tool calls

- `check_business_trip_policy`
  - Args: `{'destination': 'Бухарест'}`
- `create_business_trip_request`
  - Args: `{'start_date': datetime.date(2026, 11, 1), 'end_date': datetime.date(2026, 11, 5), 'destination': 'Бухарест', 'purpose': 'встреча с клиентом'}`

## Final state

```
{'user_goal': 'да',
 'selected_route': 'business_trip',
 'current_step': 'finished',
 'vacation': {'start_date': None,
              'end_date': None,
              'available_days': None,
              'requested_days': None},
 'business_trip': {'start_date': datetime.date(2026, 11, 1),
                   'end_date': datetime.date(2026, 11, 5),
                   'destination': 'Бухарест',
                   'purpose': 'встреча с клиентом'},
 'tool_calls': [{'tool': 'check_business_trip_policy',
                 'args': {'destination': 'Бухарест'}},
                {'tool': 'create_business_trip_request',
                 'args': {'start_date': datetime.date(2026, 11, 1),
                          'end_date': datetime.date(2026, 11, 5),
                          'destination': 'Бухарест',
                          'purpose': 'встреча с клиентом'}}],
 'observations': [{'tool': 'check_business_trip_policy',
                   'result': {'allowed': True,
                              'destination': 'Бухарест',
                              'daily_limit': 100}},
                  {'tool': 'create_business_trip_request',
                   'result': {'request_id': 'TRIP-2026-001',
                              'status': 'created',
                              'start_date': datetime.date(2026, 11, 1),
                              'end_date': datetime.date(2026, 11, 5),
                              'destination': 'Бухарест',
                              'purpose': 'встреча с клиентом'}}],
 'executed_nodes': ['classify_request',
                    'business_trip_workflow',
                    'business_trip_workflow',
                    'business_trip_workflow',
                    'business_trip_workflow',
                    'business_trip_workflow',
                    'business_trip_workflow'],
 'confirmation_required': False,
 'confirmed': True,
 'final_answer': 'Заявка на командировку успешно создана.\n'
                 '\n'
                 'Номер заявки: TRIP-2026-001\n'
                 'Период: 2026-11-01 — 2026-11-05\n'
                 'Направление: Бухарест\n'
                 'Цель: встреча с клиентом',
 'finished': True}
```

## Final answer

Заявка на командировку успешно создана.

Номер заявки: TRIP-2026-001
Период: 2026-11-01 — 2026-11-05
Направление: Бухарест
Цель: встреча с клиентом

---

[PASS] test_business_trip_success

[PASS] business_trip_success

---

## TEST: test_vacation_exceeds_balance

## Dialog

**User:** хочу в отпуск

**Assistant:** Укажите дату начала отпуска в формате ДД.ММ.ГГГГ.

**User:** 10.10.2026

**Assistant:** Укажите дату окончания отпуска в формате ДД.ММ.ГГГГ.

**User:** 10.10.2027

**Assistant:** Невозможно оформить отпуск.
Доступно дней: 14
Запрошено дней: 366

## Workflow

**Selected route:** `vacation`

**Executed nodes:** `classify_request → vacation_workflow → vacation_workflow → vacation_workflow`

## Tool calls

- `check_vacation_balance`

## Final state

```
{'user_goal': '10.10.2027',
 'selected_route': 'vacation',
 'current_step': 'finished',
 'vacation': {'start_date': datetime.date(2026, 10, 10),
              'end_date': datetime.date(2027, 10, 10),
              'available_days': 14,
              'requested_days': 366},
 'business_trip': {'start_date': None,
                   'end_date': None,
                   'destination': None,
                   'purpose': None},
 'tool_calls': [{'tool': 'check_vacation_balance', 'args': {}}],
 'observations': [{'tool': 'check_vacation_balance',
                   'result': {'available_days': 14}}],
 'executed_nodes': ['classify_request',
                    'vacation_workflow',
                    'vacation_workflow',
                    'vacation_workflow'],
 'confirmation_required': False,
 'confirmed': False,
 'final_answer': 'Невозможно оформить отпуск.\n'
                 'Доступно дней: 14\n'
                 'Запрошено дней: 366',
 'finished': True}
```

## Final answer

Невозможно оформить отпуск.
Доступно дней: 14
Запрошено дней: 366

---

[PASS] test_vacation_exceeds_balance

[PASS] vacation_exceeds_balance

---

## TEST: test_vacation_cancel

## Dialog

**User:** хочу в отпуск

**Assistant:** Укажите дату начала отпуска в формате ДД.ММ.ГГГГ.

**User:** 01.10.2026

**Assistant:** Укажите дату окончания отпуска в формате ДД.ММ.ГГГГ.

**User:** 10.10.2026

**Assistant:** Проверьте данные заявки:

Отпуск: 2026-10-01 — 2026-10-10
Количество дней: 10

Подтвердить оформление?
Ответьте «да» или «нет».

**User:** нет

**Assistant:** Оформление отпуска отменено.

## Workflow

**Selected route:** `vacation`

**Executed nodes:** `classify_request → vacation_workflow → vacation_workflow → vacation_workflow → vacation_workflow`

## Tool calls

- `check_vacation_balance`

## Final state

```
{'user_goal': 'нет',
 'selected_route': 'vacation',
 'current_step': 'finished',
 'vacation': {'start_date': datetime.date(2026, 10, 1),
              'end_date': datetime.date(2026, 10, 10),
              'available_days': 14,
              'requested_days': 10},
 'business_trip': {'start_date': None,
                   'end_date': None,
                   'destination': None,
                   'purpose': None},
 'tool_calls': [{'tool': 'check_vacation_balance', 'args': {}}],
 'observations': [{'tool': 'check_vacation_balance',
                   'result': {'available_days': 14}}],
 'executed_nodes': ['classify_request',
                    'vacation_workflow',
                    'vacation_workflow',
                    'vacation_workflow',
                    'vacation_workflow'],
 'confirmation_required': False,
 'confirmed': False,
 'final_answer': 'Оформление отпуска отменено.',
 'finished': True}
```

## Final answer

Оформление отпуска отменено.

---

[PASS] test_vacation_cancel

[PASS] vacation_cancel

---

## TEST: test_business_trip_cancel

## Dialog

**User:** хочу в командировку

**Assistant:** Укажите дату начала командировки в формате ДД.ММ.ГГГГ.

**User:** 01.11.2026

**Assistant:** Укажите дату окончания командировки в формате ДД.ММ.ГГГГ.

**User:** 05.11.2026

**Assistant:** Введите город назначения командировки.

**User:** Бухарест

**Assistant:** Введите цель командировки.

**User:** встреча с клиентом

**Assistant:** Проверьте данные заявки:

Период: 2026-11-01 — 2026-11-05
Направление: Бухарест
Цель: встреча с клиентом

Подтвердить оформление?
Ответьте «да» или «нет».

**User:** нет

**Assistant:** Оформление командировки отменено.

## Workflow

**Selected route:** `business_trip`

**Executed nodes:** `classify_request → business_trip_workflow → business_trip_workflow → business_trip_workflow → business_trip_workflow → business_trip_workflow → business_trip_workflow`

## Tool calls

- `check_business_trip_policy`
  - Args: `{'destination': 'Бухарест'}`

## Final state

```
{'user_goal': 'нет',
 'selected_route': 'business_trip',
 'current_step': 'finished',
 'vacation': {'start_date': None,
              'end_date': None,
              'available_days': None,
              'requested_days': None},
 'business_trip': {'start_date': datetime.date(2026, 11, 1),
                   'end_date': datetime.date(2026, 11, 5),
                   'destination': 'Бухарест',
                   'purpose': 'встреча с клиентом'},
 'tool_calls': [{'tool': 'check_business_trip_policy',
                 'args': {'destination': 'Бухарест'}}],
 'observations': [{'tool': 'check_business_trip_policy',
                   'result': {'allowed': True,
                              'destination': 'Бухарест',
                              'daily_limit': 100}}],
 'executed_nodes': ['classify_request',
                    'business_trip_workflow',
                    'business_trip_workflow',
                    'business_trip_workflow',
                    'business_trip_workflow',
                    'business_trip_workflow',
                    'business_trip_workflow'],
 'confirmation_required': False,
 'confirmed': False,
 'final_answer': 'Оформление командировки отменено.',
 'finished': True}
```

## Final answer

Оформление командировки отменено.

---

[PASS] test_business_trip_cancel

## [PASS] business_trip_cancel

## RESULT: 6/6 tests passed

### подведем итоги:

| Аспект              | Custom flow                                                  | LangGraph                                                |
| ------------------- | ------------------------------------------------------------ | -------------------------------------------------------- |
| Сложность кода      | Проще для небольшого workflow                                | Больше boilerplate из-за построения графа                |
| Видимость workflow  | Логика переходов находится непосредственно в коде            | Структура workflow явно представлена в виде графа        |
| Работа со state     | `dict`, структуру которого необходимо контролировать вручную | `TypedDict` явно определяет структуру состояния          |
| Conditional routing | Реализован через `if/elif`                                   | Реализован через conditional edges                       |
| Nodes               | Функции вызываются вручную                                   | Каждый этап представлен отдельным node                   |
| Debug / tracing     | Необходимо самостоятельно добавлять `print` / logging        | Структуру графа и выполнение nodes проще отслеживать     |
| Масштабирование     | При увеличении количества сценариев код становится сложнее   | Новые nodes и routes можно добавлять в существующий граф |
| Визуализация        | Необходимо реализовывать отдельно                            | Граф можно автоматически получить в формате Mermaid      |
| Контроль workflow   | Полностью реализуется вручную                                | Workflow явно описан через nodes и edges                 |
| Для данного задания | Простой и понятный вариант                                   | Лучше соответствует требованиям задания                  |

В предыдущей работе workflow был реализован вручную. Такой подход хорошо подходит для небольшого количества шагов, поскольку позволяет напрямую контролировать всю логику выполнения и не требует использования дополнительного framework.

При переносе workflow на **LangGraph** основная бизнес-логика сохранилась, но структура workflow стала более формальной и наглядной.

### В новой реализации:

- `AgentState` описывает общее состояние workflow;
- состояние для отпуска и командировки структурировано в отдельные секции;
- каждый этап workflow реализован как отдельный node;
- переходы между этапами определены через edges;
- выбор между `vacation`, `business_trip` и `clarification` реализован через conditional edge;
- workflow можно визуализировать в виде графа;
- выполнение сценариев можно отслеживать по списку выполненных nodes и tool calls;
- основные сценарии проверяются автоматизированными тестами.

Отдельно была улучшена обработка `clarification`. Запрос на уточнение не должен приводить к окончанию диалога, поэтому после `clarification` текущий запуск графа завершается и возвращает состояние application layer, а следующее сообщение пользователя снова передается в `classify_request`. Это позволило продолжить диалог и выбрать соответствующий workflow.

Для небольшого workflow использование LangGraph добавляет некоторый boilerplate по сравнению с custom implementation. Однако при увеличении количества nodes, conditional routes и сценариев его преимущества становятся более заметными: структура workflow остается явной, а новые ветки можно добавлять без существенного усложнения основной логики.

Таким образом, **для данного небольшого workflow custom implementation является более простой**, но **LangGraph лучше подходит для структурированного представления и дальнейшего масштабирования workflow**. Кроме того, LangGraph непосредственно соответствует модели `State → Nodes → Edges → Conditional Routing`, которая является основной частью данного задания.

### Итого

В рамках работы custom agent workflow из предыдущего задания был перенесен на **LangGraph**.

В результате были реализованы:

- State на основе `TypedDict`;
- отдельные структуры состояния для `vacation` и `business_trip`;
- nodes для классификации запроса, clarification и выполнения workflow;
- обычные edges;
- conditional routing;
- продолжение диалога после `clarification`;
- вызовы инструментов для проверки данных и создания заявок;
- автоматизированные тесты основных сценариев;
- вывод диалогов, выполненных nodes и tool calls;
- визуализация LangGraph workflow через Mermaid.
