# M221 结果（blocking-instrument 失败/作废）：8B 同集对照 **30 分钟墙钟超时，仅完成 46/175 行（0 hit、42 解析失败）**；并发现 fanout `menubar.png`/`main.png` 为**全黑图**

> 日期：2026-12-16 23:38 → 2026-12-17 00:09　预注册：`M221_PREREG.md`（≤30 分钟；超时/失败记录 blocker，不静默缩小集、不重复同配置）
> 成本：**0 训练 / 0 采集**；GPU 4-bit 推理 **30.07 分钟（1804.1 秒）**；按预注册 stop rule 在 30 分钟墙钟停止（exit 3），未完成 175 行 ⇒ **不得把部分结果当 8B 基线**。

---

## 1. 执行与结果（仅记录，不作为 8B 能力结论）

- 模型：`Qwen3-VL-8B-Instruct` 4-bit（`slow_arm_server.py`，`TRANSFORMERS_OFFLINE=1`，`side=0` 原图 2560×1440）；加载 25.6s；
- 30 分钟墙钟内完成 **46/175 行**（`menubar:0..12` 13 行 + `main_controls:0..32` 33 行；**尚未到达任何 menu_XX 行**），随后触发 `wall_limit_s=1800` stop；
- 46 行中：**0 hit**、**42 行 `no numbers` 解析失败**、仅 4 行输出数字；
  - 4 行解析输出几乎都是 `(0,0)` / `(7.7,0)`，目标矩形在工具栏顶部（如 `New Print Layout…` rect `[112,49,144,80]`），0 hit；
  - 中位延迟（仅 server ms）**13,383 ms**，但实际墙钟约 **39 s/行**；4 个解析行 server 延迟 **77–78 s/行**；按此速率 175 行需 ~2 小时，30 分钟不可能完成；
- 结果 JSON：`results/computer_use/m221_fanout_8b.json`（`status=timeout_partial`，`comparison.env_beats_8b=null`）；partial 在 `artifacts/computer_use_inloop/m221_8b_partial.json`；
- 预注册判定：**blocking-instrument 失败**；不重试同配置（30min/2560×1440/原图），不缩成 46 行子集。

## 2. 关键发现：fanout 截图有 2 张**全黑**（数据完整性 bug，M217 遗漏像素校验）

- 8B 42/46 行的原始回复直接说 **“There is no visible 'Project' menu or any UI elements in the provided screenshot”** 等；
- 检查 fanout `shots/` 像素统计：
  - `menubar.png`：2560×1440，10,811 bytes，**mean=0.0，std=0.0，min=max=0（全黑）**；
  - `main.png`：2560×1440，10,811 bytes，**mean=0.0，std=0.0（全黑）**；
  - 其余 12 张 `menu_XX.png`：~255–292 KB，mean≈245.9、std≈28（有真实 UI 内容）；
- M217 采集时只校验了 UIA 矩形/路径/路径/像素重复，未做像素非空校验；`menubar.png` 与 `main.png` 是采集开始连续两张（QGIS 刚最大化/聚焦后的抓屏），`menu_XX` 在点击菜单并等待后有内容；
- 影响范围：
  - **M218/M220 环境反馈候选排序结果不受影响**：它们只用 UIA/菜单候选 `text/type/rect`，不读取截图像素；M218 top-1 97.71%、M220 精确/改写 10/10 仍成立（边界仍为可访问名词面检索）；
  - **任何视觉模型（8B/Florence/ViT）在 fanout `menubar.png`/`main.png` 上的评测作废**；M221 前 46 行恰全是这两张黑图，因此 0 hit/解析失败不能解释为 8B 无能力；
  - M217 结果补记见 `M217_RESULTS.md` 末节（已追加）。

## 3. 下一步（`M222`，先修仪器再补同集 8B）

- 不直接用 M221 残缺结果；按 stop rule 记录 blocker；
- **M222**：重新采集一份**像素有效**的 QGIS fanout（新会话，今日采集 0/2 → 1/2），采集器加**每张截图非黑/非空校验**（mean/std>0，失败重采/等待重绘），并同时保存 **1536×864 下采样副本+缩放 rect**（与旧 M213 的 1536×864 口径一致，8B 速度约 3–4 s/行而非 39 s/行）；
- 校验 14/14 图非黑、~175 行具名目标、rect 有效；本轮**不**跑 8B（下一步 M223 用新有效集 + 1536×864 跑同集 8B，≤30 分钟可完成）；
- 0 训练，0 重训 Florence；旧 fanout 数据保留为历史（文本候选证据仍可引用，视觉评测标注作废）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M221 8B 同集基线超时（46/175，0 hit，42 parse errors，30.07min；~39s/行）并发现 fanout menubar.png/main.png 全黑（mean/std=0）；基线作废/blocker；环境反馈 M218/M220 文本排序不受影响；下一步 M222 像素有效重采+1536×864 副本，然后 M223 8B |
