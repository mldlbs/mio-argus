# M317 预注册（blocking-instrument 只读诊断）：定位 M313/M315 序列后小像素残差的屏幕区域来源

> 日期：2026-12-19（今日训练预算 1.0/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 30s 计 0.5 训练分钟；live ≤10 分钟；fresh QGIS pid 10408 running，base_pool 238/dd0）
> 背景：M313（0.7s settle）与 M315（2.0s settle）Temporal 三动作序列都 4/4 步/restored 且 final symdiff 0，但 final pd（全屏平均绝对差）0.05–0.28，2/4 >0.05，来源未定位。本诊断在单次正向序列 `[T,T,M,M,U,U]` 之后，0.7s settle 截屏，计算 **逐像素最大通道差的分布**：非零像素数、阈值计数（>5/>10/>25）、bbox、加权差的质心与三动作 UIA 矩形内占比，判断小残差集中于控件/面板区域还是分散全屏（如画布/渲染缓存）。
> `moves:` M5 证据澄清：定位 M313/M315 小像素残差到屏幕区域（控件/工具栏 vs 画布/全屏），补齐像素 caveat 的来源边界。
> `expected_delta:` 单次正向序列诊断 JSON/MD：全屏 mean abs diff、逐像素 max-channel 差 >5/>10/>25 计数、bbox、质心、三动作 UIA 矩形内加权差占比；判定 localized（≥80% 加权差在动作控件矩形内）/ dispersed（<50%）/ mixed；0 采集。
> `stop_rule:` 一次预注册只读诊断（≤10 分钟）；仅翻转/恢复 Temporal/MapTips/Unplaced 并回基线；不输入/不保存/不写文件；bridge/UI 失败一次记录并停止；不重训 Florence；0 采集（M220 确定性重训计 0.5 训练分钟）。

## 1. 协议（fresh QGIS pid 10408；1 次正向三动作序列）
- 确定性 M220 ranker（~30s CPU 重训，计 0.5 训练分钟）；
- esc/focus → baseline checked + baseline 全屏截图 + 三动作 `M245.read_action` rect；
- 6 步正向 `[T,T,M,M,U,U]`：每步 `M245.score_click_action` → 100ms 轮询 checked cap2s；
- settle 0.7s → final 截图 + final checked/UIA；
- 像素分析（float32 RGB）：`mean_abs = |final-base|.mean()`（即 M244.pix_diff 口径）；`d = |final-base|.max(axis=2)`；count(d>5/10/25)、阈值 bbox、加权质心、三动作 rect 并集内 `sum(d)` 占比（rect 外按全屏总量）；记录 top-5 差异行/列。

## 2. 判定（锁定）
- `localized-to-controls`：三动作 UIA rect 并集内加权差占比 ≥0.80；
- `dispersed`：占比 <0.50 或 d>10 像素 bbox 面积 >50% 屏幕；
- `mixed`：其他；同时报告实际数值，不夸大。

## 3. 边界
- 仅单次正向序列、fresh QGIS pid 10408；只诊断残差位置，不验证修复；0 采集；不重训 Florence。
