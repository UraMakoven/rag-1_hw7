import sys
from datetime import date
from pathlib import Path
from functools import wraps
from pprint import pprint

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1]),
)

from scripts.langgraph_flow import (
    app,
    create_initial_state,
)

def dialog_test(messages: list[str]):
    def decorator(test_function):

        @wraps(test_function)
        def wrapper():

            print(f"\n{'-' * 70}")
            print(f"TEST: {test_function.__name__}")
            print(f"{'-' * 70}\n")

            state = create_initial_state(
                messages[0]
            )

            print("\n\n## Dialog\n")

            print(f"**User:** {messages[0]}\n")

            state = app.invoke(state)

            print(
                f"**Assistant:** "
                f"{state['final_answer']}"
            )

            for message in messages[1:]:

                if state["finished"]:
                    break

                state["user_goal"] = message

                print()
                print(f"**User:** {message}\n")

                state = app.invoke(state)

                print(
                    f"**Assistant:** "
                    f"{state['final_answer']}"
                )

            print("\n\n## Workflow\n")

            print(
                f"**Selected route:** "
                f"`{state['selected_route']}`"
            )

            print()

            print(
                "**Executed nodes:** "
                f"`{' → '.join(state['executed_nodes'])}`"
            )

            print("\n\n## Tool calls\n")

            if state["tool_calls"]:

                for call in state["tool_calls"]:

                    print(
                        f"- `{call['tool']}`"
                    )

                    if call["args"]:
                        print(
                            f"  - Args: `{call['args']}`"
                        )

            else:

                print("No tool calls.")

            print("\n\n## Final state\n")

            print("```")
            pprint(
                state,
                sort_dicts=False,
            )
            print("```")

            print("\n\n## Final answer\n")

            print(state["final_answer"])

            print(f"\n\n{ '-' * 70 }\n")

            # Run actual test assertions.
            test_function(state)

            print(
                f"\n\n[PASS] {test_function.__name__}"
            )

            return state

        return wrapper

    return decorator

# ============================================================
# 1. CLARIFICATION
# ============================================================

@dialog_test([
    "привет",
    "хочу в отпуск",
    "01.10.2026",
    "10.10.2026",
    "да",
])
def test_clarification_then_vacation(state):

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
@dialog_test([
    "хочу в отпуск",
    "01.10.2026",
    "10.10.2026",
    "да",
])
def test_vacation_success(state):

    assert state["selected_route"] == "vacation"

    assert state["executed_nodes"].count(
        "classify_request"
    ) == 1

    assert state["executed_nodes"].count(
        "vacation_workflow"
    ) == 4

    vacation = state["vacation"]

    assert vacation["start_date"] == date(2026, 10, 1)

    assert vacation["end_date"] == date(2026, 10, 10)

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

@dialog_test([
        "хочу в командировку",
        "01.11.2026",
        "05.11.2026",
        "Бухарест",
        "встреча с клиентом",
        "да",
    ])
def test_business_trip_success(state):

    assert state["selected_route"] == "business_trip"

    assert state["executed_nodes"].count(
        "classify_request"
    ) == 1

    assert state["executed_nodes"].count(
        "business_trip_workflow"
    ) == 6

    trip = state["business_trip"]

    assert trip["start_date"] == date(2026, 11, 1)

    assert trip["end_date"] == date(2026, 11, 5)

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
@dialog_test([
        "хочу в отпуск",
        "10.10.2026",
        "10.10.2027",
    ])
def test_vacation_exceeds_balance(state):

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

@dialog_test([
        "хочу в отпуск",
        "01.10.2026",
        "10.10.2026",
        "нет",
    ])
def test_vacation_cancel(state):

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

@dialog_test([
        "хочу в командировку",
        "01.11.2026",
        "05.11.2026",
        "Бухарест",
        "встреча с клиентом",
        "нет",
    ])
def test_business_trip_cancel(state):

    assert state["selected_route"] == "business_trip"

    assert state["confirmed"] is False

    assert state["finished"] is True

    assert (
        state["final_answer"]
        == "Оформление командировки отменено."
    )

    assert len(state["tool_calls"]) == 1