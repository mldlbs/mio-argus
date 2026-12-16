# M228 结果：冻结 GPT2 语义编码器路线 **fresh hard 0/10、exact 0/10（last-layer mean-pool cosine）→ fail，编码器路线边界**

> 日期：2026-12-17　预注册：`M228_PREREG.md`（fresh hard10 GPT2 cosine top-1：≥7 strong，5–6 partial，<5 fail；blocking-instrument）
> 成本：**0 训练 / 0 采集 / 0 点击**；脚本内部推理 **6.26 秒**（含 torch 导入总 shell 约 0.46 分钟）；今日训练预算仍 **1.6/600 分钟**、采集 **1/2**。

---

## 1. 结果（live 候选快照 235 项 / 唯一文本 176；固定协议）

| 方法 | dev M225 hard10 top-1 | **fresh hard10（主判据）** | exact10（M220） |
|---|---:|---:|---:|
| **GPT2 最后隐藏层 mean-pool cosine（主）** | 0/10 | **0/10 = 0%** | 0/10 |
| GPT2 `wte` 词向量均值 cosine（次诊断） | 0/10 | 0/10 | 6/10 |
| lexical2（live 帧 IDF，词面角色过滤） | 0/10 | 0/10 | 10/10 |
| hybrid `0.5*z(cos)+0.5*z(lexical2)`（固定） | 0/10 | **1/10 = 10%**（New Temporary Scratch Layer→正确） | 10/10 |

- 预注册判定：fresh GPT2 主判据 **0/10 <5 = fail**；GPT2 最后隐藏层 mean-pool 连 exact10 都 **0/10**（经常排到 `Digitizing Toolbar`/`Point cloud data management`/长 HTML news 文本等），说明该池化/表示不适合作为零样本标签相似度；`wte` 均值只对精确标签有部分信号（6/10 exact）但对低重叠改写 0/10；固定混合也仅 fresh 1/10（且 exact 10/10 来自 lexical2 主导）；
- live 候选池本轮为 **235 项（176 唯一文本）**，比 M220/M226 的 191 项多（UIA 树/异步面板内容变化；已检查无 QGIS 对话框残留，桌面仅 QGIS 主窗+其他应用；候选池数量变化如实记录）；
- 0 训练/0 采集/0 点击；QGIS 状态未变；single QGIS/10 控件；结果 **不**支持 GPT2 语义编码器路线。

## 2. 判定与边界

- **fail / 编码器路线边界**：本地缓存 GPT2（124M）最后隐藏层 mean-pool cosine 对低词面重叠 hard paraphrase 无信号；`wte` 均值与 hybrid 也未解决 fresh hard；3 次语义尝试（M225 词面 0/10、M226 8B teacher partial 6/10 但 60–85s、M227 teacher paraphrase 蒸馏 fresh 0/10）加上 M228 GPT2 仍失败；
- 不能宣称已解决开放自然语言语义映射；当前 7,745 参数环境反馈策略的真实能力边界是：**可访问名/词面保持指令 + 环境候选列表**（M218 97.71%、M219 12/13、M220 10/10、M223 同集 8B 29.14% vs 97.71%、M224 选择 14/14），不是无名称重叠的自然语言理解；
- 按预注册 stop rule / §5：**停止重复词面/同配置语义蒸馏**，转向**任务重定义 + 多步闭环深化**（把可判定任务定义为 grounded accessible-name 环境反馈任务；推进 M224 多步闭环验证/完成度）；不重训 Florence。

## 3. 下一步（`M229`）

- 按 §5 任务重定义/多步路线：先处理 M224 partial（5/7）的验证瓶颈——**同一 7 个安全菜单→对话框两步任务**，把点击后等待从 1.1s 提升到 **2.5s** 并记录目标候选 `enabled` 标志，重新跑一次 live 两步闭环（M220 配方确定性重训 0.5 分钟；0 采集）；
- 判据：原始 7 任务完整 2 步成功 ≥6/7 = strong、5/7 = partial、≤4/7 = fail；恢复必须 100%；若之前 2 个失败项仍无窗口，按 enabled 标志区分“环境禁用/无操作项”与“策略失败”，并记录多步任务口径；
- 若仍 partial/fail：按 §5 把主任务重定义为**可验证单步/菜单打开任务**（M219 12/13、M220 10/10、M224 菜单打开 7/7），在后续继续做真实负载/成本/多应用；不再在低重叠 NL 语义上重复同配置，不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M228：冻结 GPT2 语义编码器路线 fail（fresh 0/10；last-layer exact 也 0/10；wte exact 6/10；hybrid fresh 1/10；0 训练/采集/点击；6.26s）；编码器路线边界，按 §5 转 M229 任务重定义/多步闭环验证（M224 7 任务 2.5s 等待+enabled 诊断） |
