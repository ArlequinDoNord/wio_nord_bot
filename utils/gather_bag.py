"""Общие помощники мешка добычи: перевод долей в целые карточки.

Мешок (database/db.py::draw_gather_card) хранит карточки по исходам. Состав строится из шансов
в процентах; здесь доли округляются до целых карточек так, чтобы сумма была ровно total.
"""


def largest_remainder(parts: dict, total: int) -> dict:
    """Целые карточки по долям: сумма ровно total, нулевые исходы не попадают в мешок."""
    floors = {k: int(v) for k, v in parts.items()}
    rest = total - sum(floors.values())
    for k in sorted(parts, key=lambda k: parts[k] - floors[k], reverse=True)[:max(0, rest)]:
        floors[k] += 1
    return {k: n for k, n in floors.items() if n > 0}
