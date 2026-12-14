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