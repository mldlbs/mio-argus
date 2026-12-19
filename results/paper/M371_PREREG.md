# M371 预注册（Sprint 2 Inkscape 像素策略 v1 live 像素-only 闭环评测；待 M369 采集 + M370 训练后执行；本轮仅准备脚本/0 训练/0 采集）

> 日期：2026-12-20 准备（M369 因采集额度 2/2 满延期至 2026-12-21；本步仅写预注册+脚本，**0 训练、0 采集**）
> 背景：M368 锁定 Inkscape 对象水平位置任务与 SVG `rect@x` 外部验证（2.0 单位/键、容差 ±2.0）；M369 采 30 tasks 数据；M370 训练像素策略 v1（截图+目标 x → x 回归）；本步准备 live 像素-only 闭环评测脚本。
> `moves:` M5-V 主场景多样性（Sprint 2）：在非地图/非 Electron 应用 Inkscape 上首次 live 评测像素策略 v1 对象位置闭环控制（截图→预测位置→方向键剂量→SVG 外部验证）。
> `expected_delta:` 10 个**新任务**（seed 4242；start_x∈[16,196]、target_x=start_x+2k、k∈±{6..30} 且 target∈[10,210]、与 M369 manifest 不重叠）；每 task：新临时 SVG `m371_live_task{tid:02d}.svg`（rect x=start_x）核对起点；启动 Inkscape（评测期间最小化 QGIS pid 7508、结束恢复并 bridge 核对 canonical）；最大红连通域点击选中 rect + 鼠标移开；≤8 步：截窗 visible→196×124 RGB + 目标 x/400 送入 `policy_inkscape_v1.pt`（`PixelPolicyInkscapeV1`）→ 预测 x_hat → `dose=clamp(round((target_x−x_hat)/2),−15,15)` → 按方向键 |dose| 次 → Ctrl+S 等 0.9s → 外部解析 SVG `rect@x`（不喂策略）→ |x−target_x|≤2.0 成功停；每 task 清理本次 pid+子进程、核对剩余与起点复写；**strong = ≥8/10 成功 且 10/10 任务起点/清理恢复通过 且无残留 pid 且 QGIS canonical；partial = 6–7/10；fail ≤5/10 或恢复/清理失败**；策略仅输入像素截图+数值目标；评测器读 SVG 只用于判定/停止；0 训练/0 采集（不保存截图）；live ≤20 分钟。
> `stop_rule:` 本步仅准备/编译脚本并验证缺检查点或 M370 fail 时退出不启动 GUI；正式执行时一次 live 评测 ≤20 分钟，0 训练/0 采集；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 临时 SVG 与本次启动 Inkscape pid；评测期间最小化 QGIS 并在结束恢复、bridge 核对 canonical；不保存截图、不点其他 UI、不碰用户文件/配置/网络；记录实际；不重训 Florence。

## 1. 协议
- 策略检查点：`artifacts/computer_use/m5v/sprint2_inkscape_arrow/policy_inkscape_v1.pt`；须存在且 M370 结果 verdict ∈ {learnable, partial}，否则脚本报错退出（0 GUI 动作）；
- 任务：10 新 (start_x,target_x) 对（seed 4242，规则同上，排除与 M369 30 对重复）；
- 循环：初始点击选中 rect 为特权 reset（像素定位），策略每步仅收到当前 196×124 截图 + target_x/400；回归剂量公式；方向键执行；Ctrl+S 后解析 SVG 仅作评测；≤8 步；成功后停；
- 恢复：每 task 新副本起点校验 + 仅清理本次 pid；整场恢复 QGIS。

## 2. 判定（锁定）
- **strong**：≥8/10 成功（终局 |x−target_x|≤2.0 且 ≤8 步）且 10/10 起点/清理恢复通过且无残留 pid 且 QGIS canonical；
- **partial**：6–7/10 成功且恢复通过；
- **fail**：≤5/10 或任一恢复/清理失败。

## 3. 边界
- 本步仅脚本准备（不运行）；0 训练/0 采集；不宣称 live 成功；不重训 Florence。
