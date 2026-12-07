import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import sim  # noqa: E402


def test_ridge_risk_matches_monte_carlo():
    a, r, n, d = 2.0, 1.0, 64, 50
    lam = sim.spectrum(a, d)
    w = sim.target(a, r, d)
    X = sim.design(n, lam, 3)
    p = sim.Problem(X, lam, w)
    reg = 0.01
    bias, var = p.ridge(reg)
    rng = np.random.default_rng(9)
    A = X.T @ X + n * reg * np.eye(d)
    risks = []
    for _ in range(4000):
        y = X @ w + rng.standard_normal(n)
        e = np.linalg.solve(A, X.T @ y) - w
        risks.append(e @ (lam * e))
    assert np.mean(risks) == pytest.approx(bias + var, rel=0.03)


def test_flow_matches_gd_with_small_steps():
    a, r, n, d = 2.0, 1.0, 40, 30
    lam = sim.spectrum(a, d)
    w = sim.target(a, r, d)
    X = sim.design(n, lam, 1)
    p = sim.Problem(X, lam, w)
    tau, steps = 5.0, 20000
    G = X.T @ X / n
    P = np.linalg.matrix_power(np.eye(d) - (tau / steps) * G, steps)
    rng = np.random.default_rng(2)
    risks = []
    for _ in range(2000):
        y = X @ w + rng.standard_normal(n)
        b = X.T @ y / n
        v = np.linalg.lstsq(G, (np.eye(d) - P) @ b, rcond=None)[0]
        e = v - w
        risks.append(e @ (lam * e))
    assert np.mean(risks) == pytest.approx(sum(p.flow(tau)), rel=0.05)


def test_zero_regularization_limits():
    lam = sim.spectrum(2.0, 20)
    w = sim.target(2.0, 1.0, 20)
    p = sim.Problem(sim.design(50, lam, 0), lam, w)
    b, _ = p.flow(0.0)
    assert b == pytest.approx(p.base)
    b, _ = p.ridge(1e9)
    assert b == pytest.approx(p.base, rel=1e-6)


def test_predicted_exponents():
    e = sim.predicted_exponents(2.0, 2.0)
    assert e["gd"] == pytest.approx(8 / 9)
    assert e["ridge"] == pytest.approx(4 / 5)
    e = sim.predicted_exponents(2.0, 0.5)
    assert e["gd"] == pytest.approx(e["ridge"])


def test_slope():
    ns = [1, 2, 4, 8]
    assert sim.slope(ns, [n ** -0.5 for n in ns]) == pytest.approx(-0.5)
