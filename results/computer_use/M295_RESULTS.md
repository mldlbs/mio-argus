# M295 结果：fresh QGIS 两步动作序列 **事件轮询 checked 状态** **6/6 strong**；trial_seconds 中位 **4.29s**（M289 8.22–8.34s），step wait 中位 54.47ms

> 日期：2026-12-18　预注册：`M295_PREREG.md`（3 pairs ×2=6 trials/24 步；strong = 6/6 + trial_seconds 中位 <6.5s；partial = 6/6 + 6.5–<8.0s 或 5/6；fail <5/6/restored<6/6/6/6 且 ≥8.0s）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **32.1 秒**（计 0.5 训练分钟）；live 脚本 **1.08 分钟（64.5s）**；今日训练预算 **10.7/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408，base_pool 238/dd0；UIA-only M244 池 + M220 策略 + bridge checked 事件轮询 100ms cap2s 替代固定 1.0s sleep）

| Pair/Sequence | 重复 | 完整成功 | checked 轨迹 | 每步轮询 wait_ms |
|---|---:|---:|---|---|
| seq1 MapTips→Unplaced | 2 | **2/2** | True→False→True→False | 41.17–93.41ms |
| seq2 Unplaced→Filter | 2 | **2/2** | False→True→False→True | 50.06–67.32ms |
| seq3 MapTips→Filter | 2 | **2/2** | True→False→True→False | 43.31–71.18ms |
| **合计** | **6** | **6/6 strong** | **24/24 步 checked 命中预期** | 中位 **54.47ms**（均值 57.9；min 41.17；max 93.41） |

- **预注册判定 strong**：6/6 完整成功 + restored 6/6 + **trial_seconds 中位 4.29s < 6.5s**；recovery_used 全 False、ping 6/6、final symdiff 全 0、final pd 0.0001–0.0063（6 值：0.0038/0.0007/0.0063/0.0001/0.0016/0.0014）；每步 top1 精确，0 错误点击。
- trial_seconds：4.17–4.33s（均值 4.25s；中位 **4.29s**）vs M289 8.22–8.34s（约 **-48%**）；每步 wait_ms 24 值 41.17–93.41ms（中位 54.47ms），远低于固定 1.0s；total 64.5s（脚本含重训 32.1s）。
- 0 采集、未重训 Florence；无输入/保存/写文件；fresh QGIS 状态全部恢复基线；以 bridge checked 为主验证（final pd 均 <0.007）。

## 2. 边界

- fresh QGIS pid 10408/base_pool238/dd0；同 M289 3 actions/3 pairs `[A,A,B,B]` ×2=6 trials；仅把每步固定 1.0s sleep 换成 100ms checked 轮询 cap2s（未触达 cap）；recovery fallback 未使用；trial_seconds 仍含截图/UIA/esc/focus 等成本（非端到端实时性主张）；仅 3 actions/单软件/精确可访问名；final pd 0.0001–0.0063 小残差记录，不主张像素严格归零；0 采集、未重训 Florence；中断路线仍停止；三动作序列仍不成立（M293 fail 4/6）。

## 3. 下一步（`M296`：更新 M5 报告 v1.21 纳入 M295 事件轮询序列 strong 结果）

- 将 M295（6/6 strong、24/24 步 checked 命中、restored 6/6、recovery 0、trial_seconds 中位 4.29s vs M289 8.22–8.34s、step_wait 中位 54.47ms、final symdiff 0、final pd 0.0001–0.0063）追加进 `M5_REAL_GUI_REPORT.md`（v1.21；更新 M5-5/事件轮询状态控制/复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M295：两步动作序列事件轮询 checked 6/6 strong（24/24 步；restored 6/6、recovery 0、final symdiff 0、final pd 0.0001–0.0063）；trial_seconds 中位 4.29s（M289 8.22–8.34s，约 -48%）、step_wait 中位 54.47ms；下一步 M296 更新 M5 报告 |
