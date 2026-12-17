# M273 结果：事件驱动等待（轮询替代固定 2.5s/1.0s sleep）5/5 strong；任务墙钟中位 **10.1s → 7.32s**

> 日期：2026-12-18　预注册：`M273_PREREG.md`（5 tasks；5/5 + task_seconds 中位 <9.0s = strong；9.0–10.1s partial；≥10.1s fail）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **38.5 秒**（计 0.6 训练分钟）；live 脚本 **1.47 分钟**；今日训练预算 **2.9/600 分钟**、采集 **0/2**。

---

## 1. 结果（同 M264 5 个安全任务；QGIS 3.44.15 pid 30708；step2 点击菜单项后每 100ms 轮询 visible_windows 直到新窗（cap 4s）；step3 点击 `取消` 后每 100ms 轮询直到 dialog_h 消失（cap 2s））

| 指标 | M273 事件轮询 | M264 固定等待（对照） |
|---|---:|---:|
| 完整 3 步成功 / 恢复 | **5/5 / 5/5** | 5/5 / 5/5 |
| 覆盖（参考观测不计 active） | **15/15 top1 & target** | 15/15 |
| fallback / helper / still 残留 | **0 / 0 / 0** | 0 / 0 / 0 |
| **`task_seconds` 中位（端到端任务墙钟，含等待/参考/清理）** | **7.32 s**（均值 7.13；p25–p75 6.81–7.36；min–max 6.70–7.46） | ~10.1–10.4 s |
| `settle_wait_s`（对话框出现轮询） | 中位 **0.61 s**（3 任务 0.61；2 任务 0.0；cap 4s 未触达） | 固定 2.5 s |
| `close_wait_s`（关闭轮询） | **0.0 s** 全部（5/5；cap 2s 未触达） | 固定 1.0 s |
| 活跃步中位（诊断，obs+score） | 26.78 ms（obs 25.15 + score 1.14；按步骤 21.37/35.25/30.65） | 25.25 ms |
| 活跃步比值（诊断） | 95.50× vs screenshot-only；3,134.9× vs teacher | 101.29× / 3,324.9× |

- **预注册判定 strong**：5/5 完整成功 + 恢复 5/5 + task_seconds 中位 **7.32s < 9.0s**；0 错误点击、0 fallback/helper/still 残留；每任务 task_seconds：7.46 / 7.36 / 6.70 / 7.32 / 6.81 s。
- 固定等待替换效果：2.5s settle + 1.0s close（3.5s）→ 实际轮询等待中位合计 0.61s（部分任务首轮即检测到窗口/关闭为 0.0s），**任务墙钟下降约 28%**；但端到端仍 ~7.3s，主要剩余固定成本为菜单展开 0.75s、参考观测（不计 active 但计入 task_seconds 时间）、esc_fast cleanup 等，未动。
- 口径说明：`task_seconds` 是完整任务墙钟（不含模型重训），含 0.75s 菜单等待、参考观测、cleanup 等；active_ms 仅诊断；end-to-end 仍远非实时，不宣称 Skydive 式连续视频实时性。

## 2. 边界

- 同 M264 5 个 QGIS 安全任务单次运行；只把 step2 settle/step3 close 从固定 sleep 改为 100ms 事件轮询（cap 4s/2s，均未超时）；菜单展开 0.75s 与 cleanup 未优化；活跃步中位 26.78ms 为诊断（95.5× vs screenshot-only，1/100 未稳定复现的系列结论不变）；参考观测计入 task 墙钟但不计 active；输入不对称/单软件/精确可访问名 caveat 仍在；0 采集、未重训 Florence。

## 3. 下一步（`M274`：更新 M5 报告 v1.10 纳入 M273 事件等待墙钟结果）

- 将 M273（5/5 strong、task_seconds 中位 10.1→7.32s、settle_wait 0.61s、close_wait 0.0s、active 26.78ms 95.5× 诊断、覆盖 15/15、0 fallback/helper）追加进 `M5_REAL_GUI_REPORT.md`（v1.10；新增 M5-13 或扩展 M5-11，事件驱动等待与端到端墙钟口径/边界/复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；保持全部 caveats；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M273：事件轮询替代固定 2.5s/1.0s 等待 → 5/5 strong、恢复 5/5、覆盖 15/15、0 fallback/helper；task_seconds 中位 7.32s（min 6.70 max 7.46，vs M264 ~10.1–10.4s）；settle_wait 中位 0.61s/close_wait 0.0s；active 26.78ms 诊断 95.5× vs screenshot-only；下一步 M274 更新 M5 报告 |
