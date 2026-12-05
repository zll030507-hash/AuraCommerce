"""阶段机 —— 纯函数。

客户旅程单向推进：分析 → 联系 → 方案 → 交付 → 复盘。

单调性是硬要求：接口被重放、环节被乱序触发、或前端点错环节时，
绝不能让一个已经交付的客户退回「已分析」。这属于演示中最难解释的 bug。
"""

from app.schemas.client import STAGE_ORDER, Stage

_INDEX: dict[Stage, int] = {stage: i for i, stage in enumerate(STAGE_ORDER)}


def index_of(stage: Stage) -> int:
    return _INDEX[stage]


def next_of(stage: Stage) -> Stage:
    """下一阶段；已经是最后一阶段则原地不动。"""
    position = index_of(stage)
    return STAGE_ORDER[min(position + 1, len(STAGE_ORDER) - 1)]


def can_advance(current: Stage, target: Stage) -> bool:
    """能否从 current 走到 target。允许跳级，不允许倒退。"""
    return index_of(target) >= index_of(current)


def promote(current: Stage, target: Stage) -> Stage:
    """返回两者中更靠后的阶段 —— 与参数顺序无关，幂等。"""
    return target if index_of(target) > index_of(current) else current


def progress_percent(stage: Stage) -> int:
    """0 / 20 / 40 / 60 / 80 / 100，对应 5 个业务环节的完成度。"""
    return round(index_of(stage) / (len(STAGE_ORDER) - 1) * 100)
