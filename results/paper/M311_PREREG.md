# M311 预注册（blocking-instrument 诊断）：Temporal 面板关闭后像素残差是动画时序还是持续布局残余

> 日期：2026-12-18（今日训练预算 15.0/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 30s 计 0.5 训练分钟；live ≤10 分钟；fresh QGIS pid 10408 running，base_pool 238/dd0）
> 背景：`M309` 3× 重复 Temporal 三动作事件轮询序列 12/12 strong（72/72 步 checked、restored 12/12），但 **trial9 final pd=13.097**（step5 开面板 pd 13.606、step6 关闭后 17.7226），而 checked 已 False、symdiff 0；其他 trial final pd 0.0005–0.1769。本诊断只回答一个问题：**关闭 Temporal 面板后等待 2.0s，像素差是否回落（动画/重绘时序）还是持续存在（布局/状态残余）**。标记为 blocking-instrument：它决定 M5 报告像素恢复 caveat 的准确措辞。
> `moves:` M5 证据澄清：解析 M309 trial9 final pd 13.097 的性质（Temporal 面板关闭动画 vs 持续像素残余），为状态可逆主张的像素 caveat 定性。
> `expected_delta:` 2 次重复开/关 Temporal：记录 base→open→close 后 +0.05/+0.2/+0.5/+1.0/+2.0s 的 pd vs baseline、checked、symdiff；给出判定（animation-timing / persistent-residual）；0 采集。
> `stop_rule:` 一次预注册只读诊断（≤10 分钟）；仅开/关 Temporal Controller 并恢复 checked 基线；不输入/不保存/不写文件；不训练 Florence；若 bridge/UI 失败一次，记录并停止不重试循环；0 采集；预算计入 0.5 训练分钟（M220 确定性重训）。

## 1. 协议（fresh QGIS pid 10408；2 次开/关）
- 确定性 M220 ranker（同 M303–M309，~30s CPU 重训，计 0.5 训练分钟）；
- 每次：esc/focus → baseline checked（Temporal/MapTips/Unplaced）+ baseline 截图 + UIA 控件集合；
- Step open：UIA 池 + `M245.score_click_action("Temporal Controller")` → 100ms 轮询 checked 到 True（cap2s）→ 等 0.5s → open 截图/pd；
- Step close：UIA 池 + `M245.score_click_action("Temporal Controller")` → 100ms 轮询 checked 到 False（cap2s）→ 立即记录 t=0，在 +0.05/+0.2/+0.5/+1.0/+2.0s 截屏计算 pd vs baseline，并在 +2.0s 记录 UIA 控件集合 symdiff 与 checked；
- 最终检查 checked 回基线 + ping。

## 2. 判定（锁定）
- `animation-timing`：关闭 checked=False 后 2.0s 处 pd ≤ 0.05（或较 +0.05s 明显回落 ≥5× 且 ≤0.01），说明残差随重绘消失；
- `persistent-residual`：2.0s 处 pd > 0.05（且无回落），checked 已 False、symdiff 可能 0，说明存在持续像素/布局残余，M5 报告需明确“像素不保证恢复”；
- 其他情况按实际 pd 曲线记录（mixed/uncertain），不夸大结论。

## 3. 边界
- 只诊断 Temporal 面板开/关；不测其他 actions/软件；不改项目数据；0 采集；0 Florence；结果仅用于准确表述 M309 像素 caveat。
