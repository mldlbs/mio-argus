# M351 预注册（live 评测，0 训练/0 采集）：像素策略 v1 跨起始 extent 泛化（QGIS 画布，10 tasks）

> 日期：2026-12-19（今日训练预算 6.0/600 分钟；采集 2/2；本步 **0 训练、0 采集**——live 评测不保存截图）；live ≤15 分钟
> 背景：`M350` 像素策略 v1（127,984 参数，log 头）在 canonical 基线 extent 上 live 像素-only 闭环 strong 10/10（未见 factor 0.78–0.97，final err 0.00827–0.02704）；但训练数据仅 canonical extent。本步测试**跨起始地图视野**泛化：起始视图改为 2 个新 extent（更广/偏移放大），目标仍为相对 canonical 基线的绝对 factor（策略输入仅截图 + target factor；bridge scale 仅评测器）。
> `moves:` M5-V1 主场景：检验 live 像素策略 v1 对不同起始地图视野的泛化（不是只记住 canonical 画面）。
> `expected_delta:` 2 新起始 extent（A 更广 1.5×：extent [114.4533,38.9763,118.4716,41.5244]；B 偏移+0.8°lon、放大 0.8×：extent [116.1909,39.3709,118.3341,40.7298]）×5 target factors（0.78/0.82/0.88/0.92/0.97，绝对 target scale = canonical base 318,059.20 × factor）=10 tasks；每 task：设起始 extent 读初始 scale→≤8 步（截图画布→196×124→模型 log 头→dose 公式→画布中心 focus scroll→评测器 bridge scale 检查 ±3%）→ 终局 `set_extent` 回到 canonical 基线并核对；**strong ≥8/10 成功且 10/10 恢复；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集。
> `stop_rule:` 一次 live 评测 ≤15 分钟；0 训练、0 采集（不保存截图/轨迹）；仅 QGIS pid 7508 画布截屏读取、画布中心聚焦单击 + 滚轮动作、bridge `set_extent`/`canvas`/`close_dialogs`；不点 UI 控件/不输入/不写用户文件；若模态窗/前景阻挡先 click 画布中心聚焦；失败一次记录停止不循环；不重训 Florence。

## 1. 协议
1. 加载 `policy_v1.pt`（M349 定义，eval）；`close_dialogs`；设 canonical 基线 extent CE、读 base_scale（≈318,059.20）；前景检查/click 画布中心聚焦；
2. 起始 extent 列表：A（广角 1.5×）= [114.4533,38.9763,118.4716,41.5244]；B（偏移放大 0.8×）= [116.1909,39.3709,118.3341,40.7298]；5 factors × 每 extent = 10 tasks；
3. 每 task：
   - `set_extent(start_extent)` 等 0.4s 读初始 canvas；记录初始 scale；
   - 循环 ≤8 步：截图画布 [300,123,1956,1241]→196×124→模型 log 头 pred_log→dose=clamp(round((pred_log−ln(factor))/ln(1.00833)),1,15)→画布中心 scroll→等 0.45s→评测器读 boot `canvas.scale` 算 |scale−target|/target（target=base_scale×factor）；≤0.03 即成功停；
   - 终局 `set_extent` 回 canonical 基线 CE、等 0.3s、读回核对（scale rel ≤1e-4、extent diff ≤1e-4）；
   - 记录 steps/初始 scale/final err/restored；
4. 汇总 JSON+判据。

## 2. 判定（锁定）
- **strong**：≥8/10 成功（±3%）且 10/10 恢复到 canonical 基线；
- **partial**：6–7/10 成功且 10/10 恢复；
- **fail**：≤5/10 或任一恢复失败（中止）。

## 3. 边界
- 仅 QGIS 画布缩放、2 新起始 extent、10 tasks；策略输入截图+factor（不使用 bridge）；不保存数据/0 采集；0 训练；不主张其他任务/应用/成本；不宣称主场景达成。
