"""Owner-selected research limits; no monetary or provider quota grants."""

PROFILES = {
    "express": {"max_queries": 6, "pages_per_query": 2, "max_plan_revisions": 1,
                "max_followup_rounds": 1, "answer_attempts": 2,
                "sources_time_limit_minutes": 10, "coordinator_time_limit_minutes": 50},
    "focused": {"max_queries": 8, "pages_per_query": 2, "max_plan_revisions": 2,
                "max_followup_rounds": 2, "answer_attempts": 2,
                "sources_time_limit_minutes": 15, "coordinator_time_limit_minutes": 30},
    "comparison": {"max_queries": 16, "pages_per_query": 2, "max_plan_revisions": 2,
                   "max_followup_rounds": 3, "answer_attempts": 3,
                   "sources_time_limit_minutes": 25, "coordinator_time_limit_minutes": 60},
    "literature": {"max_queries": 30, "pages_per_query": 2, "max_plan_revisions": 3,
                   "max_followup_rounds": 4, "answer_attempts": 4,
                   "sources_time_limit_minutes": 45, "coordinator_time_limit_minutes": 120},
}


def profile_policy(value, seed_queries):
    if not isinstance(value, dict):
        raise ValueError("invalid research policy")
    p = dict(value)
    explicit = "profile" in p
    name = p.get("profile", "express")
    if not isinstance(name, str) or name not in PROFILES:
        raise ValueError("invalid research_policy.profile")
    defaults = PROFILES[name]
    time_keys = ("sources_time_limit_minutes", "coordinator_time_limit_minutes")
    if not explicit and any(k in p for k in time_keys):
        raise ValueError("time limits require an explicit profile")
    limits = (("max_queries", 1, defaults["max_queries"]),
              ("pages_per_query", 1, 3),
              ("max_plan_revisions", 0, 3 if explicit else 1),
              ("max_followup_rounds", 0, 4 if explicit else 1),
              ("answer_attempts", 1, 4 if explicit else 2))
    for key, low, high in limits:
        v = p.setdefault(key, defaults[key])
        if type(v) is not int or not low <= v <= high:
            raise ValueError(f"invalid research_policy.{key}")
    if explicit:
        for key in time_keys:
            v = p.setdefault(key, defaults[key])
            if type(v) is not int or not 1 <= v <= defaults[key]:
                raise ValueError(f"invalid research_policy.{key}")
    if len(seed_queries) > p["max_queries"]:
        raise ValueError("research query count exceeds authorized policy")
    return p


def caps(policy):
    p = policy or {}
    return {"max_queries": p.get("max_queries", 6),
            "max_pages": p.get("max_queries", 6) * p.get("pages_per_query", 2),
            "max_claims": 120 if "profile" in p else 30,
            "sources_seconds": p.get("sources_time_limit_minutes", 10) * 60,
            "coordinator_minutes": p.get("coordinator_time_limit_minutes", 50)}
