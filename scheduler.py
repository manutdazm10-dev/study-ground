from datetime import date, timedelta


def sm2_update(card: dict, quality: int, today: date | None = None) -> dict:
    """Update a card's SuperMemo SM-2 scheduling state in place and return it.

    quality: integer 0..5 (0-2 = fail/reset, 3 = hard pass, 4 = good, 5 = easy)
    """
    if not 0 <= quality <= 5:
        raise ValueError("quality must be between 0 and 5")

    ref_date = today or date.today()
    repetitions = int(card.get("repetitions", 0))
    interval = int(card.get("interval_days", 0))
    ease = float(card.get("ease_factor", 2.5))

    if quality < 3:
        repetitions = 0
        interval = 1
    else:
        if repetitions == 0:
            interval = 1
        elif repetitions == 1:
            interval = 6
        else:
            interval = max(1, round(interval * ease))
        repetitions += 1

    ease = ease + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    ease = max(1.3, round(ease, 4))

    card["repetitions"] = repetitions
    card["interval_days"] = interval
    card["ease_factor"] = ease
    card["last_reviewed"] = ref_date.isoformat()
    card["next_review_date"] = (ref_date + timedelta(days=interval)).isoformat()
    return card


def is_due(card: dict, today: date | None = None) -> bool:
    ref_date = today or date.today()
    due_str = card.get("next_review_date")
    if not due_str:
        return True
    return date.fromisoformat(due_str) <= ref_date
