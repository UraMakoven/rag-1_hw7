from __future__ import annotations

from datetime import datetime, date
from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph


# ============================================================
# DATA STRUCTURES
# ============================================================

class VacationData(TypedDict):
    start_date: date | None
    end_date: date | None
    available_days: int | None
    requested_days: int | None


class BusinessTripData(TypedDict):
    start_date: date | None
    end_date: date | None
    destination: str | None
    purpose: str | None


class AgentState(TypedDict):
    # Common workflow state
    user_goal: str
    selected_route: str | None
    current_step: str

    # Workflow-specific state
    vacation: VacationData
    business_trip: BusinessTripData

    # Agent execution state
    tool_calls: list[dict[str, Any]]
    observations: list[dict[str, Any]]
    executed_nodes: list[str]

    # Confirmation
    confirmation_required: bool
    confirmed: bool

    # Result
    final_answer: str | None
    finished: bool


# ============================================================
# MOCK TOOLS
# ============================================================

def check_vacation_balance() -> dict[str, Any]:
    return {
        "available_days": 14,
    }


def create_vacation_request(
    start_date: date,
    end_date: date,
) -> dict[str, Any]:
    return {
        "request_id": "VAC-2026-001",
        "status": "created",
        "start_date": start_date,
        "end_date": end_date,
    }


def check_business_trip_policy(
    destination: str,
) -> dict[str, Any]:
    return {
        "allowed": True,
        "destination": destination,
        "daily_limit": 100,
    }


def create_business_trip_request(
    start_date: date,
    end_date: date,
    destination: str,
    purpose: str,
) -> dict[str, Any]:
    return {
        "request_id": "TRIP-2026-001",
        "status": "created",
        "start_date": start_date,
        "end_date": end_date,
        "destination": destination,
        "purpose": purpose,
    }


# ============================================================
# HELPERS
# ============================================================

def trace_node(
    state: AgentState,
    node_name: str,
) -> list[str]:

    nodes = list(state["executed_nodes"])

    nodes.append(node_name)

    return nodes


def parse_date(value: str) -> date | None:

    try:
        return datetime.strptime(
            value.strip(),
            "%d.%m.%Y",
        ).date()
    except ValueError:
        return None


def calculate_days(
    start_date: date | None,
    end_date: date | None,
) -> int | None:

    # start = parse_date(start_date)
    # end = parse_date(end_date)

    if start_date is None or end_date is None:
        return None

    if end_date < start_date:
        return None

    return (end_date - start_date).days + 1


def is_confirmation(message: str) -> bool:

    return message.lower().strip() in {
        "да",
        "д",
        "yes",
        "y",
        "подтверждаю",
        "подтвердить",
    }


def is_rejection(message: str) -> bool:

    return message.lower().strip() in {
        "нет",
        "н",
        "no",
        "n",
        "отмена",
        "отменить",
    }


def add_tool_call(
    state: AgentState,
    tool_name: str,
    args: dict[str, Any],
    result: dict[str, Any],
) -> tuple[
    list[dict[str, Any]],
    list[dict[str, Any]],
]:

    tool_calls = list(state["tool_calls"])
    observations = list(state["observations"])

    tool_calls.append({
        "tool": tool_name,
        "args": args,
    })

    observations.append({
        "tool": tool_name,
        "result": result,
    })

    return tool_calls, observations


# ============================================================
# ROUTING
# ============================================================

def determine_route(message: str) -> str:

    message_lower = message.lower()

    if "отпуск" in message_lower:
        return "vacation"

    if "командиров" in message_lower:
        return "business_trip"

    return "clarification"


# ============================================================
# NODE: CLASSIFY REQUEST
# ============================================================

def classify_request(
    state: AgentState,
) -> dict[str, Any]:

    route = determine_route(
        state["user_goal"]
    )

    return {
        "selected_route": route,
        "current_step": "workflow",
        "executed_nodes": trace_node(
            state,
            "classify_request",
        ),
    }


# ============================================================
# NODE: VACATION
# ============================================================

