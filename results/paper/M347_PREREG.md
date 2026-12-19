# M347 预注册（M346 重试一次）：Sprint1 QGIS 像素缩放 30-task 批——模态对话框防护 + 滚轮预检 + canonical 基线

> 日期：2026-12-19（今日训练预算 4.0/600 分钟；采集 1/2；本步 **0 训练、1 次采集（将达 2/2）**）；live ≤30 分钟；QGIS pid 7508 running
> 背景：`M346` 30-task 批 fail（0/30；Save Project 模态对话框拦截全部滚轮，scale 始终不变；30/30 `set_extent` 恢复成功；180 张无效截图；采集 1/2）。当前 QGIS pid 7508 桥正常、无模态窗（标题 `Untitled Project — QGIS`），canvas extent 为世界范围 scale 674,673.23。本步只修仪器（模态清理 + 焦点预检 + 显式基线），不改任务判据。
> `moves:` M5-V1 Sprint1：在 QGIS 真实画布上取得合法 oracle 像素缩放任务批数据（30 tasks），打穿任务→像素观测→动作→终局验证链路。
> `expected_delta:` 预检（click 画布中心 + scroll(+3)）scale 必须变化（factor 0.95–0.995）；通过后设 canonical 基线 extent、跑 30 tasks（factor 0.75/0.80/0.85/0.90/0.95 ×6，oracle dose cap 15/step ≤6 步，截图存 `artifacts/computer_use/m5v/sprint1/` 覆盖旧图，终局 bridge scale ±3%，每 task `set_extent` 恢复）；**strong = 30/30 达成且 30/30 恢复；partial = 24–29；fail <24 或恢复失败或预检失败中止**；0 训练。
> `stop_rule:` 一次重试 ≤30 分钟；采集 1 次（2/2 上限）；0 训练；仅 QGIS 画布像素动作（左键单击中心聚焦+滚轮）与 bridge `set_extent`/`close_dialogs`/`canvas`；仅对 QGIS pid 7508 的 Save/模态窗口用 Esc/close_dialogs 关闭；不碰其他应用/用户文件；若预检仍失败则记录 fail/blocker 并停止（不再第三次重复同配置）；不重训 Florence。

## 1. 协议
1. 模态防护：`call({"op":"close_dialogs"})`；枚举 QGIS pid 可见窗，若存在标题含 `Save`/`保存`/`Project`/`关闭` 的非主窗则 SetForegroundWindow + Esc 并等 0.5s；验证前景为 QGIS 主窗（标题含 QGIS/Untitled）；
2. 用 `set_extent` 设 canonical 基线 extent [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]；读 base scale（期望 ≈318,059.20 ±1%）；
3. **预检**：点击画布中心 (1278,743)（Pan Map 工具单击无副作用）→ 读 scale_before → `scroll(+3)` → 等 0.5s → 读 scale_after；要求 factor ∈ [0.95, 0.995]；若失败则重新检查模态窗并 SetForegroundWindow 后重试一次；仍失败则判 fail 中止（不跑 30 tasks）；
4. 预检后 `set_extent` 恢复 canonical 基线；按 M346 同协议运行 30 tasks（5 factor×6，固定 seed 20261219；oracle dose=round(ln(cur/target)/ln(1.00833))，clamp [1,15]；≤6 步；每步截图 `tXX_sN.png`；终局 |scale-target|/target ≤0.03；每 task `set_extent` 恢复并核对）；
5. 汇总 results JSON + manifest；判据同 M346。

## 2. 判定（锁定，同 M346）
- **strong**：oracle 30/30 成功且 30/30 恢复基线；
- **partial**：24–29 成功且全部恢复；
- **fail**：<24 成功或任一恢复失败或预检失败中止。

## 3. 边界
- 仅任务机制/oracle/数据合法性验证；未训练策略；bridge 仅作 oracle/终局验证，不喂给策略；0 训练；采集 2/2；不主张能力达成。
