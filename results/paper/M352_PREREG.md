# M352 预注册（live 评测，0 训练/0 采集）：像素策略 v1 在可正向到达的偏移+广角起始 extent 上的跨视野泛化（10 tasks）

> 日期：2026-12-19（今日训练预算 6.0/600 分钟；采集 2/2；本步 **0 训练、0 采集**）；live ≤15 分钟
> 背景：`M351` 跨 extent fail 5/10：A 广角 1.5× 5/5 成功；B 偏移放大 0.8× 0/5（其中 4/5 因目标 factor 0.82–0.97 需负向滚轮而动作空间仅正向 scroll，属设计缺陷；可达 t6 暴露真实 OOD）。本步修正任务设计：选 2 个**初始 factor >0.97** 的偏移+广角起始 extent（所有目标 0.78–0.97 都只需正向 scroll zoom-in），公平测试平移/不同地图视野下的像素策略泛化。
> `moves:` M5-V1 主场景：公平测试像素策略 v1 在偏移+广角起始视野的跨 extent 泛化（分离设计缺陷与真实 OOD）。
> `expected_delta:` 起始 extent C（中心 +0.8°lon、广角 1.3×）：[115.5212,39.1462,119.0038,41.3544]（初始 scale≈413,477，factor≈1.3）；D（中心 −0.6°lon、广角 1.25×）：[114.1882,39.1886,117.5368,41.3120]（factor≈1.25）；每 extent ×5 targets（0.78/0.82/0.88/0.92/0.97）=10 tasks；每 task 设起始 extent→≤8 步像素-only 闭环（截图→196×124→log 头→dose→画布中心 scroll→bridge scale 评测器 ±3%）→恢复 canonical 基线并核对；**strong ≥8/10 成功且 10/10 恢复；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集。
> `stop_rule:` 一次 live 评测 ≤15 分钟；0 训练、0 采集（不保存截图/轨迹）；仅 QGIS pid 7508 画布截屏读取、画布中心聚焦单击 + 滚轮动作、bridge `set_extent`/`canvas`/`close_dialogs`；不点 UI 控件/不输入/不写用户文件；若模态/前景阻挡先 click 画布中心；失败一次记录停止不循环；不重训 Florence。

## 1. 协议
1. 加载 `policy_v1.pt`（M349 网络，eval）；`close_dialogs`；设 canonical CE 读 base_scale（≈318,059.20）；focus/click 画布中心；
2. 起始 extents：C=[115.5212,39.1462,119.0038,41.3544]；D=[114.1882,39.1886,117.5368,41.3120]；factors 0.78/0.82/0.88/0.92/0.97；每 extent×5=10 tasks（按 extent 分组顺序或固定顺序）；
3. 每 task：`set_extent(start_extent)` 等 0.4s 读初始 canvas（记录 init scale）→ 循环 ≤8 步（同 M351 像素-only 闭环，target=base_scale×factor，±3%）→ `set_extent(canonical)` 等 0.3s 读回核对（scale rel≤1e-4、extent diff≤1e-4）→ 记录；
4. 汇总 JSON+判据。

## 2. 判定（锁定）
- **strong**：≥8/10 成功且 10/10 恢复 canonical；
- **partial**：6–7/10 成功且 10/10 恢复；
- **fail**：≤5/10 或任一恢复失败（中止）。

## 3. 边界
- 仅 QGIS 画布缩放、2 个偏移+广角起始 extent、10 tasks；策略仅截图+factor；不保存数据/0 采集；0 训练；不主张其他任务/应用/成本。
