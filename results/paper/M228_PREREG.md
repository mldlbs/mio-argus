# M228 预注册（blocking-instrument，换编码路线）：本地缓存 **GPT2 语义编码器**在 live 191 候选池上的语义相似度评估

> 日期：2026-12-17（今日训练预算 1.6/600 分钟；采集 1/2；本步 **0 训练 / 0 采集**；≤5 分钟）
> 标记：`blocking-instrument`（新文本编码路线的前置判断）：M225/M227 已 3 次证明 54 维词面/角色/位置特征小 ranker 在低词面重叠 hard paraphrase 上失败（M225 dev 0/10、M227 fresh 0/10/dev 1/10）；8B 教师带 191 候选列表也只 hard 6/10 且 60–85s/行。按 §5 换路：测试本地缓存完整的冻结 **GPT2（124M，~10^8 量级，`artifacts/hf_cache/models--gpt2`）** 最后一个隐藏层 mean-pool 语义嵌入能否给低词面重叠改写提供可用的候选排序信号。
> `moves:` M5 语义编码路线：在相同 live 191 候选池快照上，用冻结 GPT2 语义嵌入（指令 vs 候选文本）做 zero-shot cosine 排序 + 固定权重混合 M220 词面信号，评 10 M225 dev + 10 fresh hard（主判据）+ 10 exact 控制；决定是否值得 M229 用 GPT2 嵌入训练小头（蒸馏）或转任务重定义/多步闭环。
> `expected_delta:` 主判据 fresh hard10 selection top-1：**≥5/10（≥50%）= partial、≥7/10（≥70%）= strong**（词面小策略基线 0/10；lexical2 1/10）；同时报告 dev M225、exact10、GPT2-hybrid 与每行 top-1/延迟；若 fresh <5/10 记录预训练 GPT2 编码器边界并按 §5 转任务重定义/多步闭环深化（不重复 M225/M227 同配置）。
> `stop_rule:` 一次预注册离线/live 观察评测 ≤5 分钟；0 训练、0 采集、0 点击；固定 GPT2 模型/层/池化/混合权重，不在测试上调 prompt/权重；若 GPT2 载入失败 2 次或 fresh <5/10 记录 blocker/边界并换路；不重训 Florence。

## 1. 固定评测设置（锁定）

- 候选池：当前 live QGIS main state 的 `qgis_observation` + dedupe 候选快照（与 M220/M225 相同，预计 ~191 项）；每项文本 `clean_text`（去尾部省略号），候选类型仅作记录；
- 测试指令（30 条）：
  - 10 条 M225 dev hard paraphrase（与 M225 完全同句）；
  - **10 条 fresh hard10 主测试**（M227 预注册锁定，教师/训练未见过；`Open the dialog for connecting external data providers` 等）；
  - 10 条 M220 exact 控制 `Click the '<label>' button`；
- GPT2 语义嵌入（冻结，offline）：本地完整 GPT2（`GPT2Model`，local_files_only），tokenizer 最大长度 64（padding/truncation）；取**最后一层 hidden state 按 attention mask mean-pool**，L2 normalize；指令向量与每个候选文本向量点积=cosine；候选按 cosine 取 top-1（并列取第一个）；同时报告 `wte` 词向量均值 cosine 作为次诊断（不改变主判据）；
- 混合（hybrid，固定规则）：每行分别对 `gpt2_last_cos` 与 `lexical2_score`（角色过滤 + live 帧 IDF 词面）做 z-score，`0.5*z_cos + 0.5*z_lex` 取 top-1；只报告，不改主判据；
- 不点击、不改 QGIS 状态、0 训练/采集；结果写 `results/computer_use/m228_gpt2_semantic_encoder.json`。

## 2. 判据（锁定）

| fresh hard10 GPT2 cosine top-1（主判据） | 判定 |
|---|---|
| **≥7/10** | strong：GPT2 语义编码器有可用信号 → M229 训练小头/混合蒸馏 |
| **5–6/10** | partial：有部分语义信号，先分析哪些概念可匹配 |
| **<5/10** | fail：记录预训练 GPT2 语义编码器边界；按 §5 转任务重定义 / 多步闭环深化，不再重复词面/同配置 |

- 辅助：M225 dev、exact10、hybrid 与 wte 诊断仅报告；exact10 GPT2 若异常低说明表示/输出格式问题而非任务不可解，按实记录；
- 0 采集、0 训练、0 点击、不重训 Florence；单 QGIS/10 控件；不对外主张。

## 3. 边界

- GPT2 124M 略高于 10^8（1.24×10^8），仍按 10^8 量级；它是通用语言模型，不含 GIS 领域知识；
- 主判据为 live 候选池上的选择 top-1（closed-loop 点击/对话框不在本步骤）；硬改写仍是 10 条人工句（6/8 语义相近）；与 M225/M227 相同 fresh hard10，已预注册锁定。
