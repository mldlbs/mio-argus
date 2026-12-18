# M303 结果：三动作正/反向序列改事件轮询 checked 后 **6/6 strong**（36/36 步、restored 6/6、trial_seconds 中位 6.03s）

> 日期：2026-12-18　预注册：`M303_PREREG.md`（2 seq×3=6 trials/36 步；6/6 strong、5/6 partial、≤4 fail；restored<6 中止）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **37.4 秒**（计 0.6 训练分钟）；live 脚本 **1.36 分钟（81.3s）**；今日训练预算 **12.8/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408，base_pool 238/dd0；UIA-only M244 池 + M220 策略 + 100ms checked 轮询 cap2s；2 seq×3 trials）

| Trial | 序列 | 步结果 | restored | 完整成功 |
|---|---|---|---|---:|
| 1 | 正向 MapTips→MapTips→Unplaced→Unplaced→Filter→Filter | 6/6 步 checked 命中（MapTips True→False→True→False；Unplaced False→True→False；Filter False→True→False） | True | **True** |
| 2 | 正向 | 6/6 步成功 | True | **True** |
| 3 | 正向 | 6/6 步成功 | True | **True** |
| 4 | 反向 Filter→Filter→Unplaced→Unplaced→MapTips→MapTips | 6/6 步成功其 checked 逆序命中 | True | **True** |
| 5 | 反向 | 6/6 步成功 | True | **True** |
| 6 | 反向 | 6/6 步成功 | True | **True** |

- **预注册判定 strong**：6/6 完整成功、36/36 步 checked 命中、restored 6/6、recovery_used 全 False、ping 6/6；按 seq 3/3、3/3；0 错误点击；每步 top1 精确。
- `trial_seconds` 中位 **6.03s**（均值 6.00；范围 5.87–6.07）；step_wait_ms 36 步中位 **60.73ms**（均值 61.54；min 42.63；max 96.68；cap2s 未触达）。
- final symdiff {0,1}、final pd 0.0016–0.0437（trial4 对称 diff 1；六值 0.0042/0.0017/0.0021/0.0437/0.0016/0.0016）；以 bridge checked 为状态主验证，像素残差记录；total 81.3s。
- 与 M293 固定 1.0s 版本 fail 4/6（正向 trial2/3 Step1 MapTips clicked 但 checked 未变）对比：**事件轮询（cap2s）后正向 3/3、反向 3/3 全部通过**，支持 M293 失败与固定等待/时序有关；M293 记录保留为历史负结果。
- 0 采集、未重训 Florence；无输入/保存/写文件；fresh QGIS 状态恢复基线。

## 2. 边界

- fresh QGIS pid 10408/base_pool238/dd0；2 序列（正向/反向三动作 `[A,A,B,B,C,C]`）×3；仅 3 actions（MapTips/Unplaced/Filter），非任意顺序；以 bridge checked 主验证（final pd max 0.0437、symdiff 1 已记录，不主张像素严格归零）；trial_seconds 仍含截图/UIA/esc/focus 等成本（非端到端实时性）；单软件/精确可访问名 caveat 仍在；0 采集、未重训 Florence；中断路线仍停止。

## 3. 下一步（`M304`：更新 M5 报告 v1.25 纳入 M303 三动作事件轮询 strong 结果）

- 将 M303（6/6 strong、36/36 步 checked、restored 6/6、recovery 0、trial_seconds 中位 6.03s [5.87–6.07]、step_wait 中位 60.73ms、final pd 0.0016–0.0437、symdiff {0,1}；对比 M293 fail 4/6 → 事件轮询后正向/反向均 3/3）追加进 `M5_REAL_GUI_REPORT.md`（v1.25；更新 M5-5/边界 item9/复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M303：三动作正/反向序列改事件轮询 checked 后 6/6 strong（36/36 步、restored 6/6、recovery 0、trial_seconds 中位 6.03s、step_wait 60.73ms、final pd 0.0016–0.0437、symdiff 0/1）；对比 M293 fail 4/6，事件轮询修复顺序攻击时序问题；下一步 M304 更新 M5 报告 |
