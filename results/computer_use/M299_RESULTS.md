# M299 结果：`Temporal Controller` 事件轮询两步可逆序列 **6/6 strong**（2 pairs×3，24/24 步 checked、restored 6/6、trial_seconds 中位 3.94s）

> 日期：2026-12-18　预注册：`M299_PREREG.md`（2 pairs×3=6 trials/24 步；6/6 strong、5/6 partial、≤4 fail；restored<6 中止）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **28.5 秒**（计 0.5 训练分钟）；live 脚本 **1.02 分钟（61.1s）**；今日训练预算 **11.7/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408，base_pool 238/dd0；UIA-only M244 池 + M220 策略 + 100ms checked 轮询 cap2s）

| Pair/Sequence | 重复 | 完整成功 | checked 轨迹 | trial_seconds |
|---|---:|---:|---|---|
| Temporal→MapTips `[T,T,M,M]` | 3 | **3/3** | Temporal False→True→False；MapTips True→False→True | 3.79 / 3.94 / 3.88 |
| Temporal→Unplaced `[T,T,U,U]` | 3 | **3/3** | Temporal False→True→False；Unplaced False→True→False | 3.94 / 3.95 / 3.94 |
| **合计** | **6** | **6/6 strong** | **24/24 步 checked 命中预期** | 中位 **3.94s**（均值 3.91；3.79–3.95） |

- **预注册判定 strong**：6/6 完整成功、restored 6/6、recovery_used 全 False、ping 6/6；每 pair 3/3；每步 top1 精确命中对应 action（含 `Temporal Controller` 面板打开/关闭与 MapTips/Unplaced 状态翻转恢复）；0 错误点击、无残留。
- `step_wait_ms` 24 步中位 **60.18ms**（均值 57.97；min 36.70；max 79.17；cap2s 未触达）；`trial_seconds` 3.79–3.95s；final symdiff {0,1}（trial4 sym=1），final pd 0.0908/0.0019/0.0024/0.0464/0.0020/0.0014（小残差记录，以 checked 为主验证）；total 61.1s。
- 0 采集、未重训 Florence；无输入/保存/写文件；fresh QGIS 状态恢复基线（Temporal 面板关闭、MapTips 回 True、Unplaced 回 False）。

## 2. 边界

- fresh QGIS pid 10408/base_pool238/dd0；2 pairs（Temporal→MapTips、Temporal→Unplaced）×3；仅 3 actions（Temporal/MapTips/Unplaced），非任意组合；以 bridge checked 为主验证（final pd max 0.0908、symdiff 1 已记录，不主张像素严格归零）；trial_seconds 仍含截图/UIA/esc/focus 等成本（非端到端实时性）；单软件/精确可访问名 caveat 仍在；三动作序列仍不成立（M293 fail 4/6）；0 采集、未重训 Florence；中断路线仍停止。

## 3. 下一步（`M300`：更新 M5 报告 v1.23 纳入 M299 Temporal Controller 序列 strong 结果）

- 将 M299（2 pairs×3=6/6 strong、24/24 步 checked、restored 6/6、recovery 0、trial_seconds 中位 3.94s、step_wait 中位 60.18ms、final pd 0.0014–0.0908、symdiff {0,1}）追加进 `M5_REAL_GUI_REPORT.md`（v1.23；扩展 M5-5/动作泛化与复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M299：Temporal Controller 事件轮询两步序列 2 pairs×3=6/6 strong（24/24 步 checked、restored 6/6、recovery 0、trial_seconds 中位 3.94s、step_wait 60.18ms、final pd 0.0014–0.0908、symdiff 0/1）；下一步 M300 更新 M5 报告 |
