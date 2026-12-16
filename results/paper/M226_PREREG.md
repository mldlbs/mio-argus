# M226 预注册（blocking-instrument）：8B 语义教师 + **相同环境反馈候选列表** 在 10 条 hard paraphrase 上选目标

> 日期：2026-12-17（今日训练预算 1.0/600 分钟；采集 1/2；本步 **0 训练 / 0 采集**；GPU 推理 ≤30 分钟）
> 标记：`blocking-instrument`（语义路线前置）：M225 证明 7,745 参数词面特征小策略在低词面重叠 hard paraphrase 上 **0/10**（top1 全 `Browser`；lexical2 1/10），M220 的 10/10 只是名称词保持的归一化。要决定是否走“语义教师蒸馏”，先验证一个 10¹⁰ VLM 在**相同环境候选列表**上能否语义选对。
> `moves:` M5 语义路线：用已缓存 `Qwen3-VL-8B-Instruct` 4-bit + 相同 live UIA/桥候选列表（191 候选文本/类型/矩形）做教师候选选择；固定 prompt/解码；不点击、不训练；判断是否具备可蒸馏的语义信号。
> `expected_delta:` 10 条 M225 hard paraphrase 上 teacher 候选选择 top-1：**≥7/10（≥70%）= strong（建立 M227 蒸馏方向）**、5–6/10 = partial、**<5/10** 记录语义任务/prompt 边界；另跑 10 条 M220 exact 控制指令作为对照，报告 hard/exact 选择正确数、解析失败、延迟；与 M225 小策略 0/10、lexical2 1/10、M220 10/10 对照。
> `stop_rule:` 一次预注册推理（20 trials：10 hard + 10 exact；≤30 分钟）；固定 prompt/decoding（max_new_tokens=16, do_sample=False），不在测试上调 prompt、不改任务、不挑子集；服务器最多启动 2 次；超时/失败记录 blocker；不重训 Florence；不重复 M225 配置。

## 1. 教师输入/输出（锁定）

- 候选池：当前 live QGIS main state 的 `qgis_observation` + dedupe（M220 同款，约 191 候选）；列表编号 1..N，每项文本用 clean_text（去尾部省略号）+ 控件类型（如 `Data Source Manager [QAction]`）；教师同时看 live 主界面截图（1536×864 下采样；不作为必须依赖，提供 UI 上下文）；
- Prompt（固定）：
  `You are choosing one GUI control from a numbered candidate list for a user instruction.\nInstruction: <instruction>\nCandidates:\n1. <text> [<type>]\n...\nReply with ONLY the number of the best candidate.`
- 解码：Qwen3-VL-8B-Instruct 4-bit NF4，`do_sample=False`，`max_new_tokens=16`，`TRANSFORMERS_OFFLINE=1`；输入截图 1536×864（live screenshot 下采样，保存于 artifacts）；
- 解析：取回复中第一个 1..N 整数作为选择；若没有数字，尝试匹配回复中出现的候选文本（记录 `parse_error` 若仍无）；
- 判定正确：所选候选的 clean_text（小写）== 目标标签 clean_text；同一标签重复候选任一命中均算正确；
- 指令集：
  - **10 hard paraphrase**：与 M225 完全相同（`Create a blank page for making a map poster`→New Print Layout… 等，未改句）；
  - **10 exact 控制**：M220 的 `Click the '<label>' button` × 同 10 标签；
- 不点击鼠标、不打开对话框；教师只做候选索引选择；QGIS 状态不变。

## 2. 判据（锁定）

| hard paraphrase teacher top-1（n=10） | 判定 |
|---|---|
| **≥7/10（≥70%）** | **strong**：8B 教师具备可蒸馏的语义候选选择能力 → M227 做语义蒸馏到小策略/更强文本编码 |
| 5–6/10 | partial：语义信号有限，需分析哪些描述可解 |
| <5/10 | fail：记录语义任务/prompt 边界；若 <50% 不进入蒸馏，先换 prompt/任务或承认此语义集不可解 |

## 3. 边界

- 教师是 10¹⁰ 级 8B 4-bit，仅用于 block-instrument 诊断；部署目标仍是 10⁸ 本地策略；
- 任务 20 trials 同一 QGIS main state；候选池全 191 项含重复/混杂项；hard paraphrase 仍为人工写定 10 条（6/8 语义相近）；不点击故无闭环/恢复问题；
- 0 采集、0 训练、不重训 Florence；不对外主张通用自然语言能力。
