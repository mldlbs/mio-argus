# M354 预注册（live 评测，0 训练/0 采集）：像素策略 v2 log 头在 C/D 偏移+广角起始 extent 上 live 像素-only 复测（10 tasks）

> 日期：2026-12-19（今日训练预算 7.0/600 分钟；采集 2/2；本步 **0 训练、0 采集**）；live ≤15 分钟
> 背景：`M352` v1 在同 C/D 偏移+广角 extents 上 partial 6/10（C 2/5、D 4/5；失败 err 0.0977–0.3878）；`M353` v2 平移+尺度增强后离线 held-out log MAE 0.00828（v1 0.0221）、log 头 hit±2 1.0、代理闭环 6/6。本步 live 用 `policy_v2.pt` 复测同一 C/D extents ×5 targets=10 tasks，检验跨视野泛化是否修复。
> `moves:` M5-V1 主场景：验证像素策略 v2 平移+尺度增强是否修复 v1 跨 extent partial 6/10，向主场景多视野泛化推进。
> `expected_delta:` 起始 extent C=[115.5212,39.1462,119.0038,41.3544]（初始 factor≈1.30）与 D=[114.1882,39.1886,117.5368,41.3120]（≈1.25）×5 targets（0.78/0.82/0.88/0.92/0.97）=10 tasks；策略仅截图+target factor（模型 `policy_v2.pt` log 头）；每 task ≤8 步闭环（±3% 终局）→ 恢复 canonical 并核对；**strong ≥8/10 成功且 10/10 恢复；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集。
> `stop_rule:` 一次 live 评测 ≤15 分钟；0 训练、0 采集（不保存截图/轨迹）；仅 QGIS pid 7508 画布截屏读取、画布中心聚焦单击 + 滚轮动作、bridge `set_extent`/`canvas`/`close_dialogs`；不点 UI 控件/不输入/不写用户文件；若模态/前景阻挡先 click 画布中心；失败一次记录停止不循环；不重训 Florence。

## 1. 协议
1. 加载 `policy_v2.pt`（M349 网络，eval）；`close_dialogs`；设 canonical CE 读 base_scale（≈318,059.20）；focus/click 画布中心；
2. 同 M352：C/D extents × factors 0.78/0.82/0.88/0.92/0.97 =10 tasks；
3. 每 task：`set_extent(start_extent)`→等 0.4s 记录 init scale→循环 ≤8 步（截图画布→196×124→模型 log 头→dose 公式→画布中心 scroll→bridge scale 评测 ±3%）→`set_extent(canonical)` 等 0.3s 核对恢复；
4. 汇总 JSON+判据（与 v1 M352 6/10 直接对比）。

## 2. 判定（锁定）
- **strong**：≥8/10 成功且 10/10 恢复 canonical；
- **partial**：6–7/10 成功且 10/10 恢复；
- **fail**：≤5/10 或任一恢复失败（中止）。

## 3. 边界
- 仅 QGIS 画布缩放、2 个偏移+广角起始 extent、10 tasks；策略仅截图+factor；不保存数据/0 采集；0 训练；不主张其他任务/应用/成本。
