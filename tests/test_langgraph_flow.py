import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1]),
)

from scripts.langgraph_flow import (
    app,
    create_initial_state,
)


def run_dialog(messages: list[str]):

    state = create_initial_state(
        messages[0]
    )

    state = app.invoke(state)

    for message in messages[1:]:

        if state["finished"]:
            break

        state["user_goal"] = message

        state = app.invoke(state)

    return state


# ============================================================
# 1. CLARIFICATION
# ============================================================

def test_clarification_then_vacation():

    state = run_dialog([
        "привет",
        "хочу в отпуск",
        "01.10.2026",
        "10.10.2026",
        "да",
    ])

    assert state["selected_route"] == "vacation"

    assert state["finished"] is True

    assert state["confirmed"] is True

    nodes = state["executed_nodes"]

    assert nodes[0:2] == [
        "classify_request",
        "clarification",
    ]

    assert nodes[2] == "classify_request"

    assert "vacation_workflow" in nodes

    assert nodes.count("classify_request") == 2


# ============================================================
# 2. VACATION
# ============================================================

def test_vacation_success():

    state = run_dialog([
        "хочу в отпуск",
        "01.10.2026",
        "10.10.2026",
        "да",
    ])

    assert state["selected_route"] == "vacation"

    # Classifier should execute only once.
    assert state["executed_nodes"].count(
        "classify_request"
    ) == 1

    assert state["executed_nodes"].count(
        "vacation_workflow"
    ) == 4

    vacation = state["vacation"]

    assert vacation["start_date"] == "01.10.2026"

    assert vacation["end_date"] == "10.10.2026"

    assert vacation["available_days"] == 14

    assert vacation["requested_days"] == 10

    assert state["confirmed"] is True

    assert state["finished"] is True

    assert (
        "Заявка на отпуск успешно создана."
        in state["final_answer"]
    )

    assert len(state["tool_calls"]) == 2

    assert (
        state["tool_calls"][0]["tool"]
        == "check_vacation_balance"
    )

    assert (
        state["tool_calls"][1]["tool"]
        == "create_vacation_request"
    )


# ============================================================
# 3. BUSINESS TRIP
# ============================================================

def test_business_trip_success():

    state = run_dialog([
        "хочу в командировку",
        "01.11.2026",
        "05.11.2026",
        "Бухарест",
        "встреча с клиентом",
        "да",
    ])

    assert state["selected_route"] == "business_trip"

    assert state["executed_nodes"].count(
        "classify_request"
    ) == 1

    assert state["executed_nodes"].count(
        "business_trip_workflow"
    ) == 6

    trip = state["business_trip"]

    assert trip["start_date"] == "01.11.2026"

    assert trip["end_date"] == "05.11.2026"

    assert trip["destination"] == "Бухарест"

    assert trip["purpose"] == "встреча с клиентом"

    assert state["confirmed"] is True

    assert state["finished"] is True

    assert (
        "Заявка на командировку успешно создана."
        in state["final_answer"]
    )

    assert len(state["tool_calls"]) == 2

    assert (
        state["tool_calls"][0]["tool"]
        == "check_business_trip_policy"
    )

    assert (
        state["tool_calls"][1]["tool"]
        == "create_business_trip_request"
    )


# ============================================================
# 4. VACATION LIMIT
# ============================================================

def test_vacation_exceeds_balance():

    state = run_dialog([
        "хочу в отпуск",
        "10.10.2026",
        "10.10.2027",
    ])

    vacation = state["vacation"]

    assert state["selected_route"] == "vacation"

    assert vacation["requested_days"] == 366

    assert vacation["available_days"] == 14

    assert state["finished"] is True

    assert (
        "Невозможно оформить отпуск."
        in state["final_answer"]
    )

    assert len(state["tool_calls"]) == 1


# ============================================================
# 5. VACATION CANCEL
# ============================================================

def test_vacation_cancel():

    state = run_dialog([
        "хочу в отпуск",
        "01.10.2026",
        "10.10.2026",
        "нет",
    ])

    assert state["selected_route"] == "vacation"

    assert state["confirmed"] is False

    assert state["finished"] is True

    assert (
        state["final_answer"]
        == "Оформление отпуска отменено."
    )

    assert len(state["tool_calls"]) == 1


# ============================================================
# 6. BUSINESS TRIP CANCEL
# ============================================================

def test_business_trip_cancel():

    state = run_dialog([
        "хочу в командировку",
        "01.11.2026",
        "05.11.2026",
        "Бухарест",
        "встреча с клиентом",
        "нет",
    ])

    assert state["selected_route"] == "business_trip"

    assert state["confirmed"] is False

    assert state["finished"] is True

    assert (
        state["final_answer"]
        == "Оформление командировки отменено."
    )

    assert len(state["tool_calls"]) == 1