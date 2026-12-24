# M560 预注册（H' Phase-2 方向只读选项评审——Phase-1 结案后路线选择（数据规模/表示/通用反馈控制器/任务族/10¹⁰ 边界）；只读文档；0 训练/0 采集/0 推理）

> 日期：2026-12-24（今日训练 6.36/600 分钟；采集 4、cap null；本步 **0 训练、0 采集、0 推理**，只读文档/分析；墙钟 ≤15 分钟）
> 背景：H' Phase-1 结案（M541–M558）：四应用 Task A 数据、通用检测/阈值校准完成；13.7M 双帧策略 M555 在留出 GIMP exact 2/20/MAE 6.95、同协议 Qwen3-VL-8B 4-bit M557 exact 1/20/MAE 11.7（零 dose 11.4）——两者均弱，仍不支持 H'。需只读评审 Phase-2 可行选项（成本/预算/风险/预期证据增益/kill criteria）并推荐下一步，避免盲目调参或同配置空转。
> `moves:` H' Phase-2 规划：Phase-1 后路线只读评审与推荐（0 采集/0 训练）。
> `expected_delta:` `M560_PREREG.md` + `results/computer_use/M560_RESULTS.md`：Phase-1 摘要 + 选项表 A–E（A 扩大跨应用数据/更多应用/留出版本；B 表示/输出重构：预测对象中心/像素位移或动作头；C 通用视觉反馈控制器：M550 通用检测器 + 截图差探测像素/键 + 视觉伺服闭环（无需每应用 oracle，0 训练）；D GIMP live 留出闭环与同协议 VLM 对照完善；E 10¹⁰ 可得性/边界复核）+ 推荐（如先做 C 的只读可行性与 live 对照，再按证据决定 A 数据规模）+ kill criteria；changelog v3.05；GOAL v2.77；**判定 560-ok = 选项表/推荐写入且 check_status_numbers 通过**；0 训练/0 采集/0 推理。
> `stop_rule:` 只读文档/分析（0 训练、0 采集、不推理、不启动应用）；不改既有结果 JSON；≤15 分钟。

## 1. 判定（锁定）
- **560-ok**：Phase-1 摘要 + 选项表 A–E（含成本/预算/风险/预期增益/kill criteria）+ 推荐写入 + M560_RESULTS + changelog v3.05 + GOAL v2.77 + check_status_numbers；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读评审；0 训练/0 采集/0 推理；不宣称任意界面或 H' 成立；10¹⁰ 未测边界保持。
