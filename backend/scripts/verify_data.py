"""M3 数据校验：严格加载所有客户与库文件，并打印 ICP 分数梯度。

这是数据层的验收脚本 —— 不经过接口，直接验证「数据文件能否被正确解析、
五个客户是否拉开合理差距」。可重复运行。

用法（在 backend 目录下）：python -m scripts.verify_data
"""

import json
import pathlib

from app.domain.icp import evaluate
from app.schemas.seed import ClientSeed

DATA = pathlib.Path(__file__).resolve().parents[2] / "data"


def load_json(path: pathlib.Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    rows = []
    for path in sorted((DATA / "clients").glob("*.json")):
        seed = ClientSeed.model_validate(load_json(path))
        icp = evaluate(seed.signals)
        rows.append((icp.score, icp.grade, seed.company, icp.breakdown))

    print("客户 ICP 分数梯度：")
    for score, grade, company, bd in sorted(rows, key=lambda r: -r[0]):
        print(
            f"  {score:>3} {grade}  {company:<20} "
            f"出海{bd.overseas_maturity:>3} 产品{bd.product_maturity:>3} "
            f"缺口{bd.marketing_gap:>3} 付费{bd.buying_power:>3}"
        )

    caps = load_json(DATA / "capabilities.json")
    playbooks = load_json(DATA / "playbooks.json")

    print()
    print(f"客户数: {len(rows)}")
    print(f"服务模块数: {len(caps['modules'])}")
    print(f"触达模板数: {len(playbooks['outreach'])}")
    print(f"复盘模板数: {len(playbooks['review'])}")

    grades = [r[1] for r in rows]
    assert grades.count("A") >= 1, "至少需要一个 A 级客户用于演示优先跟进"
    assert grades.count("C") >= 1, "至少需要一个 C 级客户用于演示不跟进"
    assert len(caps["modules"]) == 8
    assert set(playbooks["outreach"]) == {"gap_first", "proof_first", "budget_first", "nurture"}
    print("\n校验通过。")


if __name__ == "__main__":
    main()
