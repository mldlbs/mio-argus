# M356 预注册（live 评测，0 训练/0 采集）：像素策略 v3 log 头在 C/D 偏移+广角起始 extent 上 live 复测（10 tasks）

> 日期：2026-12-19（今日训练预算 8.0/600 分钟；采集 2/2；本步 **0 训练、0 采集**）；live ≤15 分钟
> 背景：`M354` v2 在 C/D extents live fail 5/10（C 3/5、D 2/5），根因=训练 log-scale 范围未覆盖 C/D 初始 log 0.223–0.262；`M355` v3 扩展 zoom-out 增广 k∈[0.68,1.15] + 平移离线训练，但 canonical held-out 回归（log MAE 0.0395、proxy 0/6）。本步在真实 C/D 上 live 复测 v3（10 tasks），验证广角尺度覆盖是否改善外推（与 v1 6/10、v2 5/10 对比）；若仍 fail 则停止合成增广路线，次日采集额度重置后采真实多 extent 数据。
> `moves:` M5-V1 主场景：检验 v3 扩展尺度增广能否修复 C/D 初始 factor 1.25–1.30 的 scale-range OOD（v2 5/10）。
> `expected_delta:` C/D 偏移+广角起始 extents ×5 targets（0.78/0.82/0.88/0.92/0.97）=10 tasks；策略仅 `policy_v3.pt` log 头（截图+factor）；≤8 步像素-only 闭环（±3% 终局 bridge 验证）→ 恢复 canonical 10/10；**strong ≥8/10 成功且 10/10 恢复；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集。
> `stop_rule:` 一次 live 评测 ≤15 分钟；0 训练、0 采集（不保存截图/轨迹）；仅 QGIS pid 7508 画布截屏读取、聚焦单击 + 滚轮、bridge `set_extent`/`canvas`/`close_dialogs`；不点 UI 控件/不输入/不写用户文件；失败一次记录停止不循环；若 fail 不再第三次合成增广配置，转次日真实多 extent 采集计划；不重训 Florence。

## 1. 协议（同 M354，模型换 `policy_v3.pt`）
1. 加载 `policy_v3.pt`（M349 网络 eval）；`close_dialogs`；设 canonical 基线读 base_scale；focus/click 画布中心；
2. C=[115.5212,39.1462,119.0038,41.3544]、D=[114.1882,39.1886,117.5368,41.3120] × factors 0.78/0.82/0.88/0.92/0.97 =10 tasks；
3. 每 task：设起始 extent→读 init scale→≤8 步（截图→196×124→log 头→dose 公式→画布中心 scroll→bridge scale ±3%）→恢复 canonical 核对；
4. 汇总 JSON + 判据（对比 v1 6/10、v2 5/10）。

## 2. 判定（锁定）
- **strong**：≥8/10 成功且 10/10 恢复 canonical；
- **partial**：6–7/10 成功且 10/10 恢复；
- **fail**：≤5/10 或任一恢复失败（中止）。

## 3. 边界
- 仅 QGIS 画布缩放、2 个偏移+广角起始 extent、10 tasks；策略仅截图+factor；0 训练/0 采集；不主张其他任务/应用/成本。
