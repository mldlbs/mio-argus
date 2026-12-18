# M297 结果：fresh QGIS 事件轮询两步可逆序列 3× 重复 **18/18 strong**；72/72 步 checked、restored 18/18、trial_seconds 中位 **3.85s**

> 日期：2026-12-18　预注册：`M297_PREREG.md`（3 pairs×6=18 trials/72 步；18/18 strong + trial_seconds 中位 <6.5s；partial 18/18 <8.0s 或 17/18；fail ≤16 或 restored<18 或 18/18 ≥8.0s）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **31.4 秒**（计 0.5 训练分钟）；live 脚本 **1.82 分钟（109.3s）**；今日训练预算 **11.2/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408，base_pool 238/dd0；UIA-only M244 池 + M220 策略 + 100ms checked 轮询 cap2s 替代固定 1.0s sleep；3 pairs ×6 trials）

| Pair/Sequence | 重复 | 完整成功 | checked 轨迹 |
|---|---:|---:|---|
| seq1 MapTips→Unplaced | 6 | **6/6** | True→False→True→False |
| seq2 Unplaced→Filter | 6 | **6/6** | False→True→False→True |
| seq3 MapTips→Filter | 6 | **6/6** | True→False→True→False |
| **合计** | **18** | **18/18 strong** | **72/72 步 checked 命中预期** |

- **预注册判定 strong**：18/18 完整成功、restored 18/18、recovery_used 全 False、ping 18/18、final symdiff 全 0；按 seq 6/6 each。
- `trial_seconds`：中位 **3.85s**（均值 3.84；范围 3.70–4.12s）vs M295 4.29s、M291 7.72–7.86s（进一步稳定）；`step_wait_ms` 72 步中位 **61.11ms**（均值 58.56；min 37.70；max 90.61；未触达 cap2s）。
- final pd 0.0003–0.0543（trial1 0.0543，其余 <0.007），final symdiff 全 0；每步 top1 精确，0 错误点击；total 109.3s。
- 0 采集、未重训 Florence；无输入/保存/写文件；fresh QGIS 状态全部恢复基线。

## 2. 边界

- fresh QGIS pid 10408/base_pool238/dd0；同 M289/M295 3 actions/3 pairs `[A,A,B,B]` ×6；每步事件轮询 100ms cap2s；以 bridge checked 为主验证；final pd 最大 0.0543（trial1，其余 <0.007）已记录，不主张像素严格归零；trial_seconds 仍含截图/UIA/esc/focus 等成本（非端到端实时性）；仅 3 actions/单软件/精确可访问名；三动作序列仍不成立（M293 fail 4/6）；0 采集、未重训 Florence；中断路线仍停止。

## 3. 下一步（`M298`：更新 M5 报告 v1.22 纳入 M297 事件轮询 3× 复现 strong 结果）

- 将 M297（18/18 strong、72/72 步 checked、restored 18/18、recovery 0、final symdiff 0、final pd 0.0003–0.0543、trial_seconds 中位 3.85s [3.70–4.12]、step_wait 中位 61.11ms）追加进 `M5_REAL_GUI_REPORT.md`（v1.22；更新 M5-5/事件轮询稳定性/复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M297：M295 事件轮询两步序列 3× 重复 18/18 strong（72/72 步 checked、restored 18/18、recovery 0、final symdiff 0、final pd 0.0003–0.0543、trial_seconds 中位 3.85s [3.70–4.12]、step_wait 61.11ms）；下一步 M298 更新 M5 报告 |
