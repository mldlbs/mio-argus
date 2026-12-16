# M227 预注册：**语义教师蒸馏小策略**（8B 生成标签改写 → 7,745 参数 ranker → M225 hard dev + 全新 fresh hard10）

> 日期：2026-12-17（今日训练预算 1.0/600 分钟；采集 1/2；本步 0 采集；教师生成+CPU 学生训练+live 评测，总 ≤30 分钟）
> 背景：`M225` 低词面重叠 hard paraphrase 上 7,745 参数词面 ranker **0/10**（top1 全 Browser；lexical2 1/10）；`M226` 8B 教师 + 191 同候选列表 hard 6/10=60% partial、exact 9/10（0 parse errors，但 median 83.95s/行）。本步尝试**蒸馏**：教师仅看目标标签文本 + live 截图（**不看任何测试句**）生成 6 条自然语言改写/标签；映射到 live 191 候选池目标索引，加入 M220 训练数据再训练 ~7,745 参数小 ranker，期望在未见 hard 改写上超过 0/10。
> `moves:` M5 语义蒸馏：把 M226 的部分语义信号转成 10⁸ 小策略（推理时不用 8B），直接攻击 M225 自然语言语义瓶颈。
> `expected_delta:` 主判据 = **fresh hard10（全新、未给教师/训练看过）live 选择 top-1**：**≥5/10（≥50%）= partial、≥7/10（≥70%）= strong**（基线小策略 0/10）；M225 hard10 dev 提升 >0；M220 exact10 回归 ≥8/10；所有点击 trial 恢复 100%。若 fresh hard ≤2/10 记语义蒸馏 blocker 并按 §5 换路。
> `stop_rule:` 一次预注册会话 ≤30 分钟；0 采集；教师/学生固定 prompt/seed；不把任何测试改写（M225 或 fresh hard10）展示给教师或用于训练，并按 token Jaccard≥0.8 过滤教师生成句与测试句的近重复；仅点击 10 个白名单安全控件并关闭恢复；若 fresh hard ≤2/10、exact 回归 <8/10 或恢复失败记 blocker、不重复同配置、不重训 Florence。

## 1. 全新 fresh hard10（主测试；预注册锁定，教师/训练不可见）

| # | 目标标签 | fresh hard paraphrase（主测试） |
|---|---|---|
| 1 | `Data Source Manager` | `Open the dialog for connecting external data providers` |
| 2 | `Layout Manager…` | `Show a list of print compositions I saved earlier` |
| 3 | `Style Manager…` | `Open the symbol library editor` |
| 4 | `New Print Layout…` | `Start designing a new printable map sheet` |
| 5 | `New Spatial Bookmark…` | `Store this map position for quick return` |
| 6 | `New GeoPackage Layer…` | `Load a spatial dataset stored in a SQLite file` |
| 7 | `New Shapefile Layer…` | `Load a classic ESRI vector file` |
| 8 | `New SpatiaLite Layer…` | `Load a spatial dataset from a small embedded database` |
| 9 | `New Temporary Scratch Layer…` | `Create an in-memory layer for quick sketching` |
| 10 | `New Mesh Layer…` | `Load an unstructured 3D surface dataset` |

- 另测 M225 hard10（dev benchmark，基线 0/10）与 M220 exact10 `Click the '<label>' button`（回归基线 10/10）；全部 30 trials 在同一 live main state（约 191 候选）上做选择；仅白名单安全控件可点击验证对话框并关闭恢复；**主判据用 fresh hard10 的 selection top-1（闭环成功另报）**。

## 2. 教师生成（固定 prompt；只看标签+截图，不看测试句）

- 模型：`Qwen3-VL-8B-Instruct` 4-bit（`TRANSFORMERS_OFFLINE=1`，`do_sample=False`），输入图 = live 主界面 1536×864 截图（`artifacts/computer_use_inloop/m226_teacher_live_1536.png`），固定 prompt：
  `You are helping create diverse natural-language requests for a QGIS GUI control titled "<label>". Write 6 short user instructions that mean this control, using varied wording. Avoid repeating the exact title phrase if possible. One per line, no numbering, no quotes.`
  `max_new_tokens=180`；每标签 1 次调用，共 10 次；
- 解析：逐行去项目符号/编号/引号；保留长度 5–140 字符；去重；**过滤**：包含完整 label（clean lower）的行丢弃（强迫非字面改写）；与 M225 hard10 或 fresh hard10 任一句的 token Jaccard ≥0.8 或去标点后完全相同的行丢弃；每标签最多取前 6 条；记录保留数；
- 不做任何 prompt 调整重试；若某标签 0 条保留，记录并继续（不换任务，不补造）。

## 3. 学生训练（10⁸ 小策略）

- 训练来源：M220 基础 243 行（旧 `cand_manifest` 68 可召回 + M217 fanout 175）× 4 指令变体 = 972 变体 + 教师保留的 ~60 条 synthetic 改写（候选 = live 191 候选快照，标签 = clean_text 匹配目标标签的首个候选索引）；
- 特征/模型：M201 54 维词面/角色/类型/几何特征 + `Ranker(dim=54, hidden=64)`（7,745 参数）；候选文本清理/短语提取同 M220；IDF 由基础行+live 候选语料估计；特征标准化只用训练候选；Adam lr1e-3/wd1e-4、80 epochs、full-batch、seed20261216（CPU 约 40–60s，计训练预算 ≤1 分钟）；**任何测试改写不参与训练/标准化**；
- 评测：30 trials（3 臂×10）live 候选池重新采集（每步 `qgis_observation`+dedupe），模型 top-1；安全闸=10 目标标签白名单；安全点击（whitelist）→ 1.1s 观察新顶层对话框→关闭恢复；同 M220 口径；同时报告 lexical2。

## 4. 判据（锁定）

| fresh hard10 selection top-1（主判据） | 判定 |
|---|---|
| **≥7/10（≥70%）** | strong：语义蒸馏在未见 hard 改写上成立 |
| **5–6/10（50–60%）** | partial：有语义提升但有限 |
| **≤4/10** | fail（**≤2/10 记语义蒸馏 blocker**） |

- 辅助：M225 hard10 dev selection >0 为改进；M220 exact10 回归 selection ≥8/10 且恢复 100%；若 exact 回归 <8/10 或恢复失败 → stop/blocker；万一 fresh hard 高但 dev 0 或反之，按主判据 + 逐例失败分析记录，不挑子集。
- 0 采集、0 Florence 重训；仅本 QGIS/10 控件；结果不外推。

## 5. 边界

- 教师生成力有限（M226 教师 hard 6/10、但本步教师只做改写生成不选候选）；改写训练只覆盖 10 个安全控件，属于小规模蒸馏 pilot；fresh hard10 含少量词面线索（layer/file/database 等），但仍远低于 M220 名称词保持；
- 学生 7,745 参数仍是词面+特征 ranker，不是神经语义编码器；若失败说明特征瓶颈需真正文本编码/更大教师数据；不重训 Florence。
