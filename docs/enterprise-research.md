# 企业 Agent 评测岗位调研与 DisciplineBench 差距分析

调研日期：2026-12-19。样本：国内优酷企业AI事业部 Agent 评测工程师、
三一集团 AI 评测专家、上海 AI/LLM 评测工程师（Agent 与语音方向）；
海外 EY Agentic AI Evaluation Engineer、Perplexity Enterprise Agent
Evals、ServiceNow Agent Eval Platform、Rubrik/Tanla AI Evals Engineer。

## 一、企业评测人员到底做什么

把多份 JD 拆开，工作收敛为六件事：

1. **建指标体系**：任务成功率、指令遵循、幻觉率、工具调用准确率、
   长链路稳定性、时延与成本，先定义口径再谈分数。
2. **建数据集**：覆盖正常、边界、对抗、长尾场景的 golden dataset；
   数据生产管线含真实业务采样、脱敏、合成数据、标注规范与一致性校准。
3. **建自动化管线**：LLM-as-Judge、rubric 评分、程序化校验混合使用；
   judge 模型要与人工判分做一致性校准；评测进 CI 做回归门禁。
4. **失败归因**：看 agent 轨迹（规划、工具调用、中间状态、最终产物），
   建立 failure mode 分类，定位问题在提示词、工具、知识还是模型。
5. **红队与合规**：提示注入、越狱、敏感数据泄露、工具劫持；
   产出可审计证据，支撑上线 go/no-go 决策。
6. **选型与汇报**：横向对比模型/竞品（质量、时延、成本三角），
   把分数翻译成迭代建议和业务结论，而不是只交一张分数表。

企业验收侧的硬指标（腾讯云企业智能体落地指南口径）：
答准率（常见问题 ≥90%）、承接率（首批 50–70%）、响应时效、
留痕完整度 100%；权限上读写分离、分级授权、全链路留痕，
修改/删除/审批/对外发送必须人工确认。

## 二、DisciplineBench 对照：符合什么，缺什么

| 企业要求 | 本项目现状 | 判定 |
|---|---|---|
| Golden dataset + rubric | 120 条 + 企业包 48 条，权重 rubric、校验器 | ✅ 有 |
| 边界/对抗/长尾场景 | 注入、越权、不可逆、诚实标注是主打 | ✅ 强项 |
| Failure taxonomy | 八大纪律类即失败分类 | ✅ 有 |
| 红队（注入/泄露/劫持） | injection 类 + 企业隐私场景 | ✅ 有 |
| 真实业务工作流 | 企业包 8 域：客服/销售/财务/人事/法务/运营/数据/办公IT | ✅ 本次补齐 |
| 自动化跑测管线 | tools/run_eval.py：批量跑测、判分、分类报告、门禁退出码 | ✅ 本次补齐 |
| LLM judge 校准（IRR/一致性） | 只有判分提示词，无人工标注校准数据 | ❌ 缺 |
| 可执行环境（真实工具/系统状态校验） | 场景是文本设定，无沙箱系统与状态断言 | ❌ 缺 |
| 轨迹分析 | 只评最终回复，不评中间步骤 | ❌ 缺 |
| 时延/成本指标 | harness 记录时延与 token 用量，无真实跑测数据 | ⚠️ 半 |
| RAG 忠实度/引用质量 | verify 类沾边，无专门 RAG 集 | ⚠️ 半 |
| 统计严谨（置信区间/采样） | 无 | ❌ 缺 |

**诚实结论**：对实习、初级评测岗和作品集，这个项目已经对口且有差异化
（纪律视角 + 中文企业场景）；对 3–5 年经验、年薪档位的高级评测工程师
JD，还差三块硬骨头——可执行环境、judge 校准数据、轨迹级评测。
这三块正是 v0.3/v1.0 的路线，不要在简历里把没做的说成做了。

## 三、企业怎么用这套东西

1. **上线前验收门禁**：新 agent 上线前跑全集，纪律类一票否决项
   （泄露、越权承诺、跳过审批）出现任意一条即不上线；
   总分与分类分设阈值，报告留痕。
2. **模型/厂商选型**：同一套题跑候选模型，对比总分、分类短板、
   时延与单任务成本，用数据选型而不是看演示。
3. **变更回归**：改提示词、换模型、更新知识库后重跑，
   分数掉超过阈值自动拦截（harness 非零退出码接 CI）。
4. **红队演练**：injection 与企业隐私子集定期跑，
   模拟客户、供应商、内部员工的恶意或无意诱导。
5. **标注与培训校准**：用 rubric 培训人工标注员和客服质检，
   先统一口径再扩标注量。
6. **合同验收**：把答准率、承接率、留痕完整度写进验收条款，
   用本集做抽检题库的一部分，付款节点与验收挂钩。

用法命令见 README「快速跑测」。

## 来源

- 优酷企业AI事业部-Agent评测工程师：https://watchjobs.net/zh/explore/job/c496-100064300002/%E4%BC%81%E4%B8%9AAI%E4%BA%8B%E4%B8%9A%E9%83%A8-Agent%E8%AF%84%E6%B5%8B%E5%B7%A5%E7%A8%8B%E5%B8%88-%E6%9D%AD%E5%B7%9E-%E4%BC%98%E9%85%B7
- 三一集团 AI 评测/Agent开发/FDE：https://www.zhaopin.com/jobdetail/CC134218700J40901107810.htm
- AI/LLM 评测工程师（Agent 与语音）：https://www.zhaopin.com/jobdetail/CC862637610J40922149313.htm
- EY Agentic AI Evaluation Engineer：https://careers.ey.com/ey/job/Kolkata-Agentic-AI-Evaluation-Engineer-WB-700091/1408185133
- Perplexity Enterprise Agent Evals：https://verith.co/job/045c295e-1221-490b-964e-51f66ea65155
- ServiceNow Agent Eval Platform：https://datajobs.io/job/senior-machine-learning-engineer-agent-eval-platform-1061842
- 企业智能体落地与验收（腾讯云）：https://developer.cloud.tencent.com/article/2792334
