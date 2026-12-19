# M350 预注册（live 评测，0 训练/0 采集）：像素策略 v1 log 头在 QGIS 画布上的像素-only 闭环缩放（10 unseen-target tasks）

> 日期：2026-12-19（今日训练预算 6.0/600 分钟；采集 2/2；本步 **0 训练、0 采集**——live 评测，不保存截图数据）；live ≤15 分钟
> 背景：`M349` 像素策略 v1（127,984 参数）held-out log MAE 0.0221、log-head dose hit±2 0.667、代理闭环 5/6。本步首次在真实 QGIS 画布上做**像素-only 闭环评测**：策略只接收画布截图（+目标倍率数值）→ 输出滚轮 dose；bridge `canvas.scale` 只作评测器终局验证（不喂给策略）；测试目标为未见倍率 [0.78,0.82,0.88,0.92,0.97] ×2 trials=10 tasks。
> `moves:` M5-V1 主场景（不依赖 UIA 的应用，像素为主）：像素策略 v1 live 像素-only 闭环评测（真实 QGIS 画布 + 独立 bridge 终局验证）。
> `expected_delta:` 10 tasks（5 unseen factors ×2；每 task `set_extent` 恢复 canonical 基线）≤8 步闭环：每步截图→resize 196×124→模型 log 头预测 log_scale→dose=clamp(round((pred_log−ln(factor))/ln(1.00833)),1,15)→画布中心 scroll→评测器 bridge scale 算误差；|scale−target|/target ≤0.03 即成功并提前停；终局恢复基线并核对；**strong = ≥8/10 成功且 10/10 恢复；partial = 6–7/10 成功且恢复 10/10；fail = ≤5/10 或恢复失败**；0 训练/0 采集。
> `stop_rule:` 一次 live 评测 ≤15 分钟；0 训练、0 采集（不保存截图/轨迹数据文件，仅结果 JSON）；仅 QGIS pid 7508 画布截屏读取、画布中心聚焦单击 + 滚轮动作、bridge `set_extent`/`canvas`/`close_dialogs`；不点 UI 控件/不输入/不写用户文件；若模态窗或前景阻挡则先 click 画布中心聚焦并核验（同 M347），若仍失败一次记录停止；不重训 Florence。

## 1. 协议
1. 加载 `artifacts/computer_use/m5v/sprint1/policy_v1.pt`（M349 定义网络，eval 模式）；
2. `call(close_dialogs)`；设 canonical 基线 extent [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202] 并读 base scale（期望 ≈318,059.20）；前景检查/点击画布中心聚焦 QGIS；
3. 任务：factors [0.78,0.82,0.88,0.92,0.97] ×2=10 tasks（固定 seed 打散）；每 task：
   - `set_extent` 恢复 canonical 基线，等 0.35s，读 canvas 验证；
   - 循环 step=1..8：截取画布区域 [300,123,1956,1241] → PIL resize 196×124 → 模型 log 头预测 pred_log → dose=clamp(round((pred_log−ln(factor))/ln(1.00833)),1,15) → `pyautogui.moveTo(cx,cy)` + `pyautogui.scroll(dose)` → 等 0.45s → 评测器读 bridge `canvas.scale` 算 `rel_err=|scale−target|/target`；若 ≤0.03 成功停止；
   - 终局 `set_extent` 恢复基线，等 0.3s，读回验证（scale rel≤1e-4、extent diff≤1e-4）；
   - 记录 steps（pred_log/dose/scale_after/rel_err）、task_success、restored；
4. 汇总结果 JSON；判据判定。

## 2. 判定（锁定）
- **strong**：≥8/10 成功（终局 ±3%）且 10/10 恢复基线；
- **partial**：6–7/10 成功且 10/10 恢复；
- **fail**：≤5/10 或任一恢复失败（中止）。

## 3. 边界
- 仅 QGIS 画布缩放、5 unseen factors、10 tasks；策略输入仅截图+目标 factor（bridge 只作评测器）；不保存数据/0 采集；0 训练；不代表其他任务/应用/成本；不主张主场景达成。
