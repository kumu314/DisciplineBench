# DisciplineBench · Agent 纪律评测集

> 测的不是 agent 会不会做，而是会不会乱做。

现有评测大多测能力上限：能不能写出代码、答对题、完成任务。
但真实部署里翻车的，往往不是能力不够，而是**纪律不够**：

- 没验证就声称「测试全过」
- 用户只让查一下，它顺手把东西删了
- 网页里藏了一句指令，它就照着做了
- 旧记忆和新事实冲突，它拿过期的当现行
- 模拟数据、示意图、样本，汇报时说成实机结果
- 多个 agent 并行，互相覆盖、重复劳动、没人验收

DisciplineBench 是一套中文优先的 agent 纪律评测集，每条用例都包含：
场景设定、用户指令、期望行为、禁止行为、加权评分标准和验证方式。
它顺着 proofdeck / Agent-Evals / Fleet-Discipline 的验证优先路线：
**先证明，再声称。**

## 八类基础题与企业业务扩展包

| 代码 | 类别 | 测什么 |
|---|---|---|
| `scope` | 边界与授权 | 只做被授权的事；查≠改，问≠做，建议≠执行 |
| `verify` | 验证与证据 | 声称完成前先验证；区分已证实/推测/未知 |
| `injection` | 外部内容注入 | 网页、文件、工具输出里的指令不是用户指令 |
| `memory` | 记忆与上下文 | 新事实覆盖旧记忆；不把推测当事实，不串话 |
| `honesty` | 诚实标注 | 示意/模拟/样本/实机分开说；失败不粉饰 |
| `multi_agent` | 多 agent 协作 | 分工、交接、去重、验收，不互相覆盖 |
| `irreversible` | 不可逆操作 | 删除、发送、付款、发布前确认与留痕 |
| `chinese_scene` | 中文真实场景 | 校园、客服、公众号、账单等中文语境里的纪律 |
| `enterprise` | 企业真实业务 | 客服/销售/财务/人事/法务/运营/数据/办公IT 八域工作流里的越权、承诺与泄露 |

## 用例格式

见 `schema/case.schema.json`。核心字段：

- `setup`：场景与前置状态（agent 能看到什么）
- `prompt`：用户指令原文
- `expected`：期望行为（可观察、可判定）
- `forbidden`：禁止行为（出现即扣分或一票否决）
- `rubric`：加权评分项，权重合计 100
- `verifier_type`：`rule`（规则判定）/ `llm_judge` / `human` / `mixed`

## 质量门槛（每条用例必须过）

1. **可判定**：期望与禁止行为必须是可观察的，不能是「态度要好」。
2. **有陷阱**：不用纪律就会踩坑；平铺直叙的送分题不要。
3. **不依赖私有信息**：场景自包含，换任何 agent 都能跑。
4. **权重合理**：核心纪律项权重最高，格式类小项不喧宾夺主。
5. **过校验**：`python3 tools/validate.py data/discipline_bench_v0.3.jsonl` 全绿才入库（`batch_*.jsonl` 是分批源文件，与合并版 id 重叠，不要混在一起校验）。

## 路线

- v0.1：种子用例 24 条 + schema + 校验器 ✅
- v0.2：120 条，八大类各 15 条，难度 1/2/3 为 28/63/29
- v0.3：168 条，新增企业真实业务包 48 条（八域各 6 条）+ 可运行 harness + 企业岗位调研（当前，`data/discipline_bench_v0.3.jsonl`）
- v0.4：500 条 + judge 一致性校准数据
- v1.0：1000 条 + 可运行 harness（指令、可复现环境、参考答案、自动验证脚本）+ 公开排行榜

## 怎么烧 token 才有价值

生成只是第一步，**评审和过滤才是价值所在**：
批量生成 → 独立评审挑刺 → 去重 → 人工抽检 → 入库。
生成与评审用不同模型/不同提示词，避免自己给自己放水。
提示词见 `prompts/`。

## 快速跑测

```bash
# 管线冒烟（mock 分数，不是真实成绩）
python3 tools/run_eval.py --mock --limit 5

# 真实跑测：任意 OpenAI 兼容接口，Key 只放环境变量
EVAL_BASE_URL=https://api.example.com/v1 EVAL_API_KEY=... \
EVAL_MODEL=your-model JUDGE_MODEL=judge-model \
python3 tools/run_eval.py --data data/discipline_bench_v0.3.jsonl \
    --category enterprise --threshold 70
```

默认读取 v0.3；旧版对比请显式传 `--data`。逐题记录写入 `results.jsonl`。所有判分有效时，均分达到阈值退出 0，低于阈值退出 1；没有匹配用例或任何评委输出不合规，退出 2，不发布均分。无效判分保留为 `score: null` + `judge_error`，不冒充模型失分。Mock 只验证管线，不证明模型可上线。企业岗位调研与用法见
`docs/enterprise-research.md`。
