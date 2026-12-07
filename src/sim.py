"""Exact noise-averaged excess risk of ridge and gradient flow on Gaussian power-law linear regression.

Problem: x ~ N(0, diag(lam)), lam_i = i^-a, y = x.w* + N(0, sigma^2), w*_i = i^-(a(2r-1)+1)/2.
For a fixed design X the risk E_eps ||w - w*||^2_Sigma has a closed form in the SVD of X, so the only
randomness left is the design, one draw per seed.
"""
import numpy as np


def spectrum(a, d):
    return np.arange(1, d + 1, dtype=float) ** (-a)


def target(a, r, d):
    i = np.arange(1, d + 1, dtype=float)
    return i ** (-(a * (2 * r - 1) + 1) / 2)


def design(n, lam, seed):
    rng = np.random.default_rng(seed)
    return rng.standard_normal((n, lam.size)) * np.sqrt(lam)


class Problem:
    """Precomputes the SVD quantities shared by every regularization level."""

    def __init__(self, X, lam, w_star, sigma2=1.0):
        n = X.shape[0]
        _, s, Vt = np.linalg.svd(X, full_matrices=False)
        self.mu = s ** 2 / n
        self.n = n
        self.sigma2 = sigma2
        self.c = Vt @ w_star
        self.q = Vt @ (lam * w_star)
        self.M = (Vt * lam) @ Vt.T
        self.base = float(w_star @ (lam * w_star))

    def risk(self, keep, var_weight):
        """keep: fraction of each sample-eigen direction's signal retained; var_weight: noise filter / s^2."""
        fc = keep * self.c
        bias = self.base - 2 * self.q @ fc + fc @ self.M @ fc
        var = self.sigma2 * np.sum(var_weight * np.diag(self.M)) / self.n
        return float(bias), float(var)

    def ridge(self, reg):
        mu = self.mu
        return self.risk(mu / (mu + reg), mu / (mu + reg) ** 2)

    def flow(self, tau):
        mu = self.mu
        keep = -np.expm1(-tau * mu)
        with np.errstate(divide="ignore", invalid="ignore"):
            vw = np.where(mu > 0, keep ** 2 / mu, 0.0)
        return self.risk(keep, vw)


REG_GRID = np.logspace(-7, 2, 91)


def tuned(problem, grid=REG_GRID):
    """Oracle-tuned risk for ridge (over reg) and gradient flow (over tau = 1/reg)."""
    rid = [problem.ridge(g) for g in grid]
    flo = [problem.flow(1.0 / g) for g in grid]
    i = int(np.argmin([b + v for b, v in rid]))
    j = int(np.argmin([b + v for b, v in flo]))
    return {
        "ridge_risk": sum(rid[i]), "ridge_bias": rid[i][0], "ridge_reg": float(grid[i]), "ridge_edge": i in (0, len(grid) - 1),
        "gd_risk": sum(flo[j]), "gd_bias": flo[j][0], "gd_tau": float(1.0 / grid[j]), "gd_edge": j in (0, len(grid) - 1),
    }


def predicted_exponents(a, r):
    ridge_r = min(r, 1.0)
    return {"ridge": 2 * a * ridge_r / (1 + 2 * a * ridge_r), "gd": 2 * a * r / (1 + 2 * a * r)}


def cell(a, r, n, d, seed):
    lam = spectrum(a, d)
    p = Problem(design(n, lam, seed), lam, target(a, r, d))
    out = tuned(p)
    out.update({"a": a, "r": r, "n": n, "d": d, "seed": seed})
    return out


def slope(ns, values):
    """Least-squares slope of log(values) on log(ns)."""
    x = np.log(np.asarray(ns, dtype=float))
    y = np.log(np.asarray(values, dtype=float))
    return float(np.polyfit(x, y, 1)[0])

