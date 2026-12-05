"""全链路验收脚本（M4 五环节闭环 + M5 文案降级）。用法（backend 目录）：python -m scripts.verify_stages"""

from fastapi.testclient import TestClient

from app.main import app


def main() -> None:
    c = TestClient(app)
    c.post("/api/reset")

    # 前置校验：未出方案就跑交付 → 409
    r = c.post("/api/clients/nevamind/delivery")
    print("跳步 delivery（应 409）:", r.status_code)
    assert r.status_code == 409

    # 一键跑完五环节
    r = c.post("/api/clients/nevamind/run-all")
    print("run-all:", r.status_code, "| stage:", r.json().get("stage"))
    assert r.status_code == 200
    assert r.json()["stage"] == "reviewed"

    # M4-9：详情接口必须能看到环节产出（上一版的缺陷点）
    d = c.get("/api/clients/nevamind").json()
    assert d["outreach"] and d["proposal"] and d["delivery"] and d["review"]
    print("详情含五环节产出: OK")
    print("  邮件主题:", d["outreach"]["primary"]["subject"])
    note = d["outreach"]["basis_note"]
    print("  文案状态:", note)
    assert "；文案" in note, "M5 文案层状态未写入 basis_note"
    polish = note.split("；文案", 1)[1].rstrip("）")
    assert any(k in polish for k in ("未配置模型", "模型润色完成", "模型不可用", "润色异常", "未调用模型")), (
        f"M5 文案层状态异常: {polish}"
    )
    print("  报价:", d["proposal"]["pricing"]["currency"], d["proposal"]["pricing"]["total"])
    print("  任务数:", len(d["delivery"]["tasks"]))
    print("  CPL:", d["review"]["metrics"]["cpl"])

    # 列表排序：被测客户在前
    lst = c.get("/api/clients").json()
    print("列表首项:", lst[0]["id"], "| stage:", lst[0]["stage"])

    print("M5 文案层: OK ->", polish)
    print("\n全链路验收通过（M4 五环节闭环 + M5 降级路径）。")


if __name__ == "__main__":
    main()
