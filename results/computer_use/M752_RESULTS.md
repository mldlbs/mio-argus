# M752 结果：最小 6 模型路由 v13 环境稳健性重试 **partial（22/23 目标达标；infer_median 1.08s ≤1.3 保持（2.7× 快于 M749 2.95s）；严格 64/69；operational 64/69；restored 67/69（仅差 1 次达 68 判据）；guard 0；nonown 0；1651.8s≈27.5min，0 训练/0 采集）**——环境稳健性三项修正全部生效（`window_not_found=0`、`window_not_foreground=0`、`base_stability_tries` 全部 1、`foreground_tries` 全部 1、errors []，无向日葵通知浮窗事件）；所有 22 个非 Sumatra 打印目标仍达标（唯一未达标 SumatraPDF 打印 0/3 严格边界、restored 3/3）：VLC 7/7 21/21、Writer 4/4 11/12（直接导出为 PDF 2/3：t1/t3 严格 [162,66] in GT [144,48,33,35] pd_r 0.00084/0.00232；t2 pred GT 3/3 但 pd_restore 0.10635 略超阈 restored False）、Calc 5/5 14/15（查找与替换 2/3：t2/t3 严格；t1 pred GT 3/3 但 pd_r 0.10581 restored False）、Impress 2/2 6/6、Draw 3/3 9/9、SumatraPDF 打开 3/3 严格 [18,38] in GT、打印 0/3 严格 [630,50] pd_after 0.00795–0.00983 无副作用 restored 3/3；**按 §5：最小 6 模型路由连续 3 次（M750/M751/M752）均未满足 restored≥68 判据 → 停止该效率路线 live 重试，降级并保留 M749（22/23 目标、66/69 严格、restored 69/69、infer median 2.95s）为最终最佳完整结果；M753 转入 H' capstone 文档汇总**

> 日期：2026-12-30（M751 最小路由 v12 partial：22/23 目标、infer median 0.93s、Calc 打印 3/3 恢复，但 3 个环境瞬态致 restored 66/69；按预注册 `M752_PREREG.md` 加基线双截图稳定门 + LO 60s 启动超时 + ensure_fg 重试后第 3 次尝试）
> 成本：0 训练/0 采集；live 1651.8s≈27.5min（69 trials：VLC 9.9–13s；LO 27–39.5s；Sumatra 12.1–13.3s；infer 0.93–4.0s，median **1.08s**）；仅自己进程/temp profile/temp PDF 清理；截图 `m752_scratch/m752_*`；桌面/进程清理核对干净。

