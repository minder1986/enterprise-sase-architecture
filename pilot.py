"""Evaluate a fictional APAC migration in whole SGD, entirely offline."""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITES = {"SG": 15, "MY": 20, "AU": 15}
CHECKS = {"finance_login", "guest_denied", "remote_mfa", "dlp_block",
          "rollback_rehearsed", "diverse_last_mile"}
HEALTHY = dict.fromkeys(CHECKS, True) | {"failover_s": 3, "erp_p95_ms": 147}


def gate(observations):
    """An explicit failure wins over missing evidence. No rounding at the limit."""
    issues, unknown = [], []
    for key in sorted(CHECKS):
        value = observations.get(key)
        if value is False:
            issues.append(key)
        elif value is not True:
            unknown.append(key)
    for key, limit in [("failover_s", 5), ("erp_p95_ms", 180)]:
        n = observations.get(key)
        if type(n) not in (int, float) or not 0 <= n < float("inf"):
            unknown.append(key)
        elif n > limit:
            issues.append(key)
    status = "ROLLBACK" if issues else "HOLD" if unknown else "GO"
    return {"decision": status, "failed": issues, "missing": unknown}


def amount(x):
    if type(x) is not int or x < 0:
        raise ValueError("Use non-negative integers for months, sites and SGD")
    return x


def monthly(config, extra_per_site=0):
    """The target starts in the wave month. The legacy bill ends after overlap."""
    horizon = amount(config["horizon_months"])
    overlap = amount(config["overlap_months"])
    old = sum(map(amount, config["monthly_legacy_per_site"].values()))
    new = sum(map(amount, config["monthly_target_per_site"].values())) + amount(extra_per_site)
    move = amount(config["migration_per_site"])
    if config["currency"] != "SGD" or not old or not new:
        raise ValueError("Expected non-zero monthly totals in SGD")
    installed = dict.fromkeys(SITES, 0)
    schedule = {}
    for w in config["waves"]:
        m = amount(w["month"])
        if m in schedule or not 1 <= m <= horizon or set(w) != set(SITES) | {"month"}:
            raise ValueError("Check wave month and markets")
        for market in SITES:
            installed[market] += amount(w[market])
        schedule[m] = sum(w[k] for k in SITES)
    if installed != SITES:
        raise ValueError("The rollout must reconcile to 15 SG, 20 MY and 15 AU branches")
    total = sum(SITES.values())
    target, legacy, cumulative = 0, total, 0
    ledger = []
    for month in range(1, horizon + 1):
        joining = schedule.get(month, 0)
        target += joining
        legacy -= schedule.get(month - overlap, 0)
        charge = target * new + legacy * old + joining * move
        cumulative += old * total - charge
        ledger.append(dict(month=month, old=legacy, new=target, baseline=old * total,
                           transition=charge, net_to_date=cumulative))
    return ledger


def comparison(rows):
    # Find the first positive cumulative month that stays positive to the horizon.
    payback = None
    for row in reversed(rows):
        if row["net_to_date"] <= 0:
            break
        payback = row["month"]
    return {"baseline": sum(r["baseline"] for r in rows),
            "transition": sum(r["transition"] for r in rows),
            "net": rows[-1]["net_to_date"], "payback_month": payback}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extra", type=int, default=0, help="additional monthly SGD per migrated site")
    parser.add_argument("--ledger", action="store_true", help="show each monthly cash flow")
    args = parser.parse_args()
    config = json.loads((HERE / "branches.json").read_text(encoding="utf-8"))
    try:
        rows = monthly(config, args.extra)
    except ValueError as exc:
        parser.error(str(exc))
    print("MODEL ONLY | 50 branches | SGD")
    print(json.dumps(comparison(rows), indent=2))
    if args.ledger:
        print("month old new baseline transition net_to_date")
        for row in rows:
            print(*row.values())
    print("Independent pilot examples")
    for label, evidence in [("complete", HEALTHY), ("unverified carrier", HEALTHY | {"diverse_last_mile": None}),
                            ("data leak", HEALTHY | {"dlp_block": False})]:
        print(label, gate(evidence))


if __name__ == "__main__":
    main()
