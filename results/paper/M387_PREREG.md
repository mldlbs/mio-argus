# M387 预注册（Sprint 3E live 闭环验证：M385 single-head 策略 `policy_single_head_m385.pt`，10 新任务 seed 4246；0 训练/0 采集）

> 日期：2026-12-20 准备（防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，**0 训练/0 采集/不运行 live**；下一轮执行）
> 背景：Sprint 3 顺序 3B（near-target 覆盖修复 3b-ok）→ 3C（单/双头消融 3c-ok，single-head 偏好：127,009 参数，x MAE 1.3047，hit±1 0.925，但 near_target_exact/no_op_precision 均 0.5）→ 3D（动作前后截图闭环转移数据 partial 24/30，55 对 pre/post）→ 本步 **3E live 闭环验证**。live 结果单独报告，不与离线成绩混合。
> `moves:` M5-V 主场景多样性 Sprint 3E：用 M385 单头策略（near-target 扩展目标监督）在全新 10 任务上做 live 像素-only 闭环验证。
> `expected_delta:` 策略 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_single_head_m385.pt`（`PixelPolicyInkscapeXOnly` 127,009 参数，x_head×400=pred_x；需 M385 JSON verdict 3c-ok 且 preferred=single_head，否则脚本退出）；10 新 tasks（seed 4246；排除 manifests v1–v4 + M386 closed-loop manifest + seed4242–4245 全部已有任务对）；每 task 新临时 SVG；最小化 QGIS（按标题匹配，pid 动态）→ 启动 Inkscape → 等待屏内主窗 ≥900×600 → 强化前台聚焦（HWND_TOPMOST+SwitchToThisWindow+fg 校验）→ 空白点击 + `5` + 等 0.65s → 中心裁剪红域（≥15,000）点击选中 + 选中校验 Right1+CtrlS(+2) / Left1+CtrlS(回起点)（最多 3 次，第2次 bbox 中心）→ 鼠标移开；≤8 步：截窗 visible→392×248 RGB + target_x/400 → 单头模型 pred_x → `dose=clamp(round((target_x−pred_x)/2),−15,15)` → 方向键 |dose| 次 → Ctrl+S 等 0.9s → 外部解析 SVG `rect@x`（不喂策略）→ |x−target_x|≤2.0 成功停；每 task 仅清理本次 pid；结束恢复 QGIS 并 bridge 核对 canonical；记录每步 pred_x/action_dose/x_before/x_after/step_err 与失败分类（reset selection_failed / pred_x 偏差 / dose=0 死区 / 越界）；**strong = ≥8/10 成功且 10/10 起点/选中/清理恢复通过且无残留且 QGIS canonical；partial 6–7/10；fail ≤5/10 或恢复失败**；0 训练/0 采集（不保存截图）；保存 `M387_RESULTS.md`+JSON。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集/不启动 GUI）；执行时一次 live ≤15 分钟，0 训练/0 采集；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 临时 SVG 与本次启动 Inkscape pid；QGIS 若运行则最小化/恢复并 bridge 核对 canonical；只操作本次 Inkscape 窗口；不保存截图、不碰用户文件/配置/网络；失败记录/中止；不重训 Florence。

## 1. 协议
- 策略/输入/动作公式与 M379/M381 相同，仅换 M385 single-head 检查点（无 dose 分类头）；评测任务 seed 4246 全新 10 对；live 指标与离线 M385 分开报告。

## 2. 判定（锁定）
- **strong**：≥8/10 成功（终局 |x−target_x|≤2.0 且 ≤8 步）且 10/10 起点/选中/清理恢复通过且无残留 pid 且 QGIS canonical；
- **partial**：6–7/10 成功且恢复通过；
- **fail**：≤5/10 或任一恢复/清理失败。

## 3. 边界
- 单 Inkscape 对象水平位置任务；0 训练/0 采集；live 单独报告；不宣称跨应用/成本；不重训 Florence。