## 1. 结果（`experiments/computer_use/m752_minimal6_routed_suite_v13_guarded.py` → `results/computer_use/m752_minimal6_routed_suite_v13_guarded.json`）
| 应用 | 目标数 | 目标达标 | 严格成功 | operational | restored | 关键说明 |
|---|---:|---:|---:|---:|---:|---|
| VLC | 7 | 7/7 | **21/21** | 21/21 | 21/21 | 帮助 6 模型 3/3 严格 [418,34] in GT（infer 3.01–3.34s）；媒体等 2 模型 18/18（infer ~0.98–1.08s） |
| Writer | 4 | 4/4 | **11/12** | 11/12 | 11/12 | 直接导出为 PDF 2/3：t1/t3 严格（pd_r 0.00084/0.00232）；**t2 pred GT 3/3 但 pd_restore 0.10635 restored False**（+0.056 微超阈，疑似 LO 残余 UI 小差异）；查找与替换/打印/拼写 9/9 严格 |
| Calc | 5 | 5/5 | **14/15** | 14/15 | 14/15 | 打印 3/3 严格（2.0s 点击后等待生效）；**查找与替换 2/3**：t1 pred GT 3/3 pd_after 1.48024 但 pd_restore 0.10581 restored False；t2/t3 严格；其余 3 目标 9/9 严格 |
| Impress | 2 | 2/2 | **6/6** | 6/6 | 6/6 | PDF 6 模型 3/3 严格（pd_r 0.00043–0.00171）；打印 2 模型 3/3 严格（无 window_not_foreground） |
| Draw | 3 | 3/3 | **9/9** | 9/9 | 9/9 | 全 3/3 严格（PDF 6 模型 3/3 infer 2.83–3.96s；打印/图像 2 模型 6/6 infer ~0.94–1.45s） |
| SumatraPDF | 2 | 1/2 | **3/6** | 3/6 | **6/6** | 打开 2 模型 3/3 严格 [18,38] in GT（infer 1.22–1.38s）；打印 0/3 严格边界 [630,50] pd_after 0.00795–0.00983 无副作用 restored 3/3（pd_r 0.00847–0.00988） |
| **合计** | **23** | **22/23（95.65%）** | **64/69** | **64/69** | **67/69** | pred_in_client 69/69，**errors []**，**guard 0，nonown 0**；**infer median 1.08s（≤1.3 保持）**，infer 0.93–4.0s |
- **判定**：`752-ok` 需 ≥22/23 目标 ≥2/3 严格且 restored≥68/69 且 guard=0 且 nonown=0 且 infer_median≤1.3s；实际 22/23 目标、infer median 1.08s、guard 0、nonown 0 达成，但 **restored 67/69 仅差 1 次**（Writer PDF t2 + Calc 查找 t1 两处 pd_r≈0.106 微超 0.05；其余全部恢复）→ **partial**。
- **环境稳健性修正结果**：`errors=[]`（M751 的 2 个启动/前景 error 消失，LO 60s 超时 + ensure_fg retry 有效）；`base_stability_tries` 全为 1（本次无外部通知浮窗事件，两次基线截图均稳定）；`foreground_tries` 全为 1；说明外部向日葵远程通知浮窗为偶发环境事件，稳定门等待机制可用但本次未触发。
- **§5 三连败判定**：最小 6 模型效率路由连续 3 次尝试均未达 restored≥68 判据——M750（21/23 目标、Calc 打印反馈 0/3、restored 69/69、infer median 1.23s）、M751（22/23 目标、3 环境瞬态、restored 66/69、infer median 0.93s）、M752（22/23 目标、2 处 pd_r≈0.106、restored 67/69、infer median 1.08s）→ **停止最小路由 live 重试；降级并保持 M749 为最终最佳完整结果**（M749：22/23 目标、66/69 严格=95.65%、operational 66/69、restored 69/69=100%、guard 0、nonown 0、infer median 2.95s、0 训练/0 采集）。
- **诚实边界**：最小路由效率证据（infer median 1.23/0.93/1.08s 均 ≤1.3；M751 Calc 打印恢复 3/3；M752 0 errors/targets 22/23）保留为 partial/blocker；未达“单次套件同时 22/23 目标 + restored≥68 + infer≤1.3”的联合判据；不替代 M749 主证据；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M753，0 训练/0 采集；H' capstone 文档更新与最终边界汇总；docs-only consolidation）
- **M753 capstone 更新（docs-only，0 训练/0 采集/0 live）**：更新 `results/paper/H_PRIME_CAPSTONE_20261230.md` 加入 M746–M752 完整证据链：M746 6 模型 21/23 目标 63/69 严格（修复 VLC 帮助/Writer PDF 但 Sumatra 打开回归 0/3）；M747 路由 v8 22/23 目标 66/69 严格 restored 66/69；M748 路由 v9 partial 20/23 目标 57/69 严格（打印路由 restored Sumatra 3/3 但瞬态恢复失败）；**M749 路由 v10 最终最佳完整结果 22/23 目标、66/69 严格、operational 66/69、restored 69/69=100%、guard 0、nonown 0、infer 0.76–3.48s median 2.95s、1478.1s**；M750–M752 最小 6 模型效率路由三次 partial（infer median 1.23/0.93/1.08s 均 ≤1.3、2.4–3.2× 快；targets 22/23 在 M751/M752；但 restored 66–69 未同时达 ≥68 + 22/23 联合判据；§5 三连败停止并保留 M749）；更新 8B 公平对照（M741–M744 静态/静态 1600×900 live 6/63 2/21 目标 vs 小集成 live 66/69 22/23 目标、restored 100%）；更新参数/存储/延迟诚实声明、10^10 离线 boundary、安全/隐私清理、已知边界（Sumatra 打印 0/3、Impress 拼写 side-effect 未纳入、generic feedback 语义盲区）；更新 GOAL/report/M486/state；不再运行最小路由 live 重试（除非出现新 lever）；check_status_numbers + commit/push。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M752：最小 6 模型路由 v13 环境稳健性重试 **partial 22/23 目标、infer_median 1.08s≤1.3（2.7× 快）、严格 64/69、operational 64/69、restored 67/69（差 1）、guard 0 nonown 0 errors []**（环境修正生效：无 window/foreground error、base_stability/foreground tries 全 1；Writer PDF t2 pd_r 0.10635 + Calc 查找 t1 pd_r 0.10581 两处微超阈致 restored 67；Sumatra 打开 3/3 严格、打印 0/3 严格 restored 3/3；1651.8s 0 训练/0 采集；§5 最小路由 3 连败停止，M749 仍最终最佳完整结果；下一步 M753 capstone 文档更新） |
