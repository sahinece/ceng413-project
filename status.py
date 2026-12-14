def calc_test_status(step_results: list[str]) -> str:
    if "failed" in step_results:
        return "failed"
    if step_results and all(r == "passed" for r in step_results):
        return "passed"
    if all(r == "not_run" for r in step_results):
        return "not_run"
    return "in_progress"
def calc_requirement_status(test_statuses: list[str]) -> str:
    if not test_statuses:
        return "no_tests"
    if "failed" in test_statuses:
        return "failed"
    if all(s == "passed" for s in test_statuses):
        return "verified"
    return "waiting"


def latest_test_status(test_case) -> str:
    if not test_case.runs:
        return "not_run"
    return calc_test_status([r.result for r in test_case.runs[0].results])


def requirement_status(requirement) -> str:
    return calc_requirement_status(
        [latest_test_status(tc) for tc in requirement.test_cases]
    )
    