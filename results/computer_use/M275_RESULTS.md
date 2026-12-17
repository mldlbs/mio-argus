# M275 结果：4 新任务组合 **本地化关闭发现 `{取消,关闭}` + 事件驱动等待** **4/4 strong**；任务墙钟中位 **6.70s**（M271 10.12–10.23s）

> 日期：2026-12-18　预注册：`M275_PREREG.md`（4 新任务；4/4 + task_seconds 中位 <9.0s = strong；9.0–10.1s partial；≥10.1s fail）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **37.8 秒**（计 0.6 训练分钟）；live 脚本 **1.32 分钟**；今日训练预算 **3.5/600 分钟**、采集 **0/2**。

---

## 1. 结果（4 新任务；QGIS 3.44.15 pid 30708；step1/2 无 bridge UIA MenuItem-only；step3 Button-only 发现 `{取消,关闭}` 优先取消；step2/3 事件轮询 100ms cap4s/2s）

| 新任务 | 发现的关闭按钮 → 选中 | settle_wait | close_wait | task_seconds | 恢复 | 完整成功 |
|---|---|---:|---:|---:|---|---:|
| Project→`Snapping Options…` | `['关闭']` → `关闭` | 0.20s | 0.0s | **6.95s** | ✅ | **True** |
| Settings→`Keyboard Shortcuts…` | `['关闭','关闭']` → `关闭` | 0.0s | 0.0s | **6.65s** | ✅ | **True** |
| Processing→`History…` | `['关闭','关闭']` → `关闭` | 0.0s | 0.0s | **6.67s** | ✅ | **True** |
| Layer→`Embed Layers and Groups…` | `['关闭','取消']` → `取消`（优先） | 0.0s | 0.0s | **6.72s** | ✅ | **True** |

- **预注册判定 strong**：4/4 完整成功 + 恢复 4/4 + task_seconds 中位 **6.70s < 9.0s**；0 fallback、0 错误点击、helper 空、still_before/after 空、覆盖参考 **12/12 top1 & target**。
- `task_seconds`：中位 **6.70s**（均值 6.75；p25–p75 6.67–6.78；min–max 6.65–6.95）；对照 M271 10.12–10.23s（约 -34%）。`settle_wait_s` 中位 0.0s（均值 0.05，max 0.2s）；`close_wait_s` 全 0.0s。
- 诊断：12 步活跃中位 **19.87ms**（obs 19.09 + score 0.94；按步骤 19.68/36.25/14.73）= 128.71× vs screenshot-only、4,225.1× vs teacher；**仅诊断，不作为本次判定/稳定 1/100 主张**（M264–M268 系列 1/100 未稳定复现维持）。
- `task_seconds` 仍含菜单展开 0.75s、参考观测、esc_fast cleanup 等固定成本；非端到端实时性主张。

## 2. 边界

- 4 个新 QGIS 安全任务单次运行（n=4/12 步）；只组合 M271 本地化关闭发现与 M273 事件轮询，不改变观测/策略/训练；排除了外部网络瞬态 `Fetching repositories`（Plugins）；活跃步 19.87ms 为单次诊断值，不与 task_seconds 混用、不宣称端到端实时/Skydive 式连续视频；输入不对称/单软件 caveat 仍在；0 采集、未重训 Florence。

## 3. 下一步（`M276`：更新 M5 报告 v1.11 纳入 M275 组合泛化结果）

- 将 M275（4 新任务 + 本地化关闭 + 事件等待：4/4 strong、task_seconds 中位 6.70s vs M271 10.12–10.23s、settle 0.0s/close 0.0s、覆盖 12/12、0 fallback/helper；活跃 19.87ms 仅诊断）追加进 `M5_REAL_GUI_REPORT.md`（v1.11；扩展 M5-13 或加注，复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；保持全部 caveats；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M275：4 新任务组合本地化关闭发现 {取消,关闭} + 事件等待 → 4/4 strong、恢复 4/4、覆盖 12/12、0 fallback/helper；task_seconds 中位 6.70s（min 6.65 max 6.95；vs M271 10.12–10.23s）；settle_wait 0.0s/close_wait 0.0s；active 19.87ms 仅诊断；下一步 M276 更新 M5 报告 |
