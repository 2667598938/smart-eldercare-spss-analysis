"""Shared coding scheme for the SAV, CSV dictionary and IBM syntax."""

cov = ["gender", "age", "education", "income", "self_care", "living_condition", "experience"]
cov = ["cov_" + c for c in cov]
items = "PU1 PU2 PU3 PEOU1 PEOU2 UI1 UI2 ITS1 ITS2 PV1 PV2 PR1 PR2".split()
# Explicit stable codes; do not repair ambiguous original income boundaries.
mappings = {
    "gender": ("性别", "nominal", [("Male", "男"), ("Female", "女")]),
    "agegrp": (
        "年龄组",
        "ordinal",
        [
            ("60 ~ 74 years old", "60–74岁"),
            ("75 ~ 90 years old", "75–90岁"),
            ("＞ 90 years old", "90岁以上"),
        ],
    ),
    "educ": (
        "学历",
        "ordinal",
        [
            ("Illiterate", "未接受正规教育"),
            ("Primary School", "小学"),
            ("Junior High School", "初中"),
            ("High School and above", "高中及以上"),
        ],
    ),
    "income": (
        "月收入类别（保留来源边界）",
        "ordinal",
        [
            ("＜ 1000 yuan", "低于1000元"),
            ("1000 ~ 2000 yuan", "1000–2000元"),
            ("2001 ~ 3000 yuan", "2001–3000元"),
            ("＞ 3001 yuan", "高于3001元（原标签）"),
        ],
    ),
    "care": (
        "自理能力",
        "ordinal",
        [
            ("Fully independent", "完全自理"),
            ("Need some help", "需要部分帮助"),
            ("Fully dependent", "完全依赖"),
        ],
    ),
    "living": (
        "居住方式",
        "nominal",
        [
            ("Individuals living alone", "独居"),
            ("Living with spouse only", "仅与配偶居住"),
            ("Living with children only", "仅与子女居住"),
            ("Living with spouse and children", "与配偶及子女居住"),
        ],
    ),
    "exper": (
        "智能家居了解程度（原始类别）",
        "ordinal",
        [
            ("No knowledge", "不了解"),
            ("Understanding", "了解"),
            ("Familiar", "熟悉"),
            ("Mastery", "掌握"),
            ("Proficient", "熟练"),
        ],
    ),
}
# The source categories run from no knowledge to proficiency; keep the original labels.
labels = dict(
    zip(
        items,
        [
            "智能家居是生活必需系统",
            "智能家居更能满足需要",
            "智能家居改善生活质量",
            "智能家居容易学习操作",
            "智能家居生活便利",
            "未来主动购买智能家居产品",
            "愿向亲友分享智能家居产品",
            "子女会指导使用",
            "子女指导下容易操作",
            "购买和使用费用可接受",
            "智能家居物有所值",
            "相信智能家居安全稳定（原始编码）",
            "相信智能家居不会泄露隐私（原始编码）",
        ],
    )
)
scales = {
    "pu": items[:3],
    "peou": items[3:5],
    "ui": items[5:7],
    "its": items[7:9],
    "pv": items[9:11],
    "pr": items[11:],
}
scale_names = dict(
    zip(
        scales,
        ["感知有用性", "感知易用性", "使用意愿", "代际技术支持", "感知价值", "PR原始方向得分"],
    )
)

derived = {
    "pr_rev": ("PR反向敏感性得分", "scale", {}, "6-pr，仅核对方向"),
    "age2": ("年龄二分组", "nominal", {0: "60–74岁", 1: "75岁及以上"}, "agegrp>=2"),
    "care2": ("自理能力二分组", "nominal", {0: "完全自理", 1: "需要帮助或依赖"}, "care>=2"),
    "maxsame": ("13题同一选项的最大次数", "scale", {}, "各选项频数的最大值"),
    "flag70": (
        "同一选项达70%的质量标记",
        "nominal",
        {0: "未达到", 1: "达到"},
        "maxsame>=10，仅用于敏感性检验",
    ),
}
likert = dict(enumerate(["完全不同意", "不同意", "中立", "同意", "完全同意"], 1))
book = {"id": ("受访者编号", "nominal", {}, "匿名唯一键")}
for name, (label, measure, pairs) in mappings.items():
    book[name] = (
        label,
        measure,
        {i: k[1] for i, k in enumerate(pairs, 1)},
        "按原始类别编码，保留来源边界",
    )
for item in items:
    book[item] = (
        labels[item],
        "ordinal",
        likert,
        "沿用原工作簿分值，方向不作实质解读" if item.startswith("PR") else "按原始回答赋值",
    )
for k, v in scales.items():
    book[k] = (scale_names[k], "scale", {}, "所有题项齐全时取均值 " + ",".join(v))
book.update(derived)
predictors = ["pu", "peou", "its", "pv", "pr"]
