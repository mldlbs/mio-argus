# M378 预注册（Inkscape 像素策略 v3 live 像素-only 闭环评测：392×248 输入、固定 `5` 视口、10 新任务；0 训练/0 采集）

> 日期：2026-12-20（今日训练预算 8.0/600 分钟；采集 6、cap null；本步 **0 训练、0 采集**——live 评测不保存截图）；live ≤15 分钟
> 背景：`M377` 像素策略 v3（392×248 输入、归一化 x/400、285 训练样本、lr 3e-4 余弦 400 epochs）离线 **partial**：留出 x MAE **1.7658** SVG 单位（orig 1.764）、x 头 signed dose exact 0.733 / hit±1 **0.819** / MAE 0.448 键；M371 v1（196×124）live fail 4/10 因 x 偏差/死区/越界。本步用 v3 在干净固定 `5` 视口 + 392×248 观测下做 10 新任务 live 像素-only 闭环评测。
> `moves:` M5-V 主场景多样性（Sprint 2）：验证非地图/非 Electron 应用 Inkscape 的 392×248 像素策略 v3 live 闭环（10 新任务，strong ≥8/10）。
> `expected_delta:` 策略 `policy_inkscape_v3.pt`（M377 verdict partial 允许 live；x_head 输出 pred_norm×400=pred_x）；10 新 tasks（seed 4243；start_x∈[16,196]、target_x=start_x+2k、k∈±{6..30}、target∈[10,210]；排除 M369/M371/M373/M374/M375 全部已有对）；每 task 新临时 SVG；最小化 QGIS；启动 Inkscape；**等待屏内主窗 ≥900×600**；置前 + 点击左侧空白画布 + 按 `5` + 等 0.65s；中心裁剪红域（≥15,000）点击选中 rect（特权 reset）+ 选中校验 Right1+CtrlS（+2）→ Left1+CtrlS 回起点；鼠标移开；≤8 步：截窗 visible→**392×248 RGB** + target_x/400 → 模型 pred_x → `dose=clamp(round((target_x−pred_x)/2),−15,15)` → 方向键 |dose| 次 → Ctrl+S 等 0.9s → 外部解析 SVG `rect@x`（不喂策略）→ |x−target_x|≤2.0 成功停；每 task 仅清理本次 pid；结束恢复 QGIS 并 bridge 核对 canonical；**strong = ≥8/10 成功 且 10/10 起点/选中/清理恢复通过 且无残留 pid 且 QGIS canonical；partial = 6–7/10；fail ≤5/10 或恢复失败**；0 训练/0 采集（不保存截图）。
> `stop_rule:` 一次 live 评测 ≤15 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 临时 SVG 与本次启动 Inkscape pid；评测期间最小化 QGIS 结束恢复并 bridge 核对 canonical；只操作本次 Inkscape 窗口（空白点击、`5`、中心红 rect 点击、方向键、Ctrl+S）；不保存截图、不碰用户文件/配置/网络；失败记录/中止；不重训 Florence。

## 1. 协议
1. 载入 `policy_inkscape_v3.pt`（`PixelPolicyInkscapeV2` 结构，x_norm=400）与 M377 JSON（verdict ∈ learnable/partial，否则退出）；
2. 10 新任务 seed 4243（排除已有 100 对：M369 30 + M371 10 + M373 30 + M374 30 + M375 30 去重）；
3. 每 task：新 SVG → 启动 Inkscape → 等待主窗 ≥900×600 → 置前 → 空白点击 + `5` → 中心裁剪红域点击选中 → 选中校验（Right1/Left1 回起点）→ ≤8 步策略闭环（392×248 截图 + target_x/400 → pred_x → dose 公式 → 方向键 → Ctrl+S → 解析 x）→ 清理；
4. 记录每步 pred_x/action_dose/cls_dose/x_before/x_after/step_err；汇总 verdict。

## 2. 判定（锁定）
- **strong**：≥8/10 成功（终局 |x−target_x|≤2.0 且 ≤8 步）且 10/10 起点/选中/清理恢复通过且无残留 pid 且 QGIS canonical；
- **partial**：6–7/10 成功且恢复通过；
- **fail**：≤5/10 或任一恢复/清理失败。

## 3. 边界
- 单 Inkscape 对象水平位置任务；0 训练/0 采集；不宣称跨应用/成本；不重训 Florence。
