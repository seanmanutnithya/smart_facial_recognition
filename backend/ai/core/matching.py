"""Pure decision logic for face matching (no database, easy to unit test)."""


def decide(candidates: list[tuple[int, float]], threshold: float, margin: float):
    """candidates: (person_id, cosine_similarity) rows, best first, may repeat a person.

    Returns (person_id | None, best_similarity, reason).
    Rules: best >= threshold, and best must beat the best *other* person by `margin`.
    """
    if not candidates:
        return None, 0.0, "no_candidates"
    best: dict[int, float] = {}
    for pid, sim in candidates:
        best[pid] = max(sim, best.get(pid, -1.0))
    ranked = sorted(best.items(), key=lambda kv: kv[1], reverse=True)
    top_id, top_sim = ranked[0]
    if top_sim < threshold:
        return None, top_sim, "below_threshold"
    if len(ranked) > 1 and top_sim - ranked[1][1] < margin:
        return None, top_sim, "ambiguous"
    return top_id, top_sim, "ok"
