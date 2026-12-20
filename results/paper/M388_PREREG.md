# M388 预注册（Sprint 3D 转移数据一致性审计：用 M385 single-head 模型对 M386 的 55 对 pre/post 截图测 `S_t→A_t→S_{t+1}` 视觉转移信号；0 训练/0 采集）

> 日期：2026-12-20（今日训练预算 12.0/600 分钟；采集 7、cap null；本步 **0 训练、0 采集**——离线只读审计）
> 背景：M386 采集了 55 对 pre/post 392×248 截图（28 动作步 + 27 no-op 转移，110 张 PNG），但尚未验证视觉转移是否可学习。本步用 M385 single-head 策略（127,009 参数，x_head×400=pred_x）对每对 pre/post 图像（相同标量输入 target_x/400）分别预测位置，比较 `pred_delta=pred_x_post−pred_x_pre` 与 Oracle `dx_actual`，并检验 no-op 对是否预测≈0；同时复核图像/标签/配对门禁。
> `moves:` M5-V 训练数据引擎 Sprint 3D 验证：量化 M386 动作前后截图的视觉状态转移信号（sign/幅度/no-op 一致性），决定后续是否做状态转移训练。
> `expected_delta:` 输入 `artifacts/computer_use/m5v/sprint2_inkscape_closed_loop/manifest.json`（M386：28 动作步 + 27 no-op=55 对；110 张 392×248 PNG）与 `policy_single_head_m385.pt`（`PixelPolicyInkscapeXOnly` 127,009 参数，x_norm=400）；输出 `results/computer_use/m388_transition_consistency_audit.json`：
> 1. **门禁**：110 张 PNG 存在/392×248/RGB/std>1（损坏=0）；pre/post 配对完整；动作步 dx_actual=±2d（≤0.01）全部精确；标签公式一致（0 不匹配）；no-op 对 x_before==x_after（dx=0）；记录每对像素差 mean_abs（no-op 应为 0/近 0）；
> 2. **动作转移（n=28）**：pred_x_pre vs x_before 的 x MAE；pred_x_post vs x_after 的 x MAE；`pred_delta` vs `dx_actual` 的 delta MAE、**符号一致率**、幅度相关（Pearson r）；按 dose 大小（≤3 / 4–8 / ≥9）与 small_offset 分组；
> 3. **no-op 转移（n=27）**：|pred_delta|≤1 单位占比（no-op 正确率）、平均 |pred_delta|、pred_delta 分布；像素差统计；
> 4. **信号判定**：**audit-ok = 门禁全过且指标产出**；信号分类：**signal-positive = 动作符号一致率 ≥0.70 且 delta MAE ≤3.0 单位 且 no-op |pred_delta|≤1 占比 ≥0.80**；**signal-partial = 符号一致率 ≥0.50 或 delta MAE ≤6.0 单位 或 no-op 占比 ≥0.50**；否则 **signal-fail**；0 训练/0 采集；保存 `M388_RESULTS.md`+JSON。
> `stop_rule:` 一次离线审计 ≤10 分钟；0 训练、0 采集；仅只读 M386 manifest/PNG 与 M385 检查点；不改数据/模型；不启动 GUI；记录实际；不重训 Florence。

## 1. 判定（锁定）
- **audit-ok**：门禁全过（图像/配对/dx/标签/no-op dx=0）且指标产出；
- 信号分类如上（signal-positive / signal-partial / signal-fail）。

## 2. 边界
- 离线只读审计；0 训练/0 采集；不宣称 live 提升；若信号可用 → M389 考虑转移训练；否则先修 reset/继续数据升级。
