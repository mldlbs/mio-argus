# M227 结果：8B 生成改写蒸馏小策略 **fresh hard10 0/10（fail，语义蒸馏 blocker 仍成立）**；M225 dev 1/10（+1）；exact 选择 10/10

> 日期：2026-12-17　预注册：`M227_PREREG.md`（主判据 fresh hard10 selection top1：≥7 strong，5–6 partial，≤4 fail；≤2 记语义蒸馏 blocker）
> 成本：**0 采集**；教师 8B 4-bit 10 次生成（约 65s 调用+加载）；小 ranker CPU 训练 **33.7 秒**（计 0.6 训练分钟）；总脚本 **4.42 分钟**；今日训练预算 **1.6/600 分钟**、采集 **1/2**。

---

## 1. 结果（30 live trials，同 191 候选池；固定 seed/prompt，测试句未给教师/训练）

| 评测臂 | 模型 selection top-1 | lexical2 selection | 对话框打开（点击后） | 恢复 | 完整闭环 |
|---|---:|---:|---:|---:|---:|
| **fresh hard10（主判据）** | **0/10 = 0%** | 1/10 | 1/10 | 10/10 | 0/10 |
| M225 hard10（dev，基线 0/10） | **1/10 = 10%**（+1） | 1/10 | 2/10 | 10/10 | 1/10 |
| M220 exact10（回归） | **10/10 = 100%** | 10/10 | 4/10（见注） | 10/10 | 4/10 |

- 预注册主判据：fresh hard **0/10 ≤2/10 = fail + 语义蒸馏 blocker**；dev 确实从 0→1 但远不够；exact 选择回归 10/10 通过；恢复 30/30 全通过。
- 教师生成（标签+1536 截图，固定 prompt，不给任何测试句）：10 个标签共保留 **55 条**改写（6/5/6/5/5/4/6/6/6/6；已滤掉含完整标签/与测试句 Jaccard≥0.8 的句子）；但多数仍保留技术名词（GeoPackage/Shapefile/SpatiaLite/Scratch/Mesh 等），只有 Data Source Manager/Style Manager 等少数变成低重叠语义描述；
- 学生：基础 243 行 ×4 变体 = 972 + 55 synthetic = **1027 个实例 / 130,065 条候选行**；特征 54 维，hidden=64，7,745 参数，Adam lr1e-3/wd1e-4 80 epochs，最终 loss 0.4006；live 191 候选快照 10/10 找到目标标签；
- Fresh 失败例：`Open the dialog for connecting external data providers` → 选 `Open…`；`Open the symbol library editor` → `Open…`；`Load a spatial dataset from a small embedded database` → 选 `Show Spatial Bookmarks`；`Load an unstructured 3D surface dataset` → `New 3D Map View`；大部分 top1 仍停在相邻/词面共享候选或非白名单（8/10 blocked_safety 未点击，安全）；
- Dev 唯一成功：`Add an ESRI vector file` → `New Shapefile Layer…`（教师改写/ESRI 词帮助）；其余仍失败；
- 注：exact 臂 selection 10/10 但本长混合会话中 dialog 打开仅 4/10（M220 独立 exact 会话为 10/10）；20 个前序硬改写 trial 后可能状态/时序漂移；本轮预注册 exact 回归判据是 selection ≥8/10（通过），恢复 30/30；不据此改判主判据。

## 2. 判定与边界

- **语义蒸馏 blocker 仍成立**：给 8B 教师只看标签生成改写，生成句大多保留目标名称技术词；小 ranker 仍是 54 维词面/角色/位置特征，fresh hard 0/10；M227 没有解决 M225 语义瓶颈；
- 与 M226 教师（给 191 候选列表时 hard 6/10、exact 9/10、60–85s/行）相比，教师**能选对约 60%** 但**无法只凭标签稳定生成低词面重叠的多样化改写**；蒸馏信号稀疏且被标签词主导；
- 30/30 restore、ping ok；0 采集；单 QGIS 10 控件；不重训 Florence。

## 3. 下一步（`M228`，§5 换编码路线）

- 不再重复词面特征 + teacher paraphrase 同配置（已 3 次语义尝试失败：M225 0/10、M226 teacher partial 6/10、M227 fresh 0/10）；按 §5 换路测试**预训练文本编码器**：本地缓存完整 GPT2（124M、~10^8 量级，offline）冻结隐藏状态 mean-pool 语义相似度（zero-shot cosine + M220 词面 ranker 混合）；
- 预注册 blocking-instrument：在 live 191 候选池快照上先评 GPT2 语义相似度对 10 M225 dev + 10 fresh hard + 10 exact 的 top-1；若 fresh ≥5/10 partial / ≥7 strong 则进入 M229 小头蒸馏；若 <5 记录语义编码器边界并彻底转任务重定义/多步闭环深化；0 训练/采集，预计 ≤5 分钟。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M227：8B 标签改写蒸馏（55 条，1027 实例，7,745 参数，训练 33.7s）→ fresh hard10 selection 0/10 fail、dev 1/10、exact 10/10、restore 30/30；语义蒸馏 blocker 仍成立；下一步 M228 换预训练 GPT2 文本编码器路线 |
