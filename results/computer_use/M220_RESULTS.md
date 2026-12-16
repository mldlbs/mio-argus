# M220 结果：改写鲁棒环境反馈策略 live **精确 10/10、改写 10/10 闭环成功（strong）**；lexical2 也 10/10（边界：任务名称词重叠高）

> 日期：2026-12-16　预注册：`M220_PREREG.md`（exact ≥9/10 且 paraphrase ≥8/10 = strong；exact ≥8/10 且 paraphrase ≥5/10 = partial；paraphrase <3/10 或 exact <8/10 = fail）
> 成本：**0 采集**；小 CPU ranker 训练 32.0 秒（972 变体样本，7,745 参数）；live 20 trials 总 **148.8 秒（2.5 分钟）**；今日训练预算约 **104.8/600 分钟**（采集 1/2）。

---

## 1. 设置

- 训练：旧 `cand_manifest` 68 可召回行 + 新 fanout 175 行（14 帧候选池），每行 4 个指令变体（原指令 + `Open the <clean>` + `Select <clean>` + `Use the <clean> tool`）= **972 变体样本**；候选文本去尾部 `…/...`，phrase 提取优先引号，无引号时剥离前导动词/末尾角色词；M201 54 维特征 + 7,745 参数 MLP，IDF/标准化只用训练候选，seed20261216；**不接触本轮 live 标签**；
- 独立 live 测试：10 个**未在 M219 使用**的安全 QGIS 工具栏对话框控件 × 精确/改写两臂（20 trials）；每步从 live `qgis_observation()` 全候选池（dedupe 后 **191 候选**）取候选；安全闸仅允许 10 个白名单控件文本；
- 独立验证：点击前记录可见顶层窗口；点击后 1.1s 内出现新的可见顶层窗口（≥40×30、非 tooltip）→ `dialog_opened`；记录标题后用 `WM_CLOSE`（必要时 Esc/bridge `close_dialogs`）关闭；无遗留新窗口且 bridge ping ok → `restored`；
- 闭环成功 = top-1 文本正确 且 `dialog_opened` 且 `restored`。

## 2. 结果（10 任务 × 2 臂）

| 臂 | 选择正确 | 对话框打开验证 | 安全恢复 | **闭环成功** | lexical2 选择正确 |
|---|---:|---:|---:|---:|---:|
| **精确** `Click the '<label>' button` | 10/10 | 10/10 | 10/10 | **10/10 = 100%** | 10/10 |
| **改写** 自然语言短语 | 10/10 | 10/10 | 10/10 | **10/10 = 100%** | 10/10 |

- 预置判定：**strong**（exact ≥9 且 paraphrase ≥8；实际 10+10）；所有 20 trials 均 `restored=True`、会话结束 bridge ping ok、`close_dialogs closed=0`、QGIS 仍 Untitled Project。
- 10 个任务：Data Source Manager / Layout Manager… / Style Manager… / New Print Layout… / New Spatial Bookmark… / New GeoPackage Layer… / New Shapefile Layer… / New SpatiaLite Layer… / New Temporary Scratch Layer… / New Mesh Layer…；改写例：`Create a new print layout`、`Add a new spatial bookmark`、`Create a temporary scratch layer`、`Create a new GeoPackage layer` 等；
- 打开后的真实对话框标题：Data Source Manager — Browser、Layout Manager、Style Manager、Create print layout、Bookmark Editor、New GeoPackage Layer、New Shapefile Layer、New SpatiaLite Layer、New Temporary Scratch Layer、New Mesh Layer；全部被安全关闭并恢复。

## 3. 判定与边界

- **成立**：M219 的 live 近似模板瓶颈（改写 0/13）在 M220 被解决：统一 phrase 提取 + 候选文本清理 + 4 变体改写增广后，在全新 10 个对话框控件上精确 10/10、改写 10/10、恢复 100%；小策略仍仅 7,745 参数，环境反馈候选池 191；
- **重要边界**：本 10 条改写都保留了目标名称的关键名词（layout manager、style manager、print layout、spatial bookmark、GeoPackage/shapefile/SpatiaLite/temporary scratch/mesh layer 等），所以 `lexical2` 也拿到 **10/10**——策略达到的是词面检索天花板，不能证明对**无名称重叠的深层语义改写**有效（例如“给打印地图新建一张图纸” vs `New Print Layout…` 这种将在下一步考）；
- 任务仅为 QGIS 工具栏安全入口（打开对话框→关闭），不改数据、无多步状态；单应用/单布局；20 trials；
- 训练含 fanout 175 行（本轮起从 held-out 转为训练）；独立测试是本轮 20 live trials；0 采集；未重训 Florence。

## 4. 下一步（`M221`）

- 补上 M218/M220 强结果所缺的 **同集 10¹⁰ 对照**（blocking-instrument）：在完全相同的 M217 fanout 175 行/14 图上，用已缓存 `Qwen3-VL-8B-Instruct` 4-bit + `slow_arm_server.py` 跑零样本坐标预测，按同一 `target_rect` 判 hit，与 M218 环境反馈 7,745 参数 ranker 的 171/175=97.7% 直接对比，并记录延迟/成本；
- 预注册一次推理（≤30 分钟，0 训练/0 采集）；若 8B 高于/接近小策略则如实记录边界，不据此挑数据或改判。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | M220：改写鲁棒 ranker（972 变体，训练32s）在全新 10 个 live 安全对话框控件上精确 10/10、改写 10/10、恢复10/10（strong）；lexical2 也 10/10（名称词重叠高，属边界）；下一步 M221 同集 8B 4-bit 对照 |
