# M307 结果：三动作事件轮询序列纳入 `Temporal Controller`（正/反向） **4/4 strong**（24/24 步 checked、restored 4/4、trial_seconds 中位 5.17s）

> 日期：2026-12-18　预注册：`M307_PREREG.md`（2 seq×2=4 trials/24 步；4/4 strong、3/4 partial、≤2 fail；restored<4 中止）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **29.3 秒**（计 0.5 训练分钟）；live 脚本 **0.94 分钟（56.4s）**；今日训练预算 **13.9/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408，base_pool 238/dd0；UIA-only M244 池 + M220 策略 + 100ms checked 轮询 cap2s；2 seq×2 trials）

| Trial | 序列 | 步结果 | restored | 完整成功 |
|---|---|---|---|---:|
| 1 | 正向 `[T,T,M,M,U,U]` | 6/6 步 checked：Temporal False→True→False；MapTips True→False→True；Unplaced False→True→False | True | **True** |
| 2 | 正向 | 6/6 步成功 | True | **True** |
| 3 | 反向 `[U,U,M,M,T,T]` | 6/6 步逆序命中 | True | **True** |
| 4 | 反向 | 6/6 步成功 | True | **True** |

- **预注册判定 strong**：4/4 完整成功、24/24 步 checked 命中、restored 4/4、recovery_used 全 False、ping 4/4；按 seq 2/2、2/2；每步 top1 精确对应 action，0 错误点击。
- `trial_seconds`：中位 **5.17s**（均值 5.17；范围 5.13–5.20s）；`step_wait_ms` 24 步中位 **59.49ms**（均值 60.57；min 42.68；max 89.01；cap2s 未触达）。
- final symdiff 全 0；final pd 0.0005–0.1764（trial3/4 0.1697/0.1764 较大残差，但 checked 全部回基线，以 bridge checked 主验证；不主张像素严格归零）；total 56.4s。
- 0 采集、未重训 Florence；无输入/保存/写文件；fresh QGIS 状态恢复基线（Temporal 面板关闭、MapTips True、Unplaced False）。

## 2. 边界

- fresh QGIS pid 10408/base_pool238/dd0；2 sequences（正向/反向三动作含 Temporal）×2；仅 3 actions（Temporal/MapTips/Unplaced），非任意长序列；以 bridge checked 主验证（final pd max 0.1764 已记录，不主张像素严格归零）；trial_seconds 仍含截图/UIA/esc/focus 等成本（非端到端实时性）；单软件/精确可访问名 caveat 仍在；0 采集、未重训 Florence；中断路线仍停止。

## 3. 下一步（`M308`：更新 M5 报告 v1.27 纳入 M307 Temporal 三动作序列 strong 结果）

- 将 M307（4/4 strong、24/24 步 checked、restored 4/4、recovery 0、trial_seconds 中位 5.17s [5.13–5.20]、step_wait 中位 59.49ms、final symdiff 0、final pd 0.0005–0.1764）追加进 `M5_REAL_GUI_REPORT.md`（v1.27；更新 M5-5/三动作+Temporal 泛化/复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M307：Temporal Controller 三动作正/反向事件轮询序列 4/4 strong（24/24 步 checked、restored 4/4、recovery 0、trial_seconds 中位 5.17s、step_wait 59.49ms、final symdiff 0、final pd 0.0005–0.1764）；下一步 M308 更新 M5 报告 |
