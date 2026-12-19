"""Ten small Postgres databases for ten agent tools, priced three ways.

Competitor figures: listed prices and documented behavior, read Dec 19, 2026
(supabase.com pricing and compute docs; neon.com plans docs). No competitor
account, no measured competitor bill.
Floo figures: listed prices from getfloo.com/pricing (rates effective
Dec 15, 2026), plus two probe apps measured in floo-org on Dec 19, 2026,
plus the operator's measured minute-write dashboard unit from post 49.
Month = 730 hours. Each database holds about 1 GB.
"""

HOURS = 730
DBS = 10

# ---- Listed prices, Supabase Pro (one org, ten Micro projects) ----
SUPABASE = {
    "pro_plan_per_org": 25.00,
    "micro_per_hour": 0.01344,      # about $10/project/month, always on
    "compute_credit_per_org": 10.00,  # covers exactly one Micro
}

# ---- Listed prices, Neon Launch (ten projects, no plan fee) ----
NEON = {
    "per_cu_hour": 0.106,
    "min_cu": 0.25,                  # smallest autoscaling floor
    "storage_per_gb_month": 0.35,
    "gb_per_db": 1.0,
}

# ---- Listed prices, Floo Pro, plus measured units ----
FLOO = {
    "pro_plan_per_month": 25.00,     # up to 5 builders, unlimited apps
    "included_credits": 25.0,        # monthly credits match plan price
    "credit_price": 1.00,            # extra credits are $1 each
    "postgres_min_per_db_month": 3.0,  # dev and prod together, usage counts
    "postgres_per_cu_hour": 0.37074,   # the honest debit, see article
    "measured_minute_write_db_month": 6.00,  # operator figure, post 49
    # Probe apps measured Dec 19, 2026 in floo-org, then deleted:
    "probe_a_db_recorded_usd": 0.00038,
    "probe_b_db_recorded_usd": 0.00028,
    "probe_a_deploy_seconds": 66,
    "probe_b_deploy_seconds": 120,
}


def supabase_fleet(dbs=DBS):
    compute = dbs * HOURS * SUPABASE["micro_per_hour"]
    return SUPABASE["pro_plan_per_org"] + compute - SUPABASE["compute_credit_per_org"]


def neon_fleet(awake_hours_per_day, dbs=DBS):
    awake = awake_hours_per_day * HOURS / 24
    per_db = awake * NEON["min_cu"] * NEON["per_cu_hour"] \
        + NEON["gb_per_db"] * NEON["storage_per_gb_month"]
    return dbs * per_db


def floo_cash(usage_credits):
    extra = max(0.0, usage_credits - FLOO["included_credits"]) * FLOO["credit_price"]
    return FLOO["pro_plan_per_month"] + extra


def floo_fleet(per_db_credits, dbs=DBS):
    return floo_cash(dbs * max(per_db_credits, FLOO["postgres_min_per_db_month"]))


if __name__ == "__main__":
    print("Fleet: 10 databases, 1 GB each, month = 730 hours")
    print(f"Supabase Pro, 10 Micro projects, always on:      ${supabase_fleet():8.2f}/mo")
    print(f"Neon Launch, heartbeat every minute, never sleeps: ${neon_fleet(24):8.2f}/mo")
    print(f"Neon Launch, awake 1 hour a day:                 ${neon_fleet(1):8.2f}/mo")
    print(f"Floo Pro, usage under the 3-credit minimum:      ${floo_fleet(0):8.2f}/mo cash")
    print(f"Floo Pro, measured minute-write unit $6/db:      ${floo_fleet(6):8.2f}/mo cash")
    print()
    print("Per database, heartbeat fleet:")
    print(f"  Supabase marginal project: ${HOURS * SUPABASE['micro_per_hour']:.2f} plus plan share")
    print(f"  Neon never-sleeping floor: ${HOURS * NEON['min_cu'] * NEON['per_cu_hour'] + 0.35:.2f}")
    print(f"  Floo measured minute-write unit: ${FLOO['measured_minute_write_db_month']:.2f}, minimum ${FLOO['postgres_min_per_db_month']:.2f}")
