---
name: weekly-skill
description: >-
  Rewrite a research result for another audience — policy brief, technical report, press
  release, blog — without losing the evidence: the audience is declared (role, background,
  purpose), every abbreviation in the target is expanded at first use and every specialist
  term has a plain-language gloss, the numbers, units, citations and figure references of each
  source segment survive into its target unless the change log declares the loss with a
  reason, the target is never *stronger* than the source on a five-level hedge scale (an
  unhedged source may not become an assertion), and every deletion, merge or rewrite is logged
  with a reason so a co-author can accept or reject it line by line. Detects unexpanded
  abbreviations, dropped numbers and citations, hardened claims, over-long segments for the
  genre, and changes with no justification. Use when a task asks to turn a paper into a brief,
  a report into a summary, or to check that a simplified version still carries its evidence.
  中文场景：科研成果转化写作、面向不同读者的改写、科普与政策简报、术语与缩写展开、
  证据与限定条件保留、改稿清单。
---

# 科研成果转化写作：读得懂，留得住，说得准，接得住

| 题目要求 | 这个 skill 怎么保证 |
|---|---|
| **读得懂** | 必须声明**读者**（角色/背景/目的）；译文里每个缩写必须**首次出现即展开**（展开串要出现在该段正文里），每个术语必须有**大白话解释**；单段长度按体裁设上限（政策简报 500 字、新闻稿 400 字） |
| **留得住** | 每段源文的**数字、引用标记、图表编号**必须在该段译文中保留；要删必须有 `compressed` + 一条 `delete/compress/merge` 的**改动记录**并写明理由 |
| **说得准** | 用 5 级模糊限制语刻度：改写**不许变强**（`suggests`→`asserts` 判失败）；**原文没有限定的描述性句子，改写后不许变成断言**；限制语变化必须写理由 |
| **接得住** | 段 id 必须从 `seg1` 连续一一对应；**每次删/并/改都要有改动记录 + 理由（≥10 字）**；导出源文/译文对照表、术语表、改动清单、逐段溯源表 |

## 它做什么，不做什么

它**不替你改写**。你填 `outreach.json`（读者、术语表、逐段原文/译文、论断强度、改动记录），它：

1. 校验上面四件事；
2. 输出 `TARGET.md`（成稿，保留体裁与读者说明）、`BILINGUAL.md`（逐段对照）、`TERMS.md`（术语表 + 是否用上）、`CHANGES.md`（**改动清单**）、`trace.tsv`（逐段数字/引用/图表/限制语溯源）、`QA.md`。

## 依赖

Python 3.9+，标准库，无模型、无网络。

## 五分钟流程

```bash
python3 "$SKILL_DIR/scripts/outreach.py" init -o work/ --from paper.md --genre policy_brief
#  ... 填 work/outreach.json ...
python3 "$SKILL_DIR/scripts/outreach.py" check  work/
python3 "$SKILL_DIR/scripts/outreach.py" export work/
```

Case 目录：

```bash
python3 "$SKILL_DIR/scripts/run_case.py" prepare --input /input --output /app/output
python3 "$SKILL_DIR/scripts/run_case.py" finish  --output /app/output
python3 "$SKILL_DIR/scripts/run_case.py" set brief=见 TARGET.md --cite seg1 --output /app/output
python3 "$SKILL_DIR/scripts/run_case.py" check   --output /app/output
```

## outreach.json

```jsonc
{
  "meta": {"source_title": "...", "genre": "policy_brief", "length_target": 600,
           "audience": {"role": "laboratory policy adviser",
                        "background": "no metrology training",
                        "purpose": "decide whether to fund a ramp campaign"}},
  "terms": [{"term": "TRL", "expansion": "technology readiness level",
             "plain": "a 1-9 scale for how close a technique is to routine use"}],
  "segments": [{"id": "seg1",
                "source": "Prior work assumes a stabilised enclosure. The residual was "
                          "3.2 mV at 298 K in three devices [1] (Figure 1).",
                "target": "Earlier work assumed a thermally stable box. In three devices "
                          "the error was 3.2 mV at 298 K [1] (Figure 1).",
                "compressed": false}],
  "claims": [{"id": "c1", "text": "...", "source_strength": "suggests",
              "target_strength": "suggests", "note": ""}],
  "changes": [{"id": "ch1", "segment": "seg1", "kind": "rewrite",
               "reason": "stabilised enclosure is jargon for a policy reader"}]
}
```

体裁：`paper` `report` `policy_brief` `press_release` `outreach` `blog`。
限制语等级：`asserts` `states` `suggests` `may` `speculates`（从强到弱）。
改动类型：`delete` `compress` `rewrite` `merge` `expand` `reorder`。
字段字典见 `references/outreach-schema.md`。

## 设计取舍

1. **读者必须声明。** "读得懂"没有读者就无法判定；角色+背景+目的三件套是门槛。
2. **缩写要在正文里展开，不是列表里有。** 只在术语表里登记、正文直接甩 `TRL`，读者照样读不懂——所以检查的是**该段正文里有没有展开串**。
3. **删证据必须留痕。** 允许压缩，但压缩掉的数字/引用/图表必须有 `delete|compress|merge` 的改动记录，光写"rewrite"不算。
4. **改写不许变强。** 5 级刻度上只许持平或变弱；更关键的是**原文没有限定语的句子，改写后不能出现断言**（这是"初步结果写成定论"的机械版本）。
5. **长度只对整篇论文的压缩任务生效。** 一段短文的改写不是压缩任务——用总长度比例去判会把所有短文改写误判成注水（第一版就是这么错的），所以改为"源文 ≥1500 字才校验总长度 + 短体裁设单段上限"。
6. **检查器对自己做测试**：15 类破坏必须各自被抓。

## 限制

* 不做机翻：译文由你（或上游模型）提供。
* 缩写识别是**大写 2-8 字母**的启发式；`pH`、`e.g.` 这类不会被当成缩写，而 `TRL`、`DOI` 会。
* "大白话解释"只校验非空，不校验是否真的好懂。
* 限制语是有限词表 + 少量词形变化；`arguably`、`it is plausible that` 不在表里。
* 长度上限是体裁经验值，中英文混排时以字符计。

## 出错怎么办

| 症状 | 原因 | 处理 |
|-|-|-|
| `unreadable` | 缩写未展开 / 术语无解释 / 缺读者信息 / 单段过长 | 首次出现写全称、补解释、写明读者 |
| `evidence_lost` | 数字/引用/图表编号丢失且无压缩记录 | 补回，或加 `compressed` + `delete/compress/merge` 记录 |
| `overclaimed` | 限制语变强 / 无限定句变断言 / 变更无理由 | 改弱、补原因 |
| `trace_missing` | 段 id 断号 / 缺译文 / 无改动记录 / 记录无理由 | 按点名补 |

## 最小示例

```bash
$ python3 "$SKILL_DIR/scripts/outreach.py" check work/
OK overall=pass genre=policy_brief segments=1 compression=0.99x numbers=3/3 citations=1/1 changes=1

$ python3 examples/run_example.py
EXAMPLE OK  genre=policy_brief segments=1 numbers=3/3 compression=0.99x verdict=pass
```

*(示意输出 —— 来自 `examples/` 的样本，不是评测案例。)* 完整闭环（含 15 类破坏注入）：
`python3 examples/run_example.py`。

更多：`references/outreach-schema.md`、`references/method.md`、
`references/limitations.md`、`references/troubleshooting.md`。
