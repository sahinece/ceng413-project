from types import SimpleNamespace

from status import (
    calc_requirement_status,
    calc_test_status,
    latest_test_status,
    requirement_status,
)


def test_any_failed_step_means_failed():
    assert calc_test_status(["passed", "failed", "passed"]) == "failed"


def test_all_passed_means_passed():
    assert calc_test_status(["passed", "passed"]) == "passed"


def test_no_steps_run_means_not_run():
    assert calc_test_status(["not_run", "not_run"]) == "not_run"


def test_no_steps_means_not_run():
    assert calc_test_status([]) == "not_run"


def test_some_steps_run_means_in_progress():
    assert calc_test_status(["passed", "not_run"]) == "in_progress"
 

def test_requirement_without_tests_is_no_tests():
    assert calc_requirement_status([]) == "no_tests"


def test_requirement_with_a_failed_test_is_failed():
    assert calc_requirement_status(["passed", "failed", "not_run"]) == "failed"


def test_requirement_with_all_passed_is_verified():
    assert calc_requirement_status(["passed", "passed"]) == "verified"


def test_requirement_with_tests_not_run_is_waiting():
    assert calc_requirement_status(["passed", "not_run"]) == "waiting"


def test_requirement_with_test_in_progress_is_waiting():
    assert calc_requirement_status(["in_progress", "passed"]) == "waiting"   


def make_run(*results):
    return SimpleNamespace(results=[SimpleNamespace(result=r) for r in results])


def make_test_case(*runs):
    return SimpleNamespace(runs=list(runs))


def test_test_case_without_runs_is_not_run():
    assert latest_test_status(make_test_case()) == "not_run"


def test_latest_run_counts():
    tc = make_test_case(make_run("passed", "passed"), make_run("failed"))
    assert latest_test_status(tc) == "passed"


def test_requirement_status_uses_latest_runs():
    passed_tc = make_test_case(make_run("passed"))
    failed_tc = make_test_case(make_run("failed"))
    req = SimpleNamespace(test_cases=[passed_tc, failed_tc])
    assert requirement_status(req) == "failed"


def test_requirement_status_without_test_cases_is_no_tests():
    assert requirement_status(SimpleNamespace(test_cases=[])) == "no_tests"