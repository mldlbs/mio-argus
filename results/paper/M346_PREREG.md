# M346 预注册（Sprint 1 第 1 步）：QGIS 画布 M5-V1-T1 像素-only 缩放控制任务批（30 tasks oracle 验证 + 像素/动作数据采集）

> 日期：2026-12-19（今日训练预算 4.0/600 分钟；采集 0/2；本步 **0 训练、1 次采集（1/2）**）；live ≤30 分钟；fresh QGIS pid 10408 running
> 背景：加速计划（`M5_ACCELERATION_PLAN.md`）：停止逐应用探针，先在已标定 QGIS 真实非 UIA 画布上打穿"任务生成→像素观测→动作→终局验证→训练数据"闭环。M335–M337 已知：canvas 1956×1241 @ (300,123)，基线 scale 318,059.20，滚轮 +d ≈ 缩放 1.00833^d，`set_extent` 精确恢复基线，bridge `canvas.scale` 为独立终局验证器。
> `moves:` M5-V1 主场景（不依赖 UIA 的应用，像素为主）：Sprint1 建立真实画布像素-only 缩放控制任务批与 oracle 可行性验证，生成像素截图/动作训练数据（30 tasks）。
> `expected_delta:` 30 tasks（target factor ∈ {0.75,0.80,0.85,0.90,0.95} 相对基线 scale，各 6 次；oracle 每次动作最多 scroll 15 单位、≤6 步、目标容差 ±3%）；每步保存**仅画布区域截图**（策略观测；PNG 到 `artifacts/computer_use/m5v/sprint1/`）+ 动作（scroll 单位）+ bridge scale 前后；每 task 结束 `set_extent` 恢复并核对；**strong = oracle 30/30 成功且 30/30 恢复基线；partial = 24–29 成功；fail <24 或恢复失败中止**；0 训练。
> `stop_rule:` 一次 live 批次 ≤30 分钟；采集 1 次（≤2/天）；0 训练；仅 QGIS 画布中心滚轮与 bridge `set_extent` 恢复/读取；不点 UI 控件/不输入/不写用户文件（仅写 artifacts/computer_use/m5v/sprint1/ 与 results JSON）；若基线恢复失败立即中止；记录实际结果不重试循环；不重训 Florence。

## 1. 协议（fresh QGIS pid 10408；0 训练；1 采集）
1. 清空/创建 `artifacts/computer_use/m5v/sprint1/`；读 baseline canvas（scale/rect/extent/center）；
2. 任务集：5 个 target factor（0.75/0.80/0.85/0.90/0.95）×6 = **30 tasks**（顺序打散固定 seed 20261219）；target_scale = base_scale × factor；
3. 每 task：`set_extent` 恢复基线并核对 scale/extent → 循环（≤6 步）：
   - 读 bridge canvas scale；
   - 若 |scale − target|/target ≤ 0.03 → 成功结束；
   - 截当前画布区域（[300,123,1956,1241]）保存 `tXX_sN.png`（策略观测数据）；
   - **oracle 动作**（用 bridge scale 反馈计算）：needed_zoom = (base_scale/target) / (base_scale/cur_scale)；dose = round(ln(needed_zoom)/ln(1.00833))，clamp 到 [1, 15]；鼠标移至画布中心，`pyautogui.scroll(dose)`，等 0.45s；记录 action/scale_before/scale_after；
   - 重复；
   - 终局：读 scale 判定成功；`set_extent` 恢复基线并核对（scale rel diff ≤1e-4、extent diff ≤1e-4）；
4. 汇总 JSON（30 tasks 成功数、恢复数、步数分布、平均步数、每步 PNG 数量）写 `results/computer_use/m346_sprint1_qgis_pixel_scale_batch.json`，manifest 写 `artifacts/computer_use/m5v/sprint1/manifest.json`。

## 2. 判定（锁定）
- **strong**：oracle 30/30 成功（终局 ±3%）且 30/30 恢复基线；
- **partial**：24–29 成功且全部恢复；
- **fail**：<24 成功或任一恢复失败（立即中止）。

## 3. 边界
- 本步仅验证任务机制/oracle 与产数据；未训练像素策略；策略观测仅为画布截图（训练时 target factor 为指令输入），bridge 仅作 oracle/终局验证（不喂给策略）；仅 QGIS 画布滚轮缩放，不含拖拽/键盘；0 训练；采集 1/2；不主张任务成功率/策略能力。
