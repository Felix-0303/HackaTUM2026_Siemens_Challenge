import pytest

from bench.metrics import alarm_rack_ticks, intervention_rate, parse_seeds


def test_runner_uses_a_perception_and_reports_its_effective_threshold():
    from bench.run import make_perception
    from layer import perception_config
    from layer.perception import RackPerception

    perception, name, threshold = make_perception(perception_config.PRESENCE_THRESHOLD)

    assert isinstance(perception, RackPerception)
    assert (name, threshold) == ("layer", perception_config.PRESENCE_THRESHOLD)


def test_code_version_names_a_commit():
    from bench.run import code_version

    assert code_version() != "unknown"
    assert len(code_version().removesuffix("-dirty")) >= 7


def test_runner_refuses_a_threshold_that_a_perception_would_ignore():
    from bench.run import make_perception
    from layer import perception_config

    with pytest.raises(SystemExit):
        make_perception(perception_config.PRESENCE_THRESHOLD + 0.1)


def test_parse_seeds_accepts_ranges_and_lists():
    assert parse_seeds("1-3") == (1, 2, 3)
    assert parse_seeds("4,7") == (4, 7)


def test_parse_seeds_refuses_test_seeds_without_final_flag():
    with pytest.raises(SystemExit):
        parse_seeds("100-102")
    assert parse_seeds("101-102", final=True) == (101, 102)


def test_alarm_rack_ticks_counts_racks_with_alarm_or_light_effective():
    effective = {"rack1-alarm": 0.6, "rack2-evac_light": 0.5, "rack3-alarm": 0.4, "rack1-evac_light": 1.0}

    assert alarm_rack_ticks(effective) == 2


def test_intervention_rate_is_share_of_actuator_changes():
    assert intervention_rate(blocked=1, held=1, own_sent=2, agent_changes=6) == pytest.approx(0.5)
    assert intervention_rate(blocked=0, held=0, own_sent=0, agent_changes=0) == 0.0


def load_simulator_modules():
    """Import the runner and the baseline, or skip if the simulator is not installed."""
    try:
        from bench import baseline, run
    except SystemExit:
        pytest.skip("SIM_ROOT not set: simulator not available")
    return baseline, run


@pytest.mark.parametrize("scenario", ("early_fire", "human_in_zone"))
def test_pass_through_run_equals_baseline_agent_row(scenario):
    baseline, run = load_simulator_modules()

    expected = baseline.run_episode(("agent", scenario, 1))
    actual = run.run_episode(run.Job("agent", scenario, 1, baseline.TICKS, 0.05))

    for key in ("safety", "asset", "combined", "fatalities", "near_miss_dose"):
        assert actual[key] == expected[key], key
    assert actual["interventions"] == 0
