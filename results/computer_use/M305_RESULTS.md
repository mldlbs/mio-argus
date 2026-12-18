# M305 结果：三动作事件轮询正/反向序列 3× 重复 **12/12 strong**（72/72 步 checked、restored 12/12、trial_seconds 中位 5.66s）

> 日期：2026-12-18　预注册：`M305_PREREG.md`（2 seq×6=12 trials/72 步；12/12 strong、11/12 partial、≤10 fail；restored<12 中止）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **33.8 秒**（计 0.6 训练分钟）；live 脚本 **1.81 分钟（108.7s）**；今日训练预算 **13.4/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408，base_pool 238/dd0；UIA-only M244 池 + M220 策略 + 100ms checked 轮询 cap2s；2 序×6 trials）

| Sequence | 重复 | 完整成功 | 步数/checked 轨迹 |
|---|---:|---:|---|
| 正向 MapTips→Unplaced→Filter `[M,M,U,U,F,F]` | 6 | **6/6** | 6/6 步/ trial（MapTips True→False→True→False；Unplaced False→True→False；Filter False→True→False） |
| 反向 Filter→Unplaced→MapTips `[F,F,U,U,M,M]` | 6 | **6/6** | 6/6 步/ trial（逆序轨迹命中） |
| **合计** | **12** | **12/12 strong** | **72/72 步 checked 命中预期** |

- **预注册判定 strong**：12/12 完整成功、restored 12/12、recovery_used 全 False、ping 12/12；按 seq 6/6 each；每步 top1 精确，0 错误点击。
- `trial_seconds`：中位 **5.66s**（均值 5.67；范围 5.60–5.77s，vs M303 6.03s 稳定/略快）；`step_wait_ms` 72 步中位 **62.26ms**（均值 63.23；min 39.56；max 92.80；cap2s 未触达）。
- final symdiff {0,1}（部分 trial 1）、final pd 0.0001–0.0428（trial7 0.0428，其余 <0.004）；以 bridge checked 为主验证，像素残差记录；total 108.7s。
- 0 采集、未重训 Florence；无输入/保存/写文件；fresh QGIS 状态恢复基线。

## 2. 边界

- fresh QGIS pid 10408/base_pool238/dd0；2 序列（正向/反向三动作）×6；仅 3 actions（MapTips/Unplaced/Filter），非任意长/任意顺序序列；以 bridge checked 主验证（final pd max 0.0428、symdiff 1 已记录，不主张像素严格归零）；trial_seconds 仍含截图/UIA/esc/focus 等成本（非端到端实时性）；单软件/精确可访问名 caveat 仍在；0 采集、未重训 Florence；中断路线仍停止。

## 3. 下一步（`M306`：更新 M5 报告 v1.26 纳入 M305 3× 复现 strong 结果）

- 将 M305（12/12 strong、72/72 步 checked、restored 12/12、recovery 0、trial_seconds 中位 5.66s [5.60–5.77]、step_wait 中位 62.26ms、final pd 0.0001–0.0428、symdiff {0,1}）追加进 `M5_REAL_GUI_REPORT.md`（v1.26；更新 M5-5/三动作序列稳定性/复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M305：三动作事件轮询正/反向序列 3× 重复 12/12 strong（72/72 步 checked、restored 12/12、recovery 0、trial_seconds 中位 5.66s [5.60–5.77]、step_wait 62.26ms、final pd 0.0001–0.0428、symdiff 0/1）；下一步 M306 更新 M5 报告 |