def vacation_workflow(
    state: AgentState,
) -> dict[str, Any]:

    vacation = state["vacation"]
    message = state["user_goal"]

    updates: dict[str, Any] = {
        "executed_nodes": trace_node(
            state,
            "vacation_workflow",
        ),
    }

    # --------------------------------------------------------
    # Start date
    # --------------------------------------------------------

    if vacation["start_date"] is None:

        date = parse_date(message)

        if date is None:

            updates["current_step"] = "collect_start_date"

            updates["final_answer"] = (
                "Укажите дату начала отпуска "
                "в формате ДД.ММ.ГГГГ."
            )

            return updates

        updated_vacation = dict(vacation)

        updated_vacation["start_date"] = date
        # (
        #     date.strftime("%d.%m.%Y")
        # )

        updates["vacation"] = updated_vacation
        updates["current_step"] = "collect_end_date"

        updates["final_answer"] = (
            "Укажите дату окончания отпуска "
            "в формате ДД.ММ.ГГГГ."
        )

        return updates

    # --------------------------------------------------------
    # End date
    # --------------------------------------------------------

    if vacation["end_date"] is None:

        date = parse_date(message)

        if date is None:

            updates["current_step"] = "collect_end_date"

            updates["final_answer"] = (
                "Укажите дату окончания отпуска "
                "в формате ДД.ММ.ГГГГ."
            )

            return updates

        updated_vacation = dict(vacation)

        updated_vacation["end_date"] = date
        # (
        #     date.strftime("%d.%m.%Y")
        # )

        requested_days = calculate_days(
            updated_vacation["start_date"],
            updated_vacation["end_date"],
        )

        if requested_days is None:

            updated_vacation["start_date"] = None
            updated_vacation["end_date"] = None

            updates["vacation"] = updated_vacation

            updates["current_step"] = "collect_start_date"

            updates["final_answer"] = (
                "Дата окончания не может быть раньше "
                "даты начала.\n"
                "Укажите дату начала отпуска."
            )

            return updates

        updated_vacation["requested_days"] = requested_days

        updates["vacation"] = updated_vacation
        updates["current_step"] = "check_balance"

        # Continue processing balance in the same node.
        vacation = updated_vacation

    # --------------------------------------------------------
    # Check vacation balance
    # --------------------------------------------------------

    if vacation["available_days"] is None:

        result = check_vacation_balance()

        tool_calls, observations = add_tool_call(
            state,
            "check_vacation_balance",
            {},
            result,
        )

        updated_vacation = dict(vacation)

        updated_vacation["available_days"] = (
            result["available_days"]
        )

        updates["vacation"] = updated_vacation
        updates["tool_calls"] = tool_calls
        updates["observations"] = observations

        vacation = updated_vacation

    # --------------------------------------------------------
    # Check balance
    # --------------------------------------------------------

    requested_days = vacation["requested_days"]
    available_days = vacation["available_days"]

    if (
        requested_days is not None
        and available_days is not None
        and requested_days > available_days
    ):

        updates["current_step"] = "finished"
        updates["finished"] = True

        updates["final_answer"] = (
            "Невозможно оформить отпуск.\n"
            f"Доступно дней: {available_days}\n"
            f"Запрошено дней: {requested_days}"
        )

        return updates

    # --------------------------------------------------------
    # Confirmation
    # --------------------------------------------------------

    if not state["confirmation_required"]:

        updates["current_step"] = "confirmation"
        updates["confirmation_required"] = True

        updates["final_answer"] = (
            "Проверьте данные заявки:\n\n"
            f"Отпуск: {vacation['start_date']} — "
            f"{vacation['end_date']}\n"
            f"Количество дней: {requested_days}\n\n"
            "Подтвердить оформление?\n"
            "Ответьте «да» или «нет»."
        )

        return updates

    # --------------------------------------------------------
    # Cancel
    # --------------------------------------------------------

    if is_rejection(message):

        updates["current_step"] = "finished"
        updates["finished"] = True
        updates["confirmed"] = False
        updates["confirmation_required"] = False

        updates["final_answer"] = (
            "Оформление отпуска отменено."
        )

        return updates

    # --------------------------------------------------------
    # Invalid confirmation
    # --------------------------------------------------------

    if not is_confirmation(message):

        updates["current_step"] = "confirmation"

        updates["final_answer"] = (
            "Пожалуйста, ответьте «да» "
            "для подтверждения или «нет» "
            "для отмены."
        )

        return updates

    # --------------------------------------------------------
    # Create request
    # --------------------------------------------------------

    result = create_vacation_request(
        start_date=vacation["start_date"],
        end_date=vacation["end_date"],
    )

    tool_calls, observations = add_tool_call(
        state,
        "create_vacation_request",
        {
            "start_date": vacation["start_date"],
            "end_date": vacation["end_date"],
        },
        result,
    )

    updates["tool_calls"] = tool_calls
    updates["observations"] = observations

    updates["confirmed"] = True
    updates["confirmation_required"] = False

    updates["current_step"] = "finished"
    updates["finished"] = True

    updates["final_answer"] = (
        "Заявка на отпуск успешно создана.\n\n"
        f"Номер заявки: {result['request_id']}\n"
        f"Период: {result['start_date']} — "
        f"{result['end_date']}\n"
        f"Количество дней: {requested_days}"
    )

    return updates


# ============================================================
# NODE: BUSINESS TRIP
# ============================================================

