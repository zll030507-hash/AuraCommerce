"""阶段机的行为契约。

客户旅程是单向的：分析 → 联系 → 方案 → 交付 → 复盘。
阶段只许前进或原地不动，永不允许因为重放请求或乱序到达而倒退。
"""

from app.domain.stage import can_advance, next_of, progress_percent, promote
from app.schemas.client import STAGE_LABELS, STAGE_ORDER, Stage


def test_stage_order_covers_all_stages():
    assert set(STAGE_ORDER) == set(Stage)


def test_every_stage_has_a_label():
    assert set(STAGE_LABELS) == set(Stage)


def test_stage_order_starts_at_discovered_and_ends_at_reviewed():
    assert STAGE_ORDER[0] == Stage.discovered
    assert STAGE_ORDER[-1] == Stage.reviewed


def test_next_walks_forward():
    assert next_of(Stage.discovered) == Stage.analyzed
    assert next_of(Stage.analyzed) == Stage.contacted
    assert next_of(Stage.contacted) == Stage.proposed
    assert next_of(Stage.proposed) == Stage.delivered
    assert next_of(Stage.delivered) == Stage.reviewed


def test_next_of_last_stage_stays_put():
    assert next_of(Stage.reviewed) == Stage.reviewed


def test_promote_moves_forward():
    assert promote(Stage.analyzed, Stage.proposed) == Stage.proposed


def test_promote_never_goes_backward():
    assert promote(Stage.delivered, Stage.analyzed) == Stage.delivered


def test_promote_is_idempotent():
    assert promote(Stage.proposed, Stage.proposed) == Stage.proposed


def test_promote_is_order_independent():
    assert promote(Stage.analyzed, Stage.reviewed) == promote(Stage.reviewed, Stage.analyzed)


def test_can_advance_rules():
    assert can_advance(Stage.discovered, Stage.analyzed) is True
    assert can_advance(Stage.discovered, Stage.reviewed) is True
    assert can_advance(Stage.proposed, Stage.proposed) is True
    assert can_advance(Stage.proposed, Stage.analyzed) is False


def test_progress_spans_zero_to_hundred():
    assert progress_percent(Stage.discovered) == 0
    assert progress_percent(Stage.reviewed) == 100


def test_progress_is_monotonic():
    values = [progress_percent(s) for s in STAGE_ORDER]
    assert values == sorted(values)
    assert all(0 <= v <= 100 for v in values)


def test_progress_has_five_equal_steps():
    values = [progress_percent(s) for s in STAGE_ORDER]
    assert values == [0, 20, 40, 60, 80, 100]
