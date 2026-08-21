from test_langgraph_flow import (
    test_clarification_then_vacation,
    test_vacation_success,
    test_business_trip_success,
    test_vacation_exceeds_balance,
    test_vacation_cancel,
    test_business_trip_cancel,
)


TESTS = [
    (
        "clarification",
        test_clarification_then_vacation,
    ),
    (
        "vacation_success",
        test_vacation_success,
    ),
    (
        "business_trip_success",
        test_business_trip_success,
    ),
    (
        "vacation_exceeds_balance",
        test_vacation_exceeds_balance,
    ),
    (
        "vacation_cancel",
        test_vacation_cancel,
    ),
    (
        "business_trip_cancel",
        test_business_trip_cancel,
    ),
]


def main():

    print("-" * 60)
    print("LANGGRAPH WORKFLOW TESTS")
    print("-" * 60)

    passed = 0

    for name, test_function in TESTS:

        try:

            test_function()

            print(
                f"\n[PASS] {name}"
            )

            passed += 1

        except AssertionError as error:

            print(
                f"\n[FAIL] {name}"
            )

            if error:
                print(
                    f"       {error}"
                )

        except Exception as error:

            print(
                f"\n[ERROR] {name}"
            )

            print(
                f"        {type(error).__name__}: "
                f"{error}"
            )

    print("-" * 60)

    print(
        f"RESULT: "
        f"{passed}/{len(TESTS)} tests passed"
    )

    print("-" * 60)

    if passed != len(TESTS):
        raise SystemExit(1)


if __name__ == "__main__":
    main()