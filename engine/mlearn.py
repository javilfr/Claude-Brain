"""All statistical learning of the brain: `brain ml report`, `brain ml alarms`.

Why one module: every learner here runs as plain Python on tens of data
points, at zero model tokens, and shares the same needs: shrink toward a prior,
refuse to act below a minimum of data, say how little data a suggestion rests
on, and stay deterministic. Specs: docs/EXECUTION_PLAN.md section 4.1, with the
formulas of docs/research/round2/03-routing-ml.md (sections 2-3),
08-online-learning.md (sections 3-5, 9, 11, 12) and 07-evaluation.md (4.4).

State lives in one JSON object, ``stats/ml.json``. ``fold`` is the only thing
that changes it, and is pure: it never reads the clock or a file, records are
applied in a canonical order (``at``, kind, id), and a record id already seen
is a no-op, so replaying the learning manifest reproduces the file byte for
byte. Writing the file is the job of ``learn apply`` (op ``ML_FOLD``); this
module only reads (``load``, ``config``).

Every tunable constant is in ``memory/ml_config.json`` (EXECUTION_PLAN rule 8).
Functions whose binding signature has no ``cfg`` take an optional ``cfg`` and
otherwise read that file once.

Record kinds folded (EXECUTION_PLAN 4.2; optional fields may be missing):
``outcome`` (id, session, at, task_class, family, tier, risk, model, effort,
model_id, has_check, passed, first_pass, rework, tokens, cost, minutes,
est_tokens, est_minutes, explored, propensity, gate, commit, gate_runs, words,
rule_tier), ``used`` (item, followed), ``review`` (found_a, found_b, both),
``correction`` (item and/or session; words, rule_tier and tier make it a
sizing label) and ``promotion`` (item), which lets a drift alarm name the
item promoted just before a shift. Other kinds are ignored.
"""
from __future__ import annotations

import datetime as dt
import functools
import hashlib
import json
import math
import random
import re
from pathlib import Path
from typing import Callable

from . import common as c
from . import items as items_mod

KIND_ORDER = {"promotion": 0, "used": 1, "correction": 2, "review": 3, "outcome": 4, "hire": 6, "trial": 7}
SKELETON = {
    "version": 1, "n": 0, "last_at": "", "seen": [],
    "hr": {"t": {}, "g": {}, "ratios": {}, "settled": 0},
    "bandit": {"g": {}, "f": {}, "c": {}, "raw_g": {}, "raw_c": {}, "ids": {}, "cost": {"g": {}, "f": {}, "c": {}}},
    "window": [], "log": [],
    "calib": {"c": {}, "f": {}, "g": {}},
    "drift": {}, "alarms": [], "promotions": [],
    "credit": {}, "baseline": {}, "pending": {}, "corrections": 0,
    "variants": {},
    "gates": {}, "reviews": [], "owner": {"cls": {}, "arm": {}}, "classes": {},
    "sizing": {"counts": {}, "tot": {}, "vocab": {}, "strong": 0,
               "shadow": {"n": 0, "hint_right": 0, "rule_right": 0}},
}


# ---------------------------------------------------------------- loading
def empty_state() -> dict:
    return json.loads(json.dumps(SKELETON))


def load(brain_root: Path | str | None = None) -> dict:
    """The learning state from stats/ml.json; a missing or broken file is the
    empty state, so every caller falls back to the safe defaults."""
    raw = c.read_json(Path(brain_root or c.BRAIN_ROOT) / "stats" / "ml.json", None)
    return _ensure(raw if isinstance(raw, dict) else {})


def config(brain_root: Path | str | None = None) -> dict:
    """memory/ml_config.json with memory/models.json under ``models`` (the
    role defaults and prices the bandit needs). Raises ValueError when the
    config is missing, because silently inventing constants would hide it."""
    root = Path(brain_root or c.BRAIN_ROOT)
    cfg = c.read_json(root / "memory" / "ml_config.json", None)
    if not isinstance(cfg, dict) or "bandit" not in cfg:
        raise ValueError(f"mlearn: {root / 'memory' / 'ml_config.json'} is missing or invalid")
    cfg = dict(cfg)
    cfg.setdefault("models", c.read_json(root / "memory" / "models.json", {}) or {})
    return cfg


@functools.lru_cache(maxsize=1)
def _default_cfg() -> dict:
    return config()


def _cfg(cfg: dict | None) -> dict:
    return cfg if cfg is not None else _default_cfg()


def _ensure(state: dict) -> dict:
    """Fill keys missing from an older or partial state with the skeleton."""
    def fill(dst: dict, src: dict) -> None:
        for k, v in src.items():
            if k not in dst or type(dst[k]) is not type(v):
                dst[k] = json.loads(json.dumps(v))
            elif isinstance(v, dict) and v:
                fill(dst[k], v)
    out = json.loads(json.dumps(state))
    fill(out, SKELETON)
    return out


# ---------------------------------------------------------------- arms and prices
def _alias(model: str, cfg: dict) -> str:
    """The family a model belongs to ('sonnet'), from an id, a dated or suffixed
    id, or the family name itself. An id not in the table still maps by its
    family word, so a version change keeps the arm and triggers the
    model-change shrink instead of opening a second row for the same family."""
    m = str(model or "").strip().lower()
    table = cfg.get("models", {}).get("models", {})
    if m in table:
        return str(table[m].get("alias") or m)
    m = m.split("[")[0]  # "[1m]" and the like say how it runs, not what it is
    hit = re.search(r"claude-(?:\d+-)*([a-z]+)", m)
    return hit.group(1) if hit else m


def _arm(model: str, effort: str, cfg: dict) -> str:
    return f"{_alias(model, cfg)}/{str(effort).strip().lower()}"


def _split(arm: str) -> tuple[str, str]:
    model, effort = arm.split("/", 1)
    return model, effort


def baseline(cfg: dict, role: str) -> tuple[str, str]:
    """The role default from memory/models.json: the safe arm, always allowed."""
    d = _role(cfg, role)
    return _alias(d["model"], cfg), str(d["effort"])


def _role(cfg: dict, role: str) -> dict:
    roles = cfg.get("models", {}).get("roles", {})
    if role not in roles:
        raise ValueError(f"unknown role '{role}' (memory/models.json has: {', '.join(roles) or 'no roles'})")
    return roles[role]


def _blended(model: str, cfg: dict) -> float:
    """Dollars per million tokens of a typical task's mix (mostly input)."""
    mix = cfg["bandit"]["token_mix"]
    from . import ledger
    price = ledger.rates_for(_alias(model, cfg), cfg.get("models", {})) or {"in": 4.0, "out": 20.0}
    return float(price.get("in", 0)) * mix["in"] + float(price.get("out", 0)) * mix["out"]


def _unit_price(arm: tuple[str, str] | str, cfg: dict) -> float:
    model, effort = _split(arm) if isinstance(arm, str) else arm
    return _blended(model, cfg) * float(cfg["bandit"]["effort_cost"].get(effort, 1.0))


MODEL_ORDER = ("haiku", "sonnet", "opus", "fable")
EFFORT_ORDER = ("low", "medium", "high", "xhigh", "max")


def _never_low(cfg: dict, role: str, task_class: str | None) -> bool:
    """Reviews and security work never run at low effort: it misses defects
    that medium finds (method/models.md)."""
    ex = cfg["explore"]
    cls = str(task_class or "").lower()
    return role in ex.get("never_low_roles", ()) or any(w in cls for w in ex.get("never_low_class_words", ()))


def risk_baseline(cfg: dict, role: str, risk: str | None, task_class: str | None = None) -> tuple[str, str]:
    """The role default, lifted where a safety rule demands: high-risk and
    one-way-door work runs on a strong model at the role's effort, and a
    review or security task never at low effort."""
    model, effort = baseline(cfg, role)
    ex = cfg["explore"]
    floor = ex.get("high_risk_models", ())
    if risk in ex.get("high_risks", ("high", "one-way-door")) and floor and model not in floor:
        model = floor[0]
    if effort == "low" and _never_low(cfg, role, task_class):
        effort = "medium"
    return model, effort


def steps(a: tuple[str, str] | str, b: tuple[str, str] | str) -> int:
    """How far apart two arms are: model ranks plus effort ranks."""
    (ma, ea), (mb, eb) = (_split(a) if isinstance(a, str) else a), (_split(b) if isinstance(b, str) else b)
    rank = lambda order, x: order.index(x) if x in order else len(order)
    return abs(rank(MODEL_ORDER, ma) - rank(MODEL_ORDER, mb)) + abs(rank(EFFORT_ORDER, ea) - rank(EFFORT_ORDER, eb))


def safe_arms(cfg: dict, role: str, risk: str | None, tier: int | None, has_check: bool,
              task_class: str | None = None) -> list[tuple[str, str]]:
    """Invariant I-10: cheaper arms are allowed only when the task has a
    verifying check, its risk is trivial or standard, and its tier is at most
    2; otherwise the baseline alone (one-way doors and high risk therefore
    never explore). More expensive arms are never explored: escalation on a
    failed check already covers them. A role the owner fixed is never moved,
    and no arm runs below the role's effort: a cheaper try saves on the model,
    not on the care taken."""
    base = risk_baseline(cfg, role, risk, task_class)
    ex = cfg["explore"]
    if _role(cfg, role).get("fixed"):
        return [base]
    if not has_check or risk not in ex["safe_risks"] or not isinstance(tier, int) or tier > ex["max_tier"]:
        return [base]
    limit = _unit_price(base, cfg)
    cheaper = []
    for model, effort in cfg["bandit"]["arms"]:
        arm = (_alias(model, cfg), effort)
        if EFFORT_ORDER.index(effort) < EFFORT_ORDER.index(base[1]):
            continue
        if arm != base and arm not in cheaper and _unit_price(arm, cfg) < limit:
            cheaper.append(arm)
    return [base] + cheaper


def _why_baseline(cfg: dict, role: str, risk, tier, has_check) -> str:
    if _role(cfg, role).get("fixed"):
        return "the owner's choice"
    if not has_check:
        return "no verifying check"
    if risk not in cfg["explore"]["safe_risks"]:
        return f"risk {risk or 'unknown'}"
    if not isinstance(tier, int) or tier > cfg["explore"]["max_tier"]:
        return f"tier {tier}"
    return "no cheaper arm"


# ---------------------------------------------------------------- bandit
def _upd(cell: list, s: float, gamma: float, ncap: float) -> None:
    """Discounted Beta update of one (arm, level) cell [S, N] (round2/03 2.3)."""
    cell[0] = gamma * cell[0] + s
    cell[1] = gamma * cell[1] + 1.0
    if cell[1] > ncap:
        k = ncap / cell[1]
        cell[0] *= k
        cell[1] = ncap


def _scale(cell: list, n0: float) -> None:
    if cell[1] > n0:
        k = n0 / cell[1]
        cell[0] *= k
        cell[1] *= k


def _arm_cells(b: dict, arm: str) -> list[list]:
    cells = [b["g"][arm]] if arm in b["g"] else []
    for level in ("f", "c"):
        cells += [t[arm] for _, t in sorted(b[level].items()) if arm in t]
    if arm in b["raw_g"]:
        cells.append(b["raw_g"][arm])
    cells += [t[arm] for _, t in sorted(b["raw_c"].items()) if arm in t]
    return cells


def posterior(state: dict, cfg: dict, arm: str, task_class: str, family: str,
              prior_g: float | None = None) -> tuple[float, float, float]:
    """(alpha, beta, family effective n) of the class posterior: global ->
    family -> class shrinkage with capped pseudo-counts K_G, K_F (round2/03 2.2).
    A new class therefore starts from its family, a new family from global.
    ``prior_g`` replaces the uniform global mean of an arm never observed
    (the cold start borrows the baseline's pass rate)."""
    b, bc = state["bandit"], cfg["bandit"]
    sg, ng = b["g"].get(arm, [0.0, 0.0])
    pg = prior_g if prior_g is not None and ng == 0 else (sg + 1.0) / (ng + 2.0)
    sf, nf = b["f"].get(family, {}).get(arm, [0.0, 0.0])
    pf = (sf + bc["K_G"] * pg) / (nf + bc["K_G"])
    sc, nc = b["c"].get(task_class, {}).get(arm, [0.0, 0.0])
    return sc + bc["K_F"] * pf, (nc - sc) + bc["K_F"] * (1.0 - pf), nf


def expected_cost(state: dict, cfg: dict, arm: str, task_class: str, family: str) -> float:
    """EW mean list-price cost of one attempt, most specific level first;
    unobserved arms start from price x effort x a typical task size."""
    cost = state["bandit"]["cost"]
    for v in (cost["c"].get(task_class, {}).get(arm), cost["f"].get(family, {}).get(arm), cost["g"].get(arm)):
        if isinstance(v, (int, float)):
            return float(v)
    return cfg["bandit"]["prior_tokens"] / 1e6 * _unit_price(arm, cfg)


def _beta_q(alpha: float, beta: float, z: float) -> float:
    """Normal-approximation lower quantile of a Beta: mean - z sd. Deterministic
    and cheap, which is why it is used instead of sampling 2000 draws."""
    n = alpha + beta
    m = alpha / n
    return m - z * math.sqrt(alpha * beta / (n * n * (n + 1.0)))


def _budget_ok(state: dict, cfg: dict) -> bool:
    """Exploration cap over the folded window: at most max_rate of eligible
    tasks explore (counting this one), and wasted spend under max_waste."""
    ex = cfg["explore"]
    win = state["window"][-ex["window"]:]
    elig = sum(1 for w in win if w[0])
    expl = sum(1 for w in win if w[0] and w[1])
    spend = sum(w[2] for w in win)
    waste = sum(w[3] for w in win)
    return expl + 1 <= ex["max_rate"] * (elig + 1) + 1e-9 and waste <= ex["max_waste"] * spend + 1e-12


def _exploit_ok(state, cfg, arm, base, task_class, family) -> bool:
    """A cheaper arm is exploited (not explored) once its 10th-percentile pass
    rate is within the margin of the baseline's mean, on enough family data."""
    ex = cfg["explore"]
    a, b_, nf = posterior(state, cfg, arm, task_class, family)
    ba, bb, _ = posterior(state, cfg, base, task_class, family)
    return nf >= ex["exploit_n"] and _beta_q(a, b_, ex["z10"]) >= ba / (ba + bb) - ex["exploit_margin"]


def _thompson(keys, post, cost, exploit, cap_ok, base_key, rng, draws, near_best, gate=None):
    """(first pick, share of draws agreeing with it). A pick that is not
    exploitable falls back to the baseline when the cap is reached or, with a
    ``gate`` probability, unless a uniform draw falls under it."""
    counts: dict[str, int] = {}
    first = None
    for _ in range(draws):
        ds = [(rng.betavariate(max(post[k][0], 1e-3), max(post[k][1], 1e-3)), k) for k in keys]
        top = max(d for d, _ in ds)
        near = [(cost[k] / max(d, 1e-6), k) for d, k in ds if d >= top - near_best]
        pick = min(near)[1]
        if not exploit[pick] and (not cap_ok or (gate is not None and rng.random() >= gate)):
            pick = base_key
        counts[pick] = counts.get(pick, 0) + 1
        first = first or pick
    return first, counts[first] / draws


def suggest_arm(state: dict, cfg: dict, task_class: str, family: str, role: str, risk: str | None,
                tier: int | None, has_check: bool, rng: random.Random) -> dict:
    """{model, effort, explored, propensity, basis} for one task.

    Thompson step (EXECUTION_PLAN 4.1): draw a pass rate per safe arm from its
    hierarchical posterior; among arms within near_best of the best draw take
    the lowest expected cost per success. A cheaper arm that is not yet
    exploitable counts as exploration and falls back to the baseline when the
    exploration cap is reached. The first of propensity_draws seeded draws is
    the choice; the share of draws agreeing is its logged propensity (needed
    for offline IPS). Acts only when min_arms safe arms each have min_outcomes
    pooled outcomes; otherwise the baseline, and the basis says so."""
    state = _ensure(state or {})
    base = risk_baseline(cfg, role, risk, task_class)
    arms = safe_arms(cfg, role, risk, tier, has_check, task_class)

    def answer(arm: tuple[str, str], explored: bool, prop: float, basis: str) -> dict:
        return {"model": arm[0], "effort": arm[1], "explored": explored, "propensity": round(prop, 4), "basis": basis}

    if arms == [base]:
        n = state["bandit"]["raw_g"].get(f"{base[0]}/{base[1]}", [0.0, 0.0])[1]
        return answer(base, False, 1.0, f"role default only ({_why_baseline(cfg, role, risk, tier, has_check)}; "
                                         f"{n:g} outcomes recorded on it)")
    bc, ex = cfg["bandit"], cfg["explore"]
    keys = [f"{m}/{e}" for m, e in arms]
    base_key = keys[0]
    raw = state["bandit"]["raw_g"]
    pooled = sum(raw.get(k, [0.0, 0.0])[1] for k in keys)
    ready = [k for k in keys if raw.get(k, [0.0, 0.0])[1] >= bc["min_outcomes"]]
    cap_ok = _budget_ok(state, cfg)
    if len(ready) < bc["min_arms"]:
        waiting = (f"{len(ready)} of {len(keys)} safe arms have {bc['min_outcomes']}+ outcomes "
                   f"({pooled:g} pooled); learning needs {bc['min_arms']}")
        # Cold start: with no data on any cheaper arm the rule above would
        # keep the default for ever. So a draw may try an arm one step below
        # the default (cold_max_steps), on a prior borrowed from the
        # default's own pass rate, and only for a cold_rate share of eligible
        # items, so a lag before the next consolidation cannot raise it.
        near = [k for k in keys[1:] if steps(k, base_key) <= ex.get("cold_max_steps", 1)]
        if not ex.get("cold_start") or not near:
            return answer(base, False, 1.0, "role default: " + waiting)
        if not cap_ok:
            return answer(base, False, 1.0, "role default: " + waiting + "; exploration paused (cap reached)")
        sb, nb = state["bandit"]["g"].get(base_key, [0.0, 0.0])
        prior = (sb + 1.0) / (nb + 2.0)
        cold = [base_key] + near
        post = {k: posterior(state, cfg, k, task_class, family, prior_g=prior)[:2] for k in cold}
        # An arm never run has no cost of its own: scale the default's by list
        # price, so a cheaper arm looks as much cheaper as its price says.
        seen = state["bandit"]["cost"]
        cost = {k: expected_cost(state, cfg, k, task_class, family) for k in cold}
        for k in near:
            if not any(k in t for t in (seen["g"], seen["f"].get(family, {}), seen["c"].get(task_class, {}))):
                cost[k] = cost[base_key] * _unit_price(k, cfg) / _unit_price(base_key, cfg)
        exploit = {k: k == base_key for k in cold}
        first, prop = _thompson(cold, post, cost, exploit, True, base_key, rng, bc["propensity_draws"], bc["near_best"],
                                gate=ex.get("cold_rate", ex["max_rate"]))
        explored = first != base_key
        basis = "cold start: " + waiting
        basis += (f"; trying {first}, one step below the default (a failed check escalates to {base_key})" if explored
                  else f"; drew the default ({len(near)} cheaper arm(s) one step down in the draw)")
        return answer(_split(first), explored, prop, basis)
    post = {k: posterior(state, cfg, k, task_class, family)[:2] for k in keys}
    cost = {k: expected_cost(state, cfg, k, task_class, family) for k in keys}
    exploit = {k: k == base_key or _exploit_ok(state, cfg, k, base_key, task_class, family) for k in keys}
    first, prop = _thompson(keys, post, cost, exploit, cap_ok, base_key, rng, bc["propensity_draws"], bc["near_best"])
    explored = not exploit[first]
    basis = f"Thompson on {pooled:g} outcomes over {len(ready)} arms"
    if explored:
        basis += "; exploring a cheaper arm (check escalates to the default on failure)"
    elif not cap_ok:
        basis += "; exploration paused (cap reached)"
    return answer(_split(first), explored, prop, basis)


def arm_probabilities(state: dict, cfg: dict, task_class: str, family: str, role: str, risk, tier, has_check,
                      rng: random.Random, draws: int = 1000) -> dict[str, float]:
    """Choice probability of every arm, estimated by repeated suggestions;
    the values sum to 1 (used to check logged propensities)."""
    counts: dict[str, int] = {}
    for _ in range(draws):
        s = suggest_arm(state, cfg, task_class, family, role, risk, tier, has_check, rng)
        k = f"{s['model']}/{s['effort']}"
        counts[k] = counts.get(k, 0) + 1
    return {k: v / draws for k, v in sorted(counts.items())}


# ---------------------------------------------------------------- offline check
def ips(rows: list[dict], target: Callable[[dict], float], cfg: dict) -> dict:
    """Self-normalised inverse propensity estimate of a target policy's mean
    reward from logged rows {arm, reward, propensity} (round2/03 2.6). Weights
    are clipped; the effective sample size says how much the log really
    supports; trusted only at ESS >= min_ess and min_per_arm runs per arm."""
    off = cfg["offline"]
    sw = swr = sw2 = 0.0
    per_arm: dict[str, int] = {}
    for r in rows:
        prop = float(r.get("propensity") or 1.0)
        w = min(off["clip"], float(target(r)) / max(prop, 1e-9))
        sw += w
        sw2 += w * w
        swr += w * float(r.get("reward", 0.0))
        per_arm[r.get("arm", "?")] = per_arm.get(r.get("arm", "?"), 0) + 1
    ess = sw * sw / sw2 if sw2 > 0 else 0.0
    value = swr / sw if sw > 0 else None
    trusted = ess >= off["min_ess"] and bool(per_arm) and min(per_arm.values()) >= off["min_per_arm"]
    return {"value": value, "ess": round(ess, 3), "n": len(rows), "per_arm": per_arm, "trusted": trusted}


def offline_check(state: dict, cfg: dict) -> dict:
    """IPS value of the greedy policy (highest posterior mean among the arms
    logged in each class) against the logged mean reward."""
    state = _ensure(state)
    rows = [{"cls": r[1], "fam": r[2], "arm": r[3], "reward": r[4], "propensity": r[5]} for r in state["log"]]
    best: dict[str, str] = {}
    for cls in sorted({r["cls"] for r in rows}):
        arms = sorted({r["arm"] for r in rows if r["cls"] == cls})
        fam = next(r["fam"] for r in rows if r["cls"] == cls)
        means = [(lambda ab: ab[0] / (ab[0] + ab[1]))(posterior(state, cfg, a, cls, fam)) for a in arms]
        best[cls] = arms[max(range(len(arms)), key=lambda i: (means[i], -i))]
    out = ips(rows, lambda r: 1.0 if best.get(r["cls"]) == r["arm"] else 0.0, cfg)
    out["logged"] = sum(r["reward"] for r in rows) / len(rows) if rows else None
    return out


# ---------------------------------------------------------------- calibration
def _ew(cell: dict, r: float, cfg: dict) -> None:
    """EW mean of log ratios, half-life in tasks (round2/08 4). The spread is
    taken from the stored ratios (conformal quantiles), so no variance is kept."""
    alpha = 1.0 - 2.0 ** (-1.0 / cfg["calibration"]["half_life"])
    if cell["n"] == 0:
        cell["mu"] = r
    else:
        cell["mu"] += alpha * (r - cell["mu"])
    cell["n"] += 1
    cell["r"] = (cell["r"] + [r])[-cfg["state"]["ratio_cap"]:]


def _conformal(rs: list[float], q: float) -> float:
    """Distribution-free quantile: the ceil((n+1)q)-th smallest (the largest
    when that index runs past the sample)."""
    xs = sorted(rs)
    k = math.ceil((len(xs) + 1) * q)
    return xs[min(k, len(xs)) - 1]


def calibrate(state: dict, task_class: str, family: str, est_tokens, est_minutes, cfg: dict | None = None) -> dict:
    """Calibrated p50/p80 of tokens and minutes for an estimate.

    The class level is used at n >= min_n, pooled toward its family with K
    pseudo-tasks; below that the family, then all tasks; below that the prior
    (p50 = estimate, p80 = prior factor). ``n`` is the count of the level used
    (0 = prior), ``level`` names it."""
    cfg = _cfg(cfg)
    state = _ensure(state or {})
    cal, cc = state["calib"], cfg["calibration"]
    out: dict = {"n": 0, "level": "prior"}
    for metric, est in (("tok", est_tokens), ("min", est_minutes)):
        name = "tokens" if metric == "tok" else "minutes"
        if not isinstance(est, (int, float)) or isinstance(est, bool) or est <= 0:
            out[f"{name}_p50"] = out[f"{name}_p80"] = None
            continue
        levels = [("class", cal["c"].get(task_class, {}).get(metric)), ("family", cal["f"].get(family, {}).get(metric)),
                  ("all", cal["g"].get("all", {}).get(metric))]
        levels = [(lv, cell) for lv, cell in levels if cell and cell["n"] > 0]
        use = next((i for i, (_, cell) in enumerate(levels) if cell["n"] >= cc["min_n"]), None)
        if use is None:
            p50, p80, n, level = 1.0, cc["prior_p80_factor"], 0, "prior"
        else:
            level, own = levels[use]
            parent = levels[use + 1][1] if use + 1 < len(levels) else None
            n = own["n"]
            mu, q80 = own["mu"], _conformal(own["r"], 0.8)
            if parent:
                k = cc["K"]
                mu = (n * mu + k * parent["mu"]) / (n + k)
                q80 = (n * q80 + k * _conformal(parent["r"], 0.8)) / (n + k)
            p50, p80 = math.exp(mu), math.exp(max(q80, mu))
        out[f"{name}_p50"] = round(est * p50, 3)
        out[f"{name}_p80"] = round(est * p80, 3)
        if metric == "tok" or out["level"] == "prior":
            out["n"], out["level"] = n, level
    return out


# ---------------------------------------------------------------- drift
def _new_chart() -> dict:
    return {"ref": [], "ref_fail": [], "mu0": 0.0, "sigma0": 1.0, "p0": 0.0, "ew": 0.0,
            "ph": [0, 0.0, 0.0, 0.0], "cu": 0.0, "k": 0, "sig": [], "open": False, "total": 0}


