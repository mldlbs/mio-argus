# M301 结果：`Temporal Controller` 事件轮询两步序列 3× 重复 **12/12 strong**（48/48 步 checked、restored 12/12、trial_seconds 中位 3.92s）

> 日期：2026-12-18　预注册：`M301_PREREG.md`（2 pairs×6=12 trials/48 步；12/12 strong、11/12 partial、≤10 fail；restored<12 中止）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **28.2 秒**（计 0.5 训练分钟）；live 脚本 **1.40 分钟（83.9s）**；今日训练预算 **12.2/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408，base_pool 238/dd0；UIA-only M244 池 + M220 策略 + 100ms checked 轮询 cap2s；2 pairs×6 trials）

| Pair/Sequence | 重复 | 完整成功 | checked 轨迹 |
|---|---:|---:|---|
| Temporal→MapTips `[T,T,M,M]` | 6 | **6/6** | T False→True→False；M True→False→True |
| Temporal→Unplaced `[T,T,U,U]` | 6 | **6/6** | T False→True→False；U False→True→False |
| **合计** | **12** | **12/12 strong** | **48/48 步 checked 命中预期** |

- **预注册判定 strong**：12/12 完整成功、restored 12/12、recovery_used 全 False、ping 12/12；按 pair 6/6 each；每步 top1 精确命中对应 action（含 Temporal Controller 面板打开/关闭与 MapTips/Unplaced 翻转恢复）；0 错误点击。
- `trial_seconds`：中位 **3.92s**（均值 3.92；范围 3.83–3.97s，vs M299 3.94s 稳定）；`step_wait_ms` 48 步中位 **61.81ms**（均值 61.13；min 36.80；max 104.98；cap2s 未触达）。
- final symdiff {0,1}（temporal trial 可能 1）、final pd 0.0005–0.0906（trial1 0.0906、trial7 0.0441，其余 <0.002）；以 bridge checked 为状态主验证，像素残差记录；total 83.9s。
- 0 采集、未重训 Florence；无输入/保存/写文件；fresh QGIS 状态恢复基线（Temporal 面板关闭、MapTips True、Unplaced False）。

## 2. 边界

- fresh QGIS pid 10408/base_pool238/dd0；2 pairs（Temporal→MapTips、Temporal→Unplaced）×6；仅 3 actions，非任意组合；以 bridge checked 为主验证（final pd max 0.0906、symdiff 1 已记录，不主张像素严格归零）；trial_seconds 仍含截图/UIA/esc/focus 等成本（非端到端实时性）；单软件/精确可访问名 caveat 仍在；三动作序列仍未成立（M293 fail 4/6）；0 采集、未重训 Florence；中断路线仍停止。

## 3. 下一步（`M302`：更新 M5 报告 v1.24 纳入 M301 3× 复现 strong 结果）

- 将 M301（12/12 strong、48/48 步 checked、restored 12/12、recovery 0、trial_seconds 中位 3.92s [3.83–3.97]、step_wait 中位 61.81ms、final pd 0.0005–0.0906、symdiff {0,1}）追加进 `M5_REAL_GUI_REPORT.md`（v1.24；更新 M5-5/Temporal 稳定性/复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M301：Temporal Controller 事件轮询两步序列 3× 重复 12/12 strong（48/48 步 checked、restored 12/12、recovery 0、trial_seconds 中位 3.92s、step_wait 61.81ms、final pd 0.0005–0.0906、symdiff 0/1）；下一步 M302 更新 M5 报告 |