def business_trip_workflow(
    state: AgentState,
) -> dict[str, Any]:

    trip = state["business_trip"]
    message = state["user_goal"]

    updates: dict[str, Any] = {
        "executed_nodes": trace_node(
            state,
            "business_trip_workflow",
        ),
    }

    # --------------------------------------------------------
    # Start date
    # --------------------------------------------------------

    if trip["start_date"] is None:

        date = parse_date(message)

        if date is None:

            updates["current_step"] = "collect_start_date"

            updates["final_answer"] = (
                "Укажите дату начала командировки "
                "в формате ДД.ММ.ГГГГ."
            )

            return updates

        updated_trip = dict(trip)

        updated_trip["start_date"] = date
        # (
        #     date.strftime("%d.%m.%Y")
        # )

        updates["business_trip"] = updated_trip
        updates["current_step"] = "collect_end_date"

        updates["final_answer"] = (
            "Укажите дату окончания командировки "
            "в формате ДД.ММ.ГГГГ."
        )

        return updates

    # --------------------------------------------------------
    # End date
    # --------------------------------------------------------

    if trip["end_date"] is None:

        date = parse_date(message)

        if date is None:

            updates["current_step"] = "collect_end_date"

            updates["final_answer"] = (
                "Укажите дату окончания командировки "
                "в формате ДД.ММ.ГГГГ."
            )

            return updates

        updated_trip = dict(trip)

        updated_trip["end_date"] = date
        # (
        #     date.strftime("%d.%m.%Y")
        # )

        if calculate_days(
            updated_trip["start_date"],
            updated_trip["end_date"],
        ) is None:

            updated_trip["start_date"] = None
            updated_trip["end_date"] = None

            updates["business_trip"] = updated_trip
            updates["current_step"] = "collect_start_date"

            updates["final_answer"] = (
                "Дата окончания не может быть раньше "
                "даты начала.\n"
                "Укажите дату начала командировки."
            )

            return updates

        updates["business_trip"] = updated_trip
        updates["current_step"] = "collect_destination"

        return {
            **updates,
            "final_answer": (
                "Введите город назначения командировки."
            ),
        }

    # --------------------------------------------------------
    # Destination
    # --------------------------------------------------------

    if trip["destination"] is None:

        updated_trip = dict(trip)

        updated_trip["destination"] = message.strip()

        updates["business_trip"] = updated_trip
        updates["current_step"] = "collect_purpose"

        updates["final_answer"] = (
            "Введите цель командировки."
        )

        return updates

    # --------------------------------------------------------
    # Purpose
    # --------------------------------------------------------

    if trip["purpose"] is None:

        updated_trip = dict(trip)

        updated_trip["purpose"] = message.strip()

        updates["business_trip"] = updated_trip
        updates["current_step"] = "check_policy"

        trip = updated_trip

    # --------------------------------------------------------
    # Policy
    # --------------------------------------------------------

    policy_checked = any(
        observation["tool"]
        == "check_business_trip_policy"
        for observation in state["observations"]
    )

    if not policy_checked:

        result = check_business_trip_policy(
            destination=trip["destination"],
        )

        tool_calls, observations = add_tool_call(
            state,
            "check_business_trip_policy",
            {
                "destination": trip["destination"],
            },
            result,
        )

        updates["tool_calls"] = tool_calls
        updates["observations"] = observations

        if not result["allowed"]:

            updates["current_step"] = "finished"
            updates["finished"] = True

            updates["final_answer"] = (
                "Командировка не разрешена "
                "политикой компании."
            )

            return updates

    # --------------------------------------------------------
    # Confirmation
    # --------------------------------------------------------

    if not state["confirmation_required"]:

        updates["current_step"] = "confirmation"
        updates["confirmation_required"] = True

        updates["final_answer"] = (
            "Проверьте данные заявки:\n\n"
            f"Период: {trip['start_date']} — "
            f"{trip['end_date']}\n"
            f"Направление: {trip['destination']}\n"
            f"Цель: {trip['purpose']}\n\n"
            "Подтвердить оформление?\n"
            "Ответьте «да» или «нет»."
        )

        return updates

    # --------------------------------------------------------
    # Cancel
    # --------------------------------------------------------

    if is_rejection(message):

        updates["current_step"] = "finished"
        updates["finished"] = True
        updates["confirmed"] = False
        updates["confirmation_required"] = False

        updates["final_answer"] = (
            "Оформление командировки отменено."
        )

        return updates

    # --------------------------------------------------------
    # Invalid confirmation
    # --------------------------------------------------------

    if not is_confirmation(message):

        updates["current_step"] = "confirmation"

        updates["final_answer"] = (
            "Пожалуйста, ответьте «да» "
            "для подтверждения или «нет» "
            "для отмены."
        )

        return updates

    # --------------------------------------------------------
    # Create request
    # --------------------------------------------------------

    result = create_business_trip_request(
        start_date=trip["start_date"],
        end_date=trip["end_date"],
        destination=trip["destination"],
        purpose=trip["purpose"],
    )

    tool_calls, observations = add_tool_call(
        state,
        "create_business_trip_request",
        {
            "start_date": trip["start_date"],
            "end_date": trip["end_date"],
            "destination": trip["destination"],
            "purpose": trip["purpose"],
        },
        result,
    )

    updates["tool_calls"] = tool_calls
    updates["observations"] = observations

    updates["confirmed"] = True
    updates["confirmation_required"] = False

    updates["current_step"] = "finished"
    updates["finished"] = True

    updates["final_answer"] = (
        "Заявка на командировку успешно создана.\n\n"
        f"Номер заявки: {result['request_id']}\n"
        f"Период: {result['start_date']} — "
        f"{result['end_date']}\n"
        f"Направление: {result['destination']}\n"
        f"Цель: {result['purpose']}"
    )

    return updates