def _drift_step(st: dict, cfg: dict, cls: str, x: float | None, fail: int | None, at: str) -> None:
    """One observation into the class's three charts (round2/08 5, round2/07
    4.4): EWMA and Page-Hinkley on log tokens normalised by the class's
    reference median and MAD, one-sided CUSUM on first-pass failures. An alarm
    needs confirm_charts different charts within confirm_window observations
    (about 20 classes x 3 charts would otherwise false-alarm often)."""
    d = cfg["drift"]
    ch = st["drift"].setdefault(cls, _new_chart())
    ch["total"] += 1
    if len(ch["ref"]) < d["ref_n"]:
        if x is not None:
            ch["ref"].append(x)
            ch["ref_fail"].append(fail if fail is not None else 0)
        if len(ch["ref"]) == d["ref_n"]:
            xs = sorted(ch["ref"])
            med = xs[len(xs) // 2] if len(xs) % 2 else (xs[len(xs) // 2 - 1] + xs[len(xs) // 2]) / 2
            dev = sorted(abs(v - med) for v in xs)
            mad = dev[len(dev) // 2] if len(dev) % 2 else (dev[len(dev) // 2 - 1] + dev[len(dev) // 2]) / 2
            mean = sum(xs) / len(xs)
            sd = math.sqrt(sum((v - mean) ** 2 for v in xs) / (len(xs) - 1))
            # The larger of the robust and the classical spread: from 15 points
            # the MAD alone is often too small, and every chart then cries wolf.
            ch["mu0"], ch["sigma0"] = med, max(d["sigma_floor"], 1.4826 * mad, sd)
            # Upper estimate of the reference failure rate: 15 points pin it
            # down poorly, and an underestimate turns the CUSUM into a random walk.
            fa, fb = sum(ch["ref_fail"]) + 1.0, len(ch["ref_fail"]) - sum(ch["ref_fail"]) + 1.0
            ch["p0"] = min(1.0, 2.0 * fa / (fa + fb) - _beta_q(fa, fb, d["p0_z"]))
            ch["open"] = False
        return
    ch["k"] += 1
    signals = []
    if x is not None:
        z = (x - ch["mu0"]) / ch["sigma0"]
        lam = d["ewma_lam"]
        ch["ew"] = lam * z + (1.0 - lam) * ch["ew"]
        if abs(ch["ew"]) > d["ewma_L"] * math.sqrt(lam / (2.0 - lam)):
            signals.append("ewma")
        ph = ch["ph"]  # [t, mean, m, M]
        ph[0] += 1
        ph[1] += (z - ph[1]) / ph[0]
        ph[2] += z - ph[1] - d["ph_delta"]
        ph[3] = min(ph[3], ph[2])
        if ph[2] - ph[3] > d["ph_lambda"]:
            signals.append("page-hinkley")
    if fail is not None:
        ch["cu"] = max(0.0, ch["cu"] + fail - (ch["p0"] + d["cusum_k"]))
        if ch["cu"] > d["cusum_h"]:
            signals.append("cusum")
    ch["sig"] = [s for s in ch["sig"] if s[0] > ch["k"] - d["confirm_window"]] + [[ch["k"], s] for s in signals]
    charts = sorted({s[1] for s in ch["sig"]})
    # The failure chart is the only one on its stream, so it may confirm
    # itself by signalling cusum_confirm observations in a row.
    run = sum(1 for s in ch["sig"] if s[1] == "cusum" and s[0] > ch["k"] - d["cusum_confirm"])
    if len(charts) < d["confirm_charts"] and run < d["cusum_confirm"]:
        return
    direction = "down" if ch["ew"] < 0 and "cusum" not in charts else "up"
    promoted = [p for p in st["promotions"] if str(p[0]) <= at]
    st["alarms"] = (st["alarms"] + [{"cls": cls, "at": at, "n": ch["total"], "charts": charts, "dir": direction,
                                     "promoted": promoted[-1][1] if promoted else ""}])[-cfg["state"]["alarm_cap"]:]
    fresh = _new_chart()
    fresh.update(open=True, total=ch["total"])
    st["drift"][cls] = fresh
    # Consequences (never a revert): forget part of the bandit's class history
    # and keep only the most recent ratios for calibration.
    g = cfg["bandit"]["drift_gamma"]
    for cell in st["bandit"]["c"].get(cls, {}).values():
        cell[0] *= g
        cell[1] *= g
    cap = cfg["calibration"]["drift_cap"]
    for cell in st["calib"]["c"].get(cls, {}).values():
        cell["n"] = min(cell["n"], cap)
        cell["r"] = cell["r"][-cap:]


def alarms(state: dict, cfg: dict) -> list[str]:
    """At most three short boot lines: open drift alarms (the class's charts
    are rebuilding their reference), newest first, then gates to investigate."""
    state = _ensure(state or {})
    lines, shown = [], set()
    for a in reversed(state["alarms"]):
        if state["drift"].get(a["cls"], {}).get("open") and a["cls"] not in shown:
            shown.add(a["cls"])
            what = "tokens per task " + a["dir"] if a["charts"] != ["cusum"] else "first-pass failures up"
            line = f"drift: {what} in {a['cls']} at outcome {a['n']} ({'+'.join(a['charts'])})"
            if a.get("promoted"):
                line += f"; last promoted before it: {a['promoted']}"
            lines.append(line + "; check it, nothing was reverted")
    for key in sorted(state["gates"]):
        if flaky(state, key, cfg) >= cfg["flaky"]["investigate"]:
            lines.append(f"gate {key} looks flaky ({flaky(state, key, cfg):.2f}); investigate")
    return lines[:3]


# ---------------------------------------------------------------- credit
def item_score(state: dict, item: dict, cfg: dict | None = None) -> float:
    """Recall ranking multiplier in [low, high] from the lower bound (mean -
    z sd) of the item's Beta posterior: trust prior from engine/items.py plus
    fractional credit. Neutral 1.0 until min_n followed uses. Owner-stated
    items always get the top multiplier: learning never outranks them (I-08)."""
    cfg = _cfg(cfg)
    cr = cfg["credit"]
    if item.get("trust") == "owner-stated":
        return float(cr["high"])
    cell = _ensure(state or {})["credit"].get(str(item.get("id", "")))
    if not cell or cell[2] < cr["min_n"]:
        return 1.0
    a0, b0 = items_mod.PRIOR.get(item.get("trust", "derived"), (1, 1))
    a, b = a0 + 1.0 + cell[0], b0 + 1.0 + cell[1]
    lcb = _beta_q(a, b, cr["z"])
    return round(min(cr["high"], max(cr["low"], cr["base"] + cr["slope"] * lcb)), 4)


def _y(r: dict, cfg: dict) -> float | None:
    """Outcome score from the verifying check only (I-07): 1 first-pass green,
    0.5 green after one rework round, 0 otherwise; None without a check."""
    if not r.get("has_check") or not isinstance(r.get("passed"), bool):
        return None
    if not r["passed"]:
        return 0.0
    rework = r.get("rework") or 0
    rework = rework if isinstance(rework, (int, float)) and not isinstance(rework, bool) else 0
    if r.get("first_pass", True) is not False and rework == 0:
        return 1.0
    return float(cfg["bandit"]["score_rework_pass"]) if rework <= 1 else 0.0


def _pending(st: dict, session: str) -> dict:
    return st["pending"].setdefault(session, {"followed": [], "adv": [], "corrected": False})


def _settle_credit(st: dict, cfg: dict) -> None:
    """Credit sessions that have both followed items and scored outcomes:
    advantage over the class baseline, split equally (round2/08 3)."""
    for sess in list(st["pending"]):
        p = st["pending"][sess]
        if not (p["followed"] and p["adv"]):
            continue
        adv = sum((0.0 if p["corrected"] else y) - b for y, b in p["adv"]) / len(p["adv"])
        w = 1.0 / len(p["followed"])
        for item in p["followed"]:
            cell = st["credit"].setdefault(item, [0.0, 0.0, 0, 0])
            if adv > 0:
                cell[0] += w * adv
            else:
                cell[1] += w * -adv
            cell[2] += 1
        del st["pending"][sess]
    extra = len(st["pending"]) - cfg["state"]["pending_session_cap"]
    for sess in list(st["pending"])[:max(0, extra)]:
        del st["pending"][sess]


# ---------------------------------------------------------------- gates, forgetting, reviews
def flaky(state: dict, gate_key: str, cfg: dict | None = None) -> float:
    """Beta mean that a red run of this gate turns green on an unchanged
    commit. At or above flaky.rerun: re-run once before calling it red."""
    cfg = _cfg(cfg)
    f, s = _ensure(state or {})["gates"].get(gate_key, {}).get("fs", [0, 0])
    fl = cfg["flaky"]
    return round((fl["prior_a"] + f) / (fl["prior_a"] + fl["prior_b"] + f + s), 4)


def _gate_event(st: dict, gate: str, commit, passed: bool) -> None:
    g = st["gates"].setdefault(gate, {"fs": [0, 0], "last": None})
    last = g["last"]
    if last is not None and not last[1]:
        if passed and commit is not None and last[0] == commit:
            g["fs"][0] += 1
        else:
            g["fs"][1] += 1
    g["last"] = [commit, bool(passed)]


def retention(item: dict, now, cfg: dict | None = None) -> float:
    """R = exp(-t/S): t days since the last followed use, S from the item type
    grown by each followed use (round2/08 11). Owner-stated and standing items
    never decay; importance 3 doubles S so rare-but-critical items survive."""
    cfg = _cfg(cfg)
    rc = cfg["retention"]
    if item.get("trust") == "owner-stated" or item.get("type") == "standing":
        return 1.0
    last = item.get("last_followed") or item.get("last_used") or item.get("created")
    try:
        ref = dt.datetime.fromisoformat(str(last).replace("Z", "+00:00"))
        when = now if isinstance(now, dt.datetime) else dt.datetime.fromisoformat(str(now).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return 1.0
    ref = ref if ref.tzinfo else ref.replace(tzinfo=dt.timezone.utc)
    when = when if when.tzinfo else when.replace(tzinfo=dt.timezone.utc)
    t = max(0.0, (when - ref).total_seconds() / 86400.0)
    stab = item.get("stability")
    if not isinstance(stab, (int, float)) or stab <= 0:
        uses = item.get("followed", item.get("uses", 0))
        uses = uses if isinstance(uses, int) and uses > 0 else 0
        stab = min(rc["cap_days"], rc["s0_days"].get(item.get("type"), rc["s0_default"]) * (1.0 + rc["growth"]) ** uses)
    if item.get("importance") == 3:
        stab *= rc["important_factor"]
    return round(math.exp(-t / stab), 6)


def review_stop(found_a: int, found_b: int, both: int, rounds: int = 2, cfg: dict | None = None) -> dict:
    """Chapman capture-recapture after two independent review passes.

    N = (n1+1)(n2+1)/(m+1) - 1; remaining = N - |A u B|. Reviewers from one
    model family are correlated, so this underestimates: a lower bound. With
    overlap below min_overlap the estimate is unreliable and small overlap
    means many unseen defects, so another round is run; never past max_rounds."""
    cfg = _cfg(cfg)
    rv = cfg["review"]
    n1, n2, m = int(found_a), int(found_b), int(both)
    if min(n1, n2, m) < 0 or m > min(n1, n2):
        raise ValueError("review_stop: need 0 <= both <= min(found_a, found_b)")
    remaining = (n1 + 1) * (n2 + 1) / (m + 1) - 1 - (n1 + n2 - m)
    if rounds >= rv["max_rounds"]:
        another = False
    elif n1 + n2 == 0:
        another = False
    elif m < rv["min_overlap"]:
        another = True
    else:
        another = remaining >= rv["min_remaining"]
    return {"estimated_remaining": round(remaining, 3), "another_round": another}


# ---------------------------------------------------------------- sizing (shadow)
def _nb_posterior(st: dict, cfg: dict, words: list[str], rule_tier: int) -> dict[int, float]:
    """Multinomial Naive Bayes with the rule tier as a strong prior and the
    likelihood damped by 1/sqrt(words), so long texts cannot outvote the rules."""
    sz, nb = cfg["sizing"], st["sizing"]
    tiers = sz["tiers"]
    v = max(1, len(nb["vocab"]))
    words = [str(w) for w in words or []]
    damp = 1.0 / math.sqrt(len(words)) if words else 0.0
    rest = (1.0 - sz["rule_prior"]) / max(1, len(tiers) - 1)
    logs = {}
    for t in tiers:
        counts, tot = nb["counts"].get(str(t), {}), nb["tot"].get(str(t), 0.0)
        ll = sum(math.log((counts.get(w, 0.0) + sz["alpha"]) / (tot + sz["alpha"] * v)) for w in words)
        logs[t] = math.log(sz["rule_prior"] if t == rule_tier else rest) + damp * ll
    top = max(logs.values())
    z = sum(math.exp(l - top) for l in logs.values())
    return {t: math.exp(l - top) / z for t, l in logs.items()}


def _nb_hint(st: dict, cfg: dict, words: list[str], rule_tier: int) -> tuple[int, float]:
    post = _nb_posterior(st, cfg, words, rule_tier)
    best = max(post, key=lambda t: (post[t], t == rule_tier, -t))
    if best == rule_tier or post[best] < cfg["sizing"]["min_conf"] or abs(best - rule_tier) != 1:
        return rule_tier, post.get(rule_tier, 0.0)
    if rule_tier == 0 and best > 0:  # I-11: a question is never sized up by learning
        return 0, post.get(0, 0.0)
    return best, post[best]


def sizing_hint(state: dict, cfg: dict, hashed_words: list[str], rule_tier: int) -> dict:
    """{tier, confidence, acted, reason}. Shadow by default: the hint is only
    reported. It needs min_strong strong labels; it acts only when
    cfg.sizing.act is true and it lowers the tier, since a raise could size a
    small edit as a project (I-11); a tier-0 result is never raised at all."""
    state = _ensure(state or {})
    sz = cfg["sizing"]
    strong = state["sizing"]["strong"]
    if strong < sz["min_strong"]:
        return {"tier": rule_tier, "confidence": 0.0, "acted": False,
                "reason": f"shadow: {strong} of {sz['min_strong']} strong labels"}
    tier, conf = _nb_hint(state, cfg, hashed_words, rule_tier)
    acted = bool(sz["act"]) and tier < rule_tier
    reason = "rules agree" if tier == rule_tier else ("acted: lowered" if acted else "hint only")
    return {"tier": tier, "confidence": round(conf, 4), "acted": acted, "reason": reason}


def _sizing_learn(st: dict, cfg: dict, r: dict, strong: bool) -> None:
    words, rule, label = r.get("words"), r.get("rule_tier"), r.get("tier")
    tiers = cfg["sizing"]["tiers"]
    if not isinstance(words, list) or rule not in tiers or label not in tiers:
        return
    nb = st["sizing"]
    if strong:  # prequential: score the hint before learning from this label
        hint, _ = _nb_hint(st, cfg, words, rule)
        nb["shadow"]["n"] += 1
        nb["shadow"]["hint_right"] += int(hint == label)
        nb["shadow"]["rule_right"] += int(rule == label)
        nb["strong"] += 1
    w = 1.0 if strong else cfg["sizing"]["weak_weight"]
    counts = nb["counts"].setdefault(str(label), {})
    for word in (str(x) for x in words):
        if word not in nb["vocab"]:
            if len(nb["vocab"]) >= cfg["sizing"]["max_vocab"]:
                continue
            nb["vocab"][word] = 1
        counts[word] = counts.get(word, 0.0) + w
        nb["tot"][str(label)] = nb["tot"].get(str(label), 0.0) + w


# ---------------------------------------------------------------- fold
def _rid(r: dict) -> str:
    rid = r.get("id")
    if rid:
        return str(rid)
    return "h-" + hashlib.sha256(json.dumps(r, sort_keys=True, default=str).encode()).hexdigest()[:16]


def _num(v) -> float | None:
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0 else None


def _fold_outcome(st: dict, cfg: dict, rid: str, r: dict) -> None:
    bc, ex = cfg["bandit"], cfg["explore"]
    cls, fam = str(r.get("task_class") or "unknown"), str(r.get("family") or "unknown")
    st["classes"][cls] = fam  # the family a class's report line pools toward
    at = str(r.get("at", ""))
    arm = _arm(r["model"], r["effort"], cfg) if r.get("model") and r.get("effort") else None
    tokens = _num(r.get("tokens"))
    cost = _num(r.get("cost"))
    if cost is None and tokens is not None and arm:
        cost = tokens / 1e6 * _blended(_split(arm)[0], cfg)
    y = _y(r, cfg)
    b = st["bandit"]
    if arm and y is not None:
        model_id = str(r.get("model_id") or (r["model"] if _alias(r["model"], cfg) != str(r["model"]).lower() else ""))
        if model_id:
            if b["ids"].get(arm) not in (None, model_id):
                for cell in _arm_cells(b, arm):
                    _scale(cell, bc["model_change_n"])
            b["ids"][arm] = model_id
        _upd(b["g"].setdefault(arm, [0.0, 0.0]), y, bc["gamma"], bc["n_cap"])
        _upd(b["f"].setdefault(fam, {}).setdefault(arm, [0.0, 0.0]), y, bc["gamma"], bc["n_cap"])
        _upd(b["c"].setdefault(cls, {}).setdefault(arm, [0.0, 0.0]), y, bc["gamma"], bc["n_cap"])
        for raw in (b["raw_g"].setdefault(arm, [0.0, 0.0]), b["raw_c"].setdefault(cls, {}).setdefault(arm, [0.0, 0.0])):
            raw[0] += y
            raw[1] += 1.0
        prop = _num(r.get("propensity"))
        st["log"] = (st["log"] + [[rid, cls, fam, arm, y, prop if prop and prop > 0 else 1.0]])[-cfg["state"]["outcome_log_cap"]:]
    if arm and cost is not None:
        keep = bc["cost_decay"]
        for table in (b["cost"]["g"], b["cost"]["f"].setdefault(fam, {}), b["cost"]["c"].setdefault(cls, {})):
            table[arm] = cost if arm not in table else keep * table[arm] + (1.0 - keep) * cost
    if cost is not None or arm:
        # Every outcome with an arm counts toward the exploration rate, even
        # when its cost is unknown (lead-recorded items often have none);
        # spend and waste add only what is known.
        eligible = bool(r.get("has_check")) and r.get("risk") in ex["safe_risks"] and isinstance(r.get("tier"), int) \
            and r["tier"] <= ex["max_tier"]
        explored = bool(r.get("explored"))
        spent = cost or 0.0
        st["window"] = (st["window"] + [[int(eligible), int(explored), spent,
                                         spent if explored and r.get("passed") is not True else 0.0]])[-ex["window"]:]
    # Estimates and drift are about the whole task (lead plus helpers); the
    # arm's cost above is the lead's own usage only.
    task_tokens = _num(r.get("tokens_all")) or tokens
    for metric, act, est in (("tok", task_tokens, _num(r.get("est_tokens"))), ("min", _num(r.get("minutes")), _num(r.get("est_minutes")))):
        if act and est:
            lr = math.log(act / est)
            for level, key in (("c", cls), ("f", fam), ("g", "all")):
                _ew(st["calib"][level].setdefault(key, {}).setdefault(metric, {"mu": 0.0, "n": 0, "r": []}), lr, cfg)
    fail = None if y is None or "first_pass" not in r else int(r.get("first_pass") is not True)
    if task_tokens or fail is not None:
        _drift_step(st, cfg, cls, math.log(task_tokens) if task_tokens else None, fail, at)
    if y is not None:
        base = st["baseline"].get(cls, cfg["credit"]["baseline_prior"])
        _pending(st, str(r.get("session") or "_"))["adv"].append([y, base])
        st["baseline"][cls] = base + cfg["credit"]["baseline_alpha"] * (y - base)
    runs = r.get("gate_runs")
    if isinstance(runs, list):
        for g in runs:
            if isinstance(g, dict) and g.get("gate") and ("exit" in g or "passed" in g):
                _gate_event(st, str(g["gate"]), g.get("commit"), g.get("exit") == 0 if "exit" in g else bool(g["passed"]))
    elif r.get("gate") and isinstance(r.get("passed"), bool):
        _gate_event(st, str(r["gate"]), r.get("commit"), r["passed"])
    _sizing_learn(st, cfg, r, strong=bool(r.get("escalated")))


VARIANT_FIELDS = ("passed", "n", "tokens", "cost", "false_done", "turns")


def _fold_trial(st: dict, r: dict) -> None:
    """A paired experiment trial (evals/run_whole.py): which brain variant
    (plain, core, full, or a named variant such as a mode) did how well on
    which kind of work. Kept per task class and per family, as plain sums, so
    the report can say which variant wins where, with its n."""
    cell_keys = [f"c:{r['task_class']}", f"f:{r.get('family') or str(r['task_class']).split('.')[0]}", "g:all"]
    for key in cell_keys:
        arms = st["variants"].setdefault(key, {})
        v = arms.setdefault(str(r["arm"]), [0, 0, 0, 0.0, 0, 0])
        v[0] += int(bool(r["passed"]))
        v[1] += 1
        v[2] += int(r.get("tokens") or 0)
        v[3] = round(v[3] + float(r.get("cost") or 0.0), 6)
        v[4] += int(r.get("false_done") or 0)
        v[5] += int(r.get("turns") or 0)


def variant_table(state: dict, key: str = "g:all") -> list[tuple]:
    """(arm, passed, n, mean tokens, mean cost, false done) for one cell,
    best first: higher posterior mean pass rate (passed + 1) / (n + 2), so
    2/2 does not outrank 19/20, then fewer false 'done' claims, then cheaper."""
    arms = _ensure(state or {})["variants"].get(key, {})
    rows = [(a, v[0], v[1], v[2] / v[1], v[3] / v[1], v[4]) for a, v in arms.items() if v[1]]
    return sorted(rows, key=lambda t: (-(t[1] + 1) / (t[2] + 2), t[5], t[3], t[0]))


def variant_verdict(state: dict, key: str = "g:all", current: str = "full", draws: int = 4000,
                    min_n: int = 6, sure: float = 0.8, seed: int = 7) -> dict:
    """Which brain variant to prefer for one kind of work, and how sure.

    Each arm's pass rate gets a Beta(1 + passed, 1 + failed) posterior; the
    chance that an arm is the best is the share of joint draws in which it
    has the highest rate (ties go to the cheaper arm). A switch away from
    ``current`` is recommended only when the leader has at least ``min_n``
    trials, ``current`` has at least ``min_n`` too, and the leader is best in
    at least ``sure`` of the draws; otherwise keep ``current``. At tonight's
    sample sizes this is deliberately conservative: a pass rate seen on three
    trials proves little, and the learner must not chase noise."""
    rows = variant_table(state, key)
    if not rows:
        return {"key": key, "keep": current, "p_best": {}, "reason": "no trials"}
    rng = random.Random(seed)
    cost = {a: tok for a, _p, _n, tok, _c, _fd in rows}
    wins = {a: 0 for a, *_ in rows}
    for _ in range(draws):
        best = max(rows, key=lambda t: (rng.betavariate(1 + t[1], 1 + t[2] - t[1]), -cost[t[0]]))
        wins[best[0]] += 1
    p_best = {a: round(w / draws, 3) for a, w in wins.items()}
    leader = max(p_best, key=lambda a: (p_best[a], -cost[a]))
    n = {a: nn for a, _p, nn, *_ in rows}
    if leader == current:
        why = f"{current} is most likely best (p={p_best[current]})"
        return {"key": key, "keep": current, "p_best": p_best, "reason": why}
    if n[leader] >= min_n and n.get(current, 0) >= min_n and p_best[leader] >= sure:
        return {"key": key, "keep": leader, "p_best": p_best,
                "reason": f"{leader} best in {p_best[leader]:.0%} of draws over {n[leader]} trials"}
    return {"key": key, "keep": current, "p_best": p_best,
            "reason": f"{leader} leads (p={p_best[leader]}) but the evidence is not enough to switch"}


def _fold_one(st: dict, cfg: dict, rid: str, r: dict) -> None:
    kind = r.get("kind")
    if kind == "outcome":
        _fold_outcome(st, cfg, rid, r)
    elif kind == "used":
        item = str(r.get("item") or "")
        if not item:
            return
        if r.get("followed"):
            p = _pending(st, str(r.get("session") or "_"))
            if item not in p["followed"]:
                p["followed"].append(item)
        else:
            st["credit"].setdefault(item, [0.0, 0.0, 0, 0])[3] += 1
        # A 'helped' field is ignored on purpose: credit comes only from
        # check results and owner corrections, never from a self-report (I-07).
    elif kind == "correction":
        st["corrections"] += 1
        if r.get("correction") == "work" and r.get("task_class"):
            # The owner corrected accepted work: counted per class and per
            # arm so the report shows where accepted work still came back.
            cls = str(r["task_class"])
            st["owner"]["cls"][cls] = st["owner"]["cls"].get(cls, 0) + 1
            if r.get("model") and r.get("effort"):
                key = f"{cls}|{_arm(r['model'], r['effort'], cfg)}"
                st["owner"]["arm"][key] = st["owner"]["arm"].get(key, 0) + 1
        if r.get("item"):
            cell = st["credit"].setdefault(str(r["item"]), [0.0, 0.0, 0, 0])
            cell[1] += cfg["credit"]["correction_weight"]
            cell[2] += 1
        if r.get("session"):
            _pending(st, str(r["session"]))["corrected"] = True
        _sizing_learn(st, cfg, r, strong=True)
    elif kind == "review":
        vals = [r.get("found_a"), r.get("found_b"), r.get("both")]
        if all(isinstance(v, int) and not isinstance(v, bool) and v >= 0 for v in vals) and vals[2] <= min(vals[:2]):
            st["reviews"] = (st["reviews"] + [vals])[-cfg["state"]["review_cap"]:]
    elif kind == "trial":
        _fold_trial(st, r)
    elif kind == "hire":
        from . import hr  # a settled HR contract: template record and wage accuracy
        hr.fold_hire(st, cfg, r)
    elif kind == "promotion" and r.get("item"):
        st["promotions"] = (st["promotions"] + [[str(r.get("at", "")), str(r["item"])]])[-cfg["state"]["promotion_cap"]:]


def _round(obj, digits: int):
    if isinstance(obj, float):
        v = round(obj, digits)
        return 0.0 if v == 0 else v
    if isinstance(obj, list):
        return [_round(v, digits) for v in obj]
    if isinstance(obj, dict):
        return {k: _round(v, digits) for k, v in obj.items()}
    return obj


def fold(state: dict, records: list[dict], cfg: dict) -> dict:
    """Apply new records to the state; returns a new state, the input is not
    changed. Deterministic: no clock, records applied in (at, kind, id) order,
    floats rounded; idempotent per record id through a bounded seen-id list."""
    st = _ensure(state or {})
    seen = set(st["seen"])
    todo: dict[str, dict] = {}
    for r in records or []:
        if not isinstance(r, dict) or r.get("kind") not in KIND_ORDER:
            continue
        rid = _rid(r)
        if rid not in seen and rid not in todo:
            todo[rid] = r
    for rid, r in sorted(todo.items(), key=lambda kv: (str(kv[1].get("at", "")), KIND_ORDER[kv[1]["kind"]], kv[0])):
        _fold_one(st, cfg, rid, r)
        st["seen"].append(rid)
        st["n"] += 1
        st["last_at"] = max(st["last_at"], str(r.get("at", "")))
    _settle_credit(st, cfg)
    st["seen"] = st["seen"][-cfg["state"]["seen_cap"]:]
    return _round(st, cfg["state"]["round_digits"])


# ---------------------------------------------------------------- report
def _label(n: float, cfg: dict, ess: float) -> str:
    rp = cfg["report"]
    if n < rp["too_early"]:
        return "too early, using the safe default"
    if n < rp["medium"]:
        return "LOW"
    if n < rp["high"] or ess < cfg["offline"]["min_ess"]:
        return "MEDIUM"
    return "HIGH"


def class_choice(state: dict, cfg: dict, task_class: str, role: str = "builder") -> dict:
    """What the router would pick for an eligible item of this class with no
    exploration, and the expected saving against the role default.

    {choice, default, saving, basis}: the choice is the cheapest expected
    cost per success among the default and the cheaper arms that are already
    exploitable (enough data, 10th-percentile pass rate within the margin);
    saving = 1 - (cost/pass) of the choice over that of the default."""
    st = _ensure(state or {})
    fam = st["classes"].get(task_class) or next((f for f, t in sorted(st["bandit"]["f"].items())
                                                 if any(a in t for a in st["bandit"]["raw_c"].get(task_class, {}))), "unknown")
    arms = safe_arms(cfg, role, "standard", cfg["explore"]["max_tier"], True, task_class)
    keys = [f"{m}/{e}" for m, e in arms]
    base = keys[0]
    raw = st["bandit"]["raw_g"]
    ready = [k for k in keys if raw.get(k, [0.0, 0.0])[1] >= cfg["bandit"]["min_outcomes"]]

    def per_success(k: str) -> float:
        a, b, _ = posterior(st, cfg, k, task_class, fam)
        return expected_cost(st, cfg, k, task_class, fam) / max(a / (a + b), 1e-6)

    if len(ready) < cfg["bandit"]["min_arms"]:
        trial = (f"; trying one step cheaper on up to {cfg['explore'].get('cold_rate', cfg['explore']['max_rate']):.0%} of items"
                 if cfg["explore"].get("cold_start") and len(keys) > 1 else "")
        return {"choice": base, "default": base, "saving": 0.0,
                "basis": f"default until {cfg['bandit']['min_arms']} arms have {cfg['bandit']['min_outcomes']}+ outcomes{trial}"}
    usable = [base] + [k for k in keys[1:] if k in ready and _exploit_ok(st, cfg, k, base, task_class, fam)]
    choice = min(usable, key=lambda k: (per_success(k), k != base))
    saving = 1.0 - per_success(choice) / per_success(base) if choice != base else 0.0
    return {"choice": choice, "default": base, "saving": round(saving, 4),
            "basis": "proven cheaper" if choice != base else f"no cheaper arm proven yet ({len(ready)} arms with data)"}


def report(state: dict, cfg: dict) -> list[str]:
    """Owner wording, at most report.max_lines lines, with n for every claim.
    One line per task class (the busiest report.classes of them): outcomes,
    the arms tried, the current choice and its expected saving."""
    st = _ensure(state or {})
    rp = cfg["report"]
    outcomes = sum(v[1] for v in st["bandit"]["raw_g"].values())
    if st["n"] == 0:
        return ["Nothing learned yet: every choice uses the safe defaults (n=0 records)."]
    lines = [f"Learned from {st['n']} records ({outcomes:g} checked task outcomes), latest {st['last_at'][:10] or 'undated'}."]
    off = offline_check(st, cfg)
    classes = sorted(st["bandit"]["raw_c"].items(), key=lambda kv: (-sum(v[1] for v in kv[1].values()), kv[0]))
    for cls, arms in classes[:rp.get("classes", 3)]:
        n = sum(v[1] for v in arms.values())
        firsts = sum(v[0] for v in arms.values())
        tried = ", ".join(f"{a} {v[1]:g}" for a, v in sorted(arms.items(), key=lambda kv: (-kv[1][1], kv[0])))
        ch = class_choice(st, cfg, cls)
        fam = st["classes"].get(cls, "unknown")
        top = sorted(arms.items(), key=lambda kv: (-kv[1][1], kv[0]))[0][0]
        a, b, _ = posterior(st, cfg, top, cls, fam)
        owner = st["owner"]["cls"].get(cls, 0)
        lines.append(f"{cls}: {n:g} outcomes, score {firsts / n:.0%} (tried {tried}); 90% sure {top} succeeds at least "
                     f"{max(0.0, _beta_q(a, b, cfg['explore']['z10'])):.0%}; choice {ch['choice']}, expected saving "
                     f"{ch['saving']:.0%} ({ch['basis']}); confidence {_label(n, cfg, off['ess'])}"
                     + (f"; owner corrected {owner}" if owner else "") + ".")
    if len(classes) > rp.get("classes", 3):
        lines.append(f"…and {len(classes) - rp.get('classes', 3)} more classes.")
    win = st["window"]
    if win:
        elig = sum(w[0] for w in win)
        expl = sum(1 for w in win if w[0] and w[1])
        spend = sum(w[2] for w in win)
        waste = sum(w[3] for w in win) / spend if spend else 0.0
        lines.append(f"Cheaper models were tried on {expl} of {elig} eligible tasks (last {len(win)} tasks); "
                     f"wasted spend {waste:.0%} (cap {cfg['explore']['max_waste']:.0%}).")
    cal = [(cell["tok"]["n"], cls, cell["tok"]) for cls, cell in sorted(st["calib"]["c"].items()) if "tok" in cell]
    if cal:
        n, cls, cell = max(cal, key=lambda t: (t[0], t[1]))
        if n >= cfg["calibration"]["min_n"]:
            lines.append(f"Estimates: {cls} tasks took {math.exp(cell['mu']):.2f}x the estimated tokens (typical, n={n}).")
        else:
            lines.append(f"Estimates: not calibrated yet (largest class n={n}; needs {cfg['calibration']['min_n']}).")
    if st["variants"].get("g:all"):
        rows = variant_table(st)
        total = sum(t[2] for t in rows)
        lines.append(f"Experiments: {total} paired trials; overall " + "; ".join(
            f"{a} passed {p}/{n} at {tok / 1000:.0f}k tokens" for a, p, n, tok, _cost, _fd in rows[:5]) + ".")
        fams = sorted(k for k in st["variants"] if k.startswith("f:"))
        best = []
        for k in fams:
            t = variant_table(st, k)
            if t and t[0][2] >= 3:
                best.append(f"{k[2:]}: {t[0][0]} ({t[0][1]}/{t[0][2]})")
        if best:
            lines.append("Best variant by kind of work (pass rate, then false 'done' claims, then tokens): " + "; ".join(best) + ".")
        try:
            matched = paired_lines(trial_rows())
        except Exception:  # the report never fails on a bad inbox file
            matched = []
        if matched:
            lines.append("Matched trials (same task, same run): " + "; ".join(matched[:4]) + ".")
        moves = [v for v in (variant_verdict(st, k) for k in ["g:all"] + fams) if v["keep"] != "full"]
        lines.append("Variant to prefer: " + ("; ".join(f"{v['key'][2:] or 'all'}: {v['keep']} ({v['reason']})" for v in moves)
                                              if moves else "keep the current brain everywhere (no variant is surely better yet)") + ".")
    open_alarms = alarms(st, cfg)
    charted = sum(1 for ch in st["drift"].values() if len(ch["ref"]) >= cfg["drift"]["ref_n"] or ch["k"])
    lines += open_alarms or [f"Drift: no open alarm ({charted} classes charted; {len(st['alarms'])} alarms ever)."]
    if st["credit"]:
        ready = sum(1 for v in st["credit"].values() if v[2] >= cfg["credit"]["min_n"])
        uses = sum(v[2] for v in st["credit"].values())
        lines.append(f"Memory: {ready} of {len(st['credit'])} items have enough followed uses to move their ranking "
                     f"({uses} credited uses, {st['corrections']} owner corrections).")
    if st["gates"]:
        fl = [k for k in sorted(st["gates"]) if flaky(st, k, cfg) >= cfg["flaky"]["rerun"]]
        lines.append(f"Gates: {len(fl)} of {len(st['gates'])} look flaky (re-run once before calling them red)"
                     + (f": {', '.join(fl[:3])}." if fl else "."))
    sh = st["sizing"]["shadow"]
    if sh["n"]:
        lines.append(f"Sizing learner (shadow, not acting): {st['sizing']['strong']} of {cfg['sizing']['min_strong']} "
                     f"strong labels; would have been right {sh['hint_right']} of {sh['n']} vs the rules {sh['rule_right']}.")
    if off["n"]:
        oc = cfg["offline"]
        short = min(off["per_arm"].items(), key=lambda kv: (kv[1], kv[0])) if off["per_arm"] else ("-", 0)
        why = (f"ESS {off['ess']:.1f} under {oc['min_ess']:g}" if off["ess"] < oc["min_ess"]
               else f"{short[0]} has {short[1]} run(s), needs {oc['min_per_arm']}")
        verdict = "trusted" if off["trusted"] else f"not trusted yet ({why})"
        val = "n/a" if off["value"] is None else f"{off['value']:.2f}"
        lines.append(f"Offline check: greedy policy {val} vs logged {off['logged']:.2f} mean score, "
                     f"ESS {off['ess']:.1f} of {off['n']} runs; {verdict}.")
    if st["reviews"]:
        more = sum(1 for a, b, m in st["reviews"] if review_stop(a, b, m, cfg=cfg)["another_round"])
        lines.append(f"Reviews: {len(st['reviews'])} paired reviews; another round was indicated in {more}.")
    return lines[:rp["max_lines"]]


def digest_line(state: dict, cfg: dict) -> str:
    """One line for the owner's weekly digest: what the model chooser rests
    on, how often it tried a cheaper setting, and what that is expected to save."""
    st = _ensure(state or {})
    n = sum(v[1] for v in st["bandit"]["raw_g"].values())
    if not n:
        return "Model choice: no checked outcomes yet, so every task uses the safe default."
    classes = st["bandit"]["raw_c"]
    arms = sorted({a for t in classes.values() for a in t})
    win = st["window"]
    elig = sum(w[0] for w in win)
    expl = sum(1 for w in win if w[0] and w[1])
    best = max(((class_choice(st, cfg, k)["saving"], k) for k in sorted(classes)), default=(0.0, ""))
    saving = (f"best expected saving {best[0]:.0%} in {best[1]}" if best[0] > 0
              else "no cheaper setting proven yet, so the default stays")
    owner = sum(st["owner"]["cls"].values())
    return (f"Model choice: learned from {n:g} checked outcomes in {len(classes)} kinds of task on {len(arms)} settings; "
            f"cheaper settings tried on {expl} of {elig} eligible recent tasks; {saving}"
            + (f"; the owner corrected {owner} accepted pieces of work" if owner else "") + ".")


# ---------------------------------------------------------------- paired variants
def trial_rows(brain_root: Path | None = None) -> list[dict]:
    """Every trial record kept in the learning inbox (consolidated or not),
    newest import winning on a repeated id. Read at report time, so the fold
    and its replay stay as they are."""
    root = Path(brain_root or c.BRAIN_ROOT)
    seen = {}
    for f in sorted((root / "learning" / "inbox").glob("*trial*.jsonl")):
        for r in c.read_jsonl(f):
            if isinstance(r, dict) and r.get("kind") == "trial" and r.get("task") and r.get("arm"):
                seen[(r.get("run"), r["task"], r["arm"], r.get("trial"))] = r
    return list(seen.values())


def paired(rows: list[dict], a: str, b: str, family: str | None = None) -> dict:
    """Arm b against arm a on matched trials only: same run, task and trial
    number, so both met the same task under the same conditions. Pooled pass
    rates compare arms that ran different tasks; this does not. ``p_b_better``
    is the posterior chance (Beta(1 + b wins, 1 + a wins) over the pairs that
    differ) that b passes where a fails more often than the reverse."""
    by = {}
    for r in rows:
        if family and (r.get("family") or str(r.get("task_class", "")).split(".")[0]) != family:
            continue
        by.setdefault((r.get("run"), r["task"], r.get("trial")), {})[r["arm"]] = r
    wa = wb = ties = 0
    ca = cb = 0.0
    for cell in by.values():
        if a in cell and b in cell:
            pa, pb = bool(cell[a].get("passed")), bool(cell[b].get("passed"))
            wa += pa and not pb
            wb += pb and not pa
            ties += pa == pb
            ca += float(cell[a].get("cost") or 0)
            cb += float(cell[b].get("cost") or 0)
    n = wa + wb + ties
    rng = random.Random(11)
    p = sum(rng.betavariate(1 + wb, 1 + wa) > 0.5 for _ in range(4000)) / 4000 if n else 0.5
    return {"a": a, "b": b, "family": family or "all", "pairs": n, "a_wins": wa, "b_wins": wb, "ties": ties,
            "cost_ratio": round(cb / ca, 2) if ca else None, "p_b_better": round(p, 3)}


def paired_lines(rows: list[dict], current: str = "full", min_differ: int = 4, sure: float = 0.8) -> list[str]:
    """One line per arm that shares trials with ``current``: wins, losses,
    ties, cost, and a verdict that names a winner only on enough differing
    pairs."""
    arms = sorted({r["arm"] for r in rows} - {current})
    out = []
    for b in arms:
        v = paired(rows, current, b)
        if not v["pairs"]:
            continue
        differ = v["a_wins"] + v["b_wins"]
        if differ >= min_differ and v["p_b_better"] >= sure:
            say = f"{b} better"
        elif differ >= min_differ and v["p_b_better"] <= 1 - sure:
            say = f"{current} better"
        else:
            say = "no difference shown"
        cost = f", cost x{v['cost_ratio']}" if v["cost_ratio"] else ""
        out.append(f"{b} vs {current}: {v['pairs']} matched trials, {b} won {v['b_wins']}, lost {v['a_wins']}, "
                   f"tied {v['ties']}{cost}: {say}")
    return out


def _cmd_variants(args) -> int:
    rows = trial_rows()
    lines = paired_lines(rows, args.current)
    if args.json:
        print(json.dumps({"lines": lines}, ensure_ascii=False))
    else:
        print("\n".join(lines) if lines else f"no trials matched with {args.current}")
    return 0


# ---------------------------------------------------------------- cli
def _cmd(kind: str):
    def run(args) -> int:
        try:
            cfg = config()
        except ValueError as e:
            print(str(e))
            return 2
        st = load()
        lines = report(st, cfg) if kind == "report" else alarms(st, cfg)
        if getattr(args, "json", False):
            print(json.dumps({"lines": lines}, ensure_ascii=False))
        else:
            print("\n".join(lines) if lines else "no alarms")
        return 0
    return run


def flaky_line(state: dict, cfg: dict, gate_key: str) -> str:
    """One line for ``brain ml flaky``: how likely a red run of this gate is
    flaky, and on how many recorded red runs that rests."""
    g = _ensure(state or {})["gates"].get(gate_key)
    if not g:
        return f"gate {gate_key}: no recorded runs; treat a red run as real"
    p = flaky(state, gate_key, cfg)
    n = sum(g.get("fs", [0, 0]))
    advice = "re-run once on the same commit before calling it red" if p >= cfg["flaky"]["rerun"] else "treat a red run as real"
    return f"gate {gate_key}: {p:.0%} chance a red run is flaky (n={n} red runs followed up); {advice}"


def _cmd_flaky(args) -> int:
    try:
        cfg = config()
    except ValueError as e:
        print(str(e))
        return 2
    st = load()
    line = flaky_line(st, cfg, args.gate)
    if args.json:
        print(json.dumps({"gate": args.gate, "flaky": flaky(st, args.gate, cfg), "line": line}, ensure_ascii=False))
    else:
        print(line)
    return 0


def register(sub) -> None:
    p = sub.add_parser("ml", help="what the statistical learners have learned, and drift alarms")
    s = p.add_subparsers(dest="ml_cmd")
    r = s.add_parser("report", help="owner-worded summary with the number of cases behind each claim")
    r.add_argument("--json", action="store_true")
    r.set_defaults(func=_cmd("report"))
    a = s.add_parser("alarms", help="open drift alarms and flaky gates (at most 3 lines)")
    a.add_argument("--json", action="store_true")
    a.set_defaults(func=_cmd("alarms"))
    f = s.add_parser("flaky", help="how likely a red run of one gate is flaky (gate and release do not consult it yet)")
    f.add_argument("gate", help="gate key as recorded in outcomes (the gate id, e.g. checks)")
    f.add_argument("--json", action="store_true")
    f.set_defaults(func=_cmd_flaky)
    v = s.add_parser("variants", help="each brain variant against the current one on matched trials only")
    v.add_argument("--current", default="full", help="the arm to compare against (default full)")
    v.add_argument("--json", action="store_true")
    v.set_defaults(func=_cmd_variants)
    p.set_defaults(func=_cmd("report"))
