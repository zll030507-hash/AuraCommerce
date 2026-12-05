"""痛点 → 服务模块匹配的行为契约。

这是方案撰写环节的核心判断：客户说的痛，对应我们哪个服务。
必须确定、可解释、可复现 —— 同一个客户每次跑出来的模块顺序要一致。
"""

from app.domain.matching import match_modules

CAPS = [
    {"key": "en_landing", "name": "英文落地页", "pain_keywords": ["英文", "落地页", "官网"]},
    {"key": "seo_content", "name": "SEO 内容基建", "pain_keywords": ["SEO", "内容", "搜不到"]},
    {"key": "paid_search", "name": "付费搜索投放", "pain_keywords": ["投放", "CPL", "广告"]},
    {"key": "kol_review", "name": "海外 KOL 评测", "pain_keywords": ["KOL", "媒体"]},
]


def test_matches_by_keyword_presence_in_pain_text():
    matched = match_modules(["英文站是机器翻译的，用户进来就走了"], CAPS)
    assert [m["module"]["key"] for m in matched] == ["en_landing"]


def test_ranks_by_number_of_matched_pains():
    pains = [
        "英文内容缺失",
        "官网没有落地页",
        "SEO 几乎没有流量",
        "Google 上搜不到我们",
        "投放试过但 CPL 太高",
    ]
    matched = match_modules(pains, CAPS)
    assert [m["module"]["key"] for m in matched][0] == "seo_content"


def test_excludes_modules_with_no_match():
    matched = match_modules(["英文内容缺失"], CAPS)
    assert all(m["matched_pains"] for m in matched)
    assert "kol_review" not in [m["module"]["key"] for m in matched]


def test_keyword_matching_is_case_insensitive():
    matched = match_modules(["google ads 的转化率很低，cpl 高"], CAPS)
    assert "paid_search" in [m["module"]["key"] for m in matched]


def test_limit_caps_module_count():
    pains = ["英文", "落地页", "官网", "SEO", "内容", "搜不到", "投放", "CPL", "广告", "KOL", "媒体"]
    assert len(match_modules(pains, CAPS, limit=2)) == 2


def test_result_is_deterministic():
    pains = ["英文内容缺失", "SEO 没流量"]
    assert match_modules(pains, CAPS) == match_modules(pains, CAPS)


def test_ties_keep_original_catalog_order():
    matched = match_modules(["英文站质量差", "seo 没流量"], CAPS)
    assert [m["module"]["key"] for m in matched] == ["en_landing", "seo_content"]


def test_empty_pains_returns_empty():
    assert match_modules([], CAPS) == []


def test_matched_pains_are_traceable():
    pains = ["英文站是机器翻译的，用户进来就走了"]
    matched = match_modules(pains, CAPS)
    assert matched[0]["matched_pains"] == pains
