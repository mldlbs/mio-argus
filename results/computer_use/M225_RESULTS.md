# M225 结果：低词面重叠 hard paraphrase **0/10 = 0%（fail，语义瓶颈 blocker）**；top-1 全是 `Browser`，lexical2 仅 1/10

> 日期：2026-12-17　预注册：`M225_PREREG.md`（strong ≥7/10，partial 5–6/10，fail ≤4/10；≤2/10 记语义 blocker）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **32.2 秒**（计 0.5 训练分钟）；live 10 trials 总 **1.35 分钟**；今日训练预算 **1.0/600 分钟**、采集 **1/2**。

---

## 1. 结果（同一 10 个安全对话框控件，10 条低词面重叠 hard paraphrase）

| 指标 | 结果 |
|---|---:|
| 完整闭环成功（选择正确+对话框打开+恢复） | **0/10 = 0%**（fail） |
| 模型 top-1 选择正确 | **0/10**（全部 top-1 = `Browser`，不在安全白名单 → 10/10 `blocked_safety`，**未点击**） |
| 对话框打开 | 0/10（均未点击） |
| 安全恢复 / bridge ping | **10/10**（无操作，屏幕/状态正常） |
| lexical2 选择正确（参考） | **1/10**（仅 `Data Source Manager` 命中；其余如 Layout→Pan Map、Style→New、Print→Pan Map、Spatial→Save、GeoPackage→Database、Shapefile→Vector Toolbar、SpatiaLite→Database、Temporary→Add Group、Mesh→New 3D Map View） |
| M220 词面保持改写参照（历史） | 10/10（同控件，但改写保留目标名称关键词） |

- 预注册判定：**0/10 ≤2/10 ⇒ fail + 语义瓶颈 blocker**；不重复同配置。
- 逐条 top-1：全部 `Browser`（模型 54 维词面/角色/位置特征在低重叠输入下没有匹配词，排序退化到固定先验 `Browser`）；安全白名单拦截了全部错误点击，QGIS 状态未变、无对话框打开、10/10 restored。
- Hard paraphrase 例：`Create a blank page for making a map poster` → `New Print Layout…`；`Add a throwaway drawing surface` → `New Temporary Scratch Layer…`；`Edit how layers are drawn` → `Style Manager…`；`Add a 3D grid dataset` → `New Mesh Layer…`；`Open the window for adding data connections` → `Data Source Manager`。

## 2. 判定与边界

- **明确边界**：M220 的“改写鲁棒”来自**名称词保持**（目标标签的 distinctive noun 仍在改写里）+ 短语归一化/字符词面特征；一旦去掉这些词（低词面重叠 hard paraphrase），7,745 参数词面特征 ranker **0/10**，lexical2 也只有 1/10。因此当前小策略是**环境反馈候选文本的词面检索器**，不是语义理解器；不能宣称自然语言泛化；
- 10 个任务全部安全阻断（0 点击），restore 10/10；单应用/QGIS 10 个控件；6 vs 8 语义相近（GeoPackage/SpatiaLite）但不是 0/10 的原因（连唯一描述清楚的 Data Source Manager 也未命中）；
- 0 采集、未重训 Florence；小 CPU 重训 32.2s 已计预算。

## 3. 下一步（`M226`，按 §5 转向语义路线）

- 按预注册 stop rule 的 pivot：验证**语义教师**可行性——用已缓存 `Qwen3-VL-8B-Instruct` 4-bit，在相同环境反馈候选列表（候选 text/type/rect 或 live UIA 列表）上做候选选择（blocking-instrument：先确认 8B teacher 能否解这 10 条 hard paraphrase，再决定是否蒸馏成 10⁸ 小策略）；
- 预注册一次 8B 语义教师评测：固定 prompt（候选列表+指令→选编号/名称），10 条 hard paraphrase（可附 10 条 exact 作为对照），报告 top-1 选择/解析/延迟；若 teacher ≥70% 建立蒸馏方向（M227 用 teacher 生成 grounded 改写/软标签训练小模型），若 <50% 记录语义任务/prompt 边界并换路；不重复 M225 配置、不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M225 低词面重叠 hard paraphrase live 0/10（top1 全 Browser，10/10 安全阻断未点击；lexical2 1/10；M220 名称词保持改写 10/10）；语义瓶颈 blocker；下一步 M226 8B 环境候选语义教师验证（blocking-instrument） |
