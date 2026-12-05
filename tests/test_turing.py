import os
import subprocess
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import turing  # noqa: E402


def test_exact_matches_replica_on_synthetic():
    rng = np.random.default_rng(3)
    human = rng.integers(0, 101, 2000).astype(float)
    cand = np.array([50.0] * 20 + [10.0] * 10)
    ex = turing.exact_turing(human, cand)
    mc = turing.simulate_turing_replica(human, cand, np.random.default_rng(4), n_draw=40000)
    assert all(abs(a - b) < 0.01 for a, b in zip(ex, mc))


def test_missing_counts_as_loss_like_notebook():
    human = np.array([50.0] * 9 + [5.0])
    cand = np.array([50.0, float("nan")])
    w, t, l = turing.exact_turing(human, cand)
    mw, mt, ml = turing.simulate_turing_replica(human, cand, np.random.default_rng(0), n_draw=20000)
    assert abs(w - mw) < 0.02 and abs(l - ml) < 0.02
    we, te, le = turing.exact_turing(human, cand, missing="exclude")
    assert le < l


def test_rates_sum_to_one_and_self_test_is_even():
    human = np.random.default_rng(5).normal(40, 15, 5000).clip(0, 100)
    for nb in (5, 10, 100):
        w, t, l = turing.exact_turing(human, human, n_bin=nb)
        assert abs(w + t + l - 1) < 1e-9
        assert abs(w - l) < 1e-9


def test_classify():
    import run_extension as rx
    assert rx.classify(6, 9) == "bin-dependent"
    assert rx.classify(-9, -6) == "bin-dependent"
    assert rx.classify(-4, 4) == "tie"
    assert rx.classify(-2, 7) == "inconclusive"


def test_runner_refuses_existing_output(tmp_path):
    (tmp_path / "eval.json").write_text("{}")
    import run_extension as rx
    from prt import integrity
    if integrity.check_seal(PKG) if os.path.exists(os.path.join(PKG, "results/freeze.json")) else True:
        pytest.skip("seal absent or broken; covered by test_runner_refuses_without_seal")
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        rx.main(str(tmp_path))


def test_runner_refuses_without_valid_seal(tmp_path):
    if os.path.exists(os.path.join(PKG, "results/freeze.json")):
        pytest.skip("seal present")
    r = subprocess.run([sys.executable, os.path.join(PKG, "scripts/run_extension.py"), str(tmp_path)],
                       capture_output=True, text=True)
    assert r.returncode != 0
    assert not (tmp_path / "eval.json").exists()


def test_mechanism_check_matches_exact():
    import run_extension as rx
    human = np.random.default_rng(7).integers(0, 101, 3000).astype(float)
    for nb in (5, 10, 100):
        w, t, _ = turing.exact_turing(human, [50.0] * 30, n_bin=nb)
        wd, td = rx.mechanism_check(human, 50.0, nb)
        assert abs(100 * w - wd) <= 0.01 and abs(100 * t - td) <= 0.01
