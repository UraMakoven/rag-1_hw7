------------------------------------------------------------
LANGGRAPH WORKFLOW TESTS
------------------------------------------------------------

----------------------------------------------------------------------
TEST: test_clarification_then_vacation
----------------------------------------------------------------------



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


----------------------------------------------------------------------



[PASS] test_clarification_then_vacation

[PASS] clarification

----------------------------------------------------------------------
TEST: test_vacation_success
----------------------------------------------------------------------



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


----------------------------------------------------------------------



[PASS] test_vacation_success

[PASS] vacation_success

----------------------------------------------------------------------
TEST: test_business_trip_success
----------------------------------------------------------------------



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


----------------------------------------------------------------------



[PASS] test_business_trip_success

[PASS] business_trip_success

----------------------------------------------------------------------
TEST: test_vacation_exceeds_balance
----------------------------------------------------------------------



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


----------------------------------------------------------------------



[PASS] test_vacation_exceeds_balance

[PASS] vacation_exceeds_balance

----------------------------------------------------------------------
TEST: test_vacation_cancel
----------------------------------------------------------------------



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


----------------------------------------------------------------------



[PASS] test_vacation_cancel

[PASS] vacation_cancel

----------------------------------------------------------------------
TEST: test_business_trip_cancel
----------------------------------------------------------------------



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


----------------------------------------------------------------------



[PASS] test_business_trip_cancel

[PASS] business_trip_cancel
------------------------------------------------------------
RESULT: 6/6 tests passed
------------------------------------------------------------
