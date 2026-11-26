
from bkt_model import BKTParams
from services.bkt_config import load_fitted_bkt_params
from services.tutoring_engine import TutoringEngine


def test_fitted_parameters_load_correctly():
    params = load_fitted_bkt_params()

    assert params.p_init == 0.3752562827994023
    assert params.p_learn == 0.021191416784705663
    assert params.p_guess == 0.2610335473862573
    assert params.p_slip == 0.3


def test_tutoring_engine_uses_fitted_parameters_by_default():
    engine = TutoringEngine()

    params = engine.tracker.params

    assert params.p_init == 0.3752562827994023
    assert params.p_learn == 0.021191416784705663
    assert params.p_guess == 0.2610335473862573
    assert params.p_slip == 0.3


def test_injected_tracker_takes_precedence():
    custom_tracker = object()

    engine = TutoringEngine(tracker=custom_tracker)

    assert engine.tracker is custom_tracker


def test_original_bkt_defaults_remain_unchanged():
    params = BKTParams()

    assert params.p_init == 0.30
    assert params.p_learn == 0.15
    assert params.p_guess == 0.20
    assert params.p_slip == 0.10
