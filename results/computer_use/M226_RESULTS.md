# M226 结果（blocking-instrument）：8B 语义教师 + 同候选列表 **hard 6/10 = 60%（partial）**、exact 9/10；0 解析失败但每行 60–85s

> 日期：2026-12-17　预注册：`M226_PREREG.md`（hard ≥7/10 strong，5–6 partial，<5 fail；20 trials，≤30 分钟）
> 成本：**0 训练 / 0 采集**；Qwen3-VL-8B 4-bit 推理 20 trials 总 **1223.5 秒（20.4 分钟）**，load 33.5s（≤30 分钟墙钟内完成）；今日训练预算仍 **1.0/600 分钟**、采集 **1/2**。

---

## 1. 结果（live 191 候选列表 + live 截图 1536×864，固定 prompt，只做语义候选选择不点击）

| 指令臂 | n | 正确 top-1 | 解析失败 | 中位延迟 |
|---|---:|---:|---:|---:|
| **M225 hard paraphrase（低词面重叠）** | 10 | **6/10 = 60%** | 0 | **83,953 ms** |
| M220 exact 控制（`Click the '<label>' button`） | 10 | **9/10 = 90%** | 0 | 78,213 ms |

- 预注册判定：hard **6/10 = partial**（≥5 但 <7，未达 strong；8B 教师有语义信号但不足够/不稳定，且延迟极高）；
- Hard 正确 6：Data Source Manager（`Open the window for adding data connections`）、Layout Manager（`Manage saved map compositions`）、New Print Layout（`Create a blank page for making a map poster`）、New Shapefile Layer、New SpatiaLite Layer、New Mesh Layer（`Add a 3D grid dataset`）；
- Hard 错误 4：Style Manager（`Edit how layers are drawn` → 选 `Layer Styling`，语义邻近错）、New Spatial Bookmark（→ 选 `Data Source Manager`）、New GeoPackage Layer（`single-file SQLite database` → 选 `New SpatiaLite Layer`，6/8 语义相近）、New Temporary Scratch Layer（`throwaway drawing surface` → 选 `New Map View`）；
- Exact 唯一错误：`Click the 'New Spatial Bookmark…' button` → 模型输出编号 148 = `Data Source Manager`（长列表编号/注意力错误，非语义相似）；其余 9/10 正确；
- 数值延迟：33.5s 加载；20 trials 20.4 分钟，多数 60–85s/行（因为 191 行候选列表 + 1536×864 图像 + 4-bit 8B prefill）；0 解析失败（全部回复数字或含“数字+名称”）；总 1223.5s。
- 对照：M225 7,745 参数词面 ranker hard **0/10**、lexical2 **1/10**；M220 名称词保持改写 10/10；M226 8B 教师 hard 6/10 显示**有部分语义信号但仅 60% 且极慢**，不是可直接替代的可靠教师。

## 2. 判定与边界

- blocking-instrument 结果：**partial（6/10，未达 strong ≥7/10）**；不能声称 8B 教师可靠解决低词面重叠自然语言；但 6/10 正确说明部分语义映射可行（尤其带领域词/概念提示的 3D grid→Mesh、print poster→Print Layout 等），可支撑小规模教师蒸馏尝试（M227）；
- 教师 prompt 含全部 191 候选（含重复/无关/混杂项）且带图；长列表+编号可能造成 exact 也有 1 错；每行 60–85s 说明 10¹⁰ 级模型做候选选择成本远高于 7,745 参数 ranker（M223 8B 纯定位 ~2.6s/行仍远慢）；
- 不点击鼠标，QGIS 状态未变；0 采集、0 训练、未重训 Florence；单 QGIS/10+10 任务；hard 6/10 人工集（6/8 语义相近）。

## 3. 下一步（`M227`）

- 小规模**语义教师蒸馏**：用同一 8B 4-bit 教师（只看目标标签文本+截图，不看 M225/新测试改写）为 10 个安全对话框控件各生成 6 条自然语言改写（过滤掉与测试句完全/高重合的句子），把 60 条改写映射到 live 191 候选池中的对应目标索引，加入 M220 训练数据训练一个 7,745 参数左右的小 ranker；在 20 条**训练未见 hard 改写**上做 live 选择/闭环：
  - 10 条 M225 原 hard 集（dev benchmark，基线 0/10）；
  - **10 条全新 fresh hard 改写**（预注册写明，不展示给教师/训练；主判据）：≥5/10 partial / ≥7/10 strong；M225 dev 有提升；M220 exact 10 条回归 ≥8/10；
- 若 fresh hard 仍 ≤2/10，记语义蒸馏 blocker 并按 §5 换更强文本编码/任务定义；不重复 M225 同配置、不重训 Florence；0 采集，预计教师生成+训练+live 选择 ≤30 分钟（只需选择，不必开全部对话框；如需闭环另跑）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M226：8B 教师 + 191 候选列表 hard 6/10=60% partial、exact 9/10，0 parse errors，median 83.95s/行，总 20.4min；有部分语义信号但慢/不稳；下一步 M227 小规模教师蒸馏 + fresh hard 选择测试 |