# ============================================================
# NODE: CLARIFICATION
# ============================================================

def clarification(
    state: AgentState,
) -> dict[str, Any]:

    return {
        "selected_route": None,
        "current_step": "waiting_for_route",
        "finished": False,
        "final_answer": (
            "Уточните, пожалуйста, что вы хотите оформить:\n"
            "1. Отпуск\n"
            "2. Командировку"
        ),
        "executed_nodes": trace_node(
            state,
            "clarification",
        ),
    }


# ============================================================
# ROUTING
# ============================================================

def initial_route(state: AgentState) -> str:

    if state["selected_route"] is not None:
        return state["selected_route"]

    return "classify_request"


def after_classification(
    state: AgentState,
) -> str:

    route = state["selected_route"]

    if route == "vacation":
        return "vacation_workflow"

    if route == "business_trip":
        return "business_trip_workflow"

    return "clarification"


# ============================================================
# GRAPH
# ============================================================

def build_graph():

    workflow = StateGraph(AgentState)

    workflow.add_node(
        "classify_request",
        classify_request,
    )

    workflow.add_node(
        "vacation_workflow",
        vacation_workflow,
    )

    workflow.add_node(
        "business_trip_workflow",
        business_trip_workflow,
    )

    workflow.add_node(
        "clarification",
        clarification,
    )

    # --------------------------------------------------------
    # START
    # --------------------------------------------------------

    workflow.add_conditional_edges(
        START,
        initial_route,
        {
            "classify_request": "classify_request",
            "vacation": "vacation_workflow",
            "business_trip": "business_trip_workflow",
            "clarification": "clarification",
        },
    )

    # --------------------------------------------------------
    # CLASSIFIER -> WORKFLOW
    # --------------------------------------------------------

    workflow.add_conditional_edges(
        "classify_request",
        after_classification,
        {
            "vacation_workflow": "vacation_workflow",
            "business_trip_workflow": "business_trip_workflow",
            "clarification": "clarification",
        },
    )

    # --------------------------------------------------------
    # END
    # --------------------------------------------------------

    workflow.add_edge(
        "vacation_workflow",
        END,
    )

    workflow.add_edge(
        "business_trip_workflow",
        END,
    )

    workflow.add_edge(
        "clarification",
        END,
    )

    return workflow.compile()


app = build_graph()


# ============================================================
# STATE FACTORY
# ============================================================

def create_initial_state(
    message: str,
) -> AgentState:

    return {
        "user_goal": message,

        "selected_route": None,
        "current_step": "routing",

        "vacation": {
            "start_date": None,
            "end_date": None,
            "available_days": None,
            "requested_days": None,
        },

        "business_trip": {
            "start_date": None,
            "end_date": None,
            "destination": None,
            "purpose": None,
        },

        "tool_calls": [],
        "observations": [],
        "executed_nodes": [],

        "confirmation_required": False,
        "confirmed": False,

        "final_answer": None,
        "finished": False,
    }


# ============================================================
# PROCESS MESSAGE
# ============================================================

def process_message(
    state: AgentState,
    message: str,
) -> AgentState:

    state["user_goal"] = message

    return app.invoke(state)

# ============================================================
# INTERACTIVE MODE
# ============================================================

def main():

    print("=" * 60)
    print("HR AGENT — LANGGRAPH")
    print("=" * 60)

    state = create_initial_state("")

    while not state["finished"]:

        message = input("\nUser: ").strip()

        if not message:
            continue

        if message.lower() in {
            "exit",
            "quit",
            "выход",
        }:
            print("Диалог завершён.")
            return

        state = process_message(
            state,
            message,
        )

        print(
            f"\nAssistant: "
            f"{state['final_answer']}"
        )

        print(
            f"\n{'=' * 60}\n"
            f"[Route] "
            f"{state['selected_route']}"
        )

        print(
            f"[Nodes] "
            f"{' → '.join(state['executed_nodes'])}"
            f"\n{'=' * 60}"
        )

    print("\nFinal state:")
    print(state)


if __name__ == "__main__":
    main()