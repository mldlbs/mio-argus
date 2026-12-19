# M361 预注册（live 评测，0 训练/0 采集）：像素策略 v5 log 头在留出 extent E4 起始视野上 live 像素-only 闭环评测（10 tasks）

> 日期：2026-12-20（今日训练预算 2.0/600 分钟；采集 2/2；本步 **0 训练、0 采集**——live 评测不保存截图）；live ≤15 分钟
> 背景：`M360` 像素策略 v5（canonical 42 + E1–E3 75 + E5–E11 175 =292 真实样本；127,984 参数）离线留出 extent **E4** log MAE 0.0614、log 头 dose hit±2 **0.76**（v4 0.2748/0.16 大幅改善）。本步在 QGIS pid 7508 上以 **E4 起始视野**（center 116.8625,40.5503, base span 1.20 → box [115.2551,39.5311,118.4699,41.5695]，初始 factor≈1.20，全部目标因子 0.78–0.97 均需正向 zoom-in）做 live 像素-only 闭环评测 5 targets×2=10 tasks；策略只输入截图+factor；终局 bridge scale ±3% 验证；每 task 恢复 canonical 基线并核对。
> `moves:` M5-V1 主场景：live 验证像素策略 v5 在**留出新地图视野 E4** 的闭环控制（从离线 hit 0.76 → live 成功率；突破只记住训练视野的问题）。
> `expected_delta:` 起始 extent E4=[115.2551,39.5311,118.4699,41.5695]（初始 scale≈381,671 factor≈1.20）×5 factors 0.78/0.82/0.88/0.92/0.97 ×2 trials =10 tasks；策略仅 `policy_v5.pt` log 头（截图+factor）；≤8 步闭环（±3% 终局）→ 恢复 canonical 10/10；**strong ≥8/10 成功且 10/10 恢复；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集。
> `stop_rule:` 一次 live 评测 ≤15 分钟；0 训练、0 采集（不保存截图/轨迹）；仅 QGIS pid 7508 画布截屏读取、画布中心聚焦单击 + 滚轮、bridge `set_extent`/`canvas`/`close_dialogs`；不点 UI 控件/不输入/不写用户文件；若模态/前景阻挡先 click 画布中心；失败一次记录停止不循环；不重训 Florence。

## 1. 协议
1. 加载 `policy_v5.pt`（M349 网络结构 eval）；`close_dialogs`；设 canonical CE 读 base_scale（≈318,059.20）；focus/click 画布中心；
2. E4 box=[115.2551,39.5311,118.4699,41.5695]；factors [0.78,0.82,0.88,0.92,0.97] 各 2 trials=10 tasks（固定 seed 打散）；
3. 每 task：`set_extent(E4_box)`→等 0.4s 记录 init canvas scale→≤8 步（截图画布→196×124→log 头 pred_log→dose=clamp(round((pred_log−ln(factor))/ln(1.00833)),1,15)→鼠标画布中心 scroll→等 0.45s→评测器 bridge `canvas.scale` 算 |scale−target|/target，≤0.03 即成功停）→`set_extent(CE)` 等 0.3s 读回核对（scale rel≤1e-4、extent diff≤1e-4）；
4. 汇总 JSON + 判据。

## 2. 判定（锁定）
- **strong**：≥8/10 成功且 10/10 恢复 canonical；
- **partial**：6–7/10 成功且 10/10 恢复；
- **fail**：≤5/10 或任一恢复失败（中止）。

## 3. 边界
- 仅 QGIS 画布缩放、单个留出起始 extent E4、10 tasks；策略仅截图+factor；bridge 只作评测器；不保存数据/0 采集；0 训练；不主张其他任务/应用/成本。
