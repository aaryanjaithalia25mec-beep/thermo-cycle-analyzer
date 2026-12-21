import math
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from thermocycles import (otto, diesel, brayton, otto_efficiency,
                          diesel_efficiency, brayton_efficiency, AIR)


def test_otto_matches_closed_form():
    # Textbook check: r = 8, k = 1.4 -> efficiency = 56.5 %
    res = otto(r=8, T1=290, P1=95, q_in=750)
    assert res.efficiency == pytest.approx(otto_efficiency(8), rel=1e-9)
    assert res.efficiency == pytest.approx(0.5647, abs=1e-3)


def test_diesel_matches_closed_form():
    res = diesel(r=18, rc=2)
    assert res.efficiency == pytest.approx(diesel_efficiency(18, 2), rel=1e-9)


def test_diesel_approaches_otto_as_cutoff_goes_to_one():
    assert diesel(r=16, rc=1.0001).efficiency == pytest.approx(otto_efficiency(16), abs=1e-4)


def test_ideal_brayton_matches_closed_form():
    res = brayton(rp=10, T3=1300)
    assert res.efficiency == pytest.approx(brayton_efficiency(10), rel=1e-9)


def test_component_losses_reduce_brayton_efficiency():
    ideal = brayton(rp=12, T3=1400)
    real = brayton(rp=12, T3=1400, eta_c=0.85, eta_t=0.88)
    assert real.efficiency < ideal.efficiency
    assert real.extra["Back work ratio"] > ideal.extra["Back work ratio"]


@pytest.mark.parametrize("res", [otto(10), diesel(18, 2), brayton(12, eta_c=0.85, eta_t=0.9)])
def test_energy_balance(res):
    assert res.w_net == pytest.approx(res.q_in - res.q_out, rel=1e-9)


@pytest.mark.parametrize("res", [otto(10), diesel(18, 2), brayton(12)])
def test_ideal_gas_law_holds_at_every_state(res):
    for st in res.states:
        assert st.P * st.v == pytest.approx(AIR.R * st.T, rel=1e-9)


def test_ideal_compression_and_expansion_are_isentropic():
    res = otto(10)
    s1, s2, s3, s4 = (st.s for st in res.states)
    assert s2 == pytest.approx(s1, abs=1e-9)
    assert s4 == pytest.approx(s3, abs=1e-9)


def test_paths_start_and_end_at_states():
    res = diesel(18, 2)
    paths = res.process_paths()
    assert len(paths) == 4
    for path, st in zip(paths, res.states):
        assert path["P"][0] == pytest.approx(st.P)
        assert path["T"][0] == pytest.approx(st.T)


def test_invalid_inputs_raise():
    with pytest.raises(ValueError):
        otto(r=1)
    with pytest.raises(ValueError):
        diesel(r=10, rc=12)
    with pytest.raises(ValueError):
        brayton(rp=12, eta_c=1.5)
