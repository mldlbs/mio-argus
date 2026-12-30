# M748 结果：word-conditioned 路由集成 v9（`打开`+`打印`→2 模型 / 其余→6 模型）guarded live 套件 **partial（未达 748-ok：20/23 目标达标 <22；严格 57/69；operational 57/69；restored 60/69 <68；guard 0；nonown 0；1653.2s≈27.5min，0 训练/0 采集）**——`打印`→2 模型路由本身达成预期：SumatraPDF `打印` pred [630,50] pd_after 0.00859–0.00986 <0.01 无副作用、restored 3/3（M747 6 模型分支 restored 0/3），SumatraPDF `打开` 3/3 严格保持；Calc/Impress/Draw 全目标 3/3、Writer PDF 3/3 保持；但本轮出现多处**预测命中 GT 却恢复失败**的瞬态/时序问题与 VLC `媒体` 近并列翻转，导致 VLC 帮助 0/3（pred GT 3/3 但 pd_restore 4.016/0.186/0.187）、VLC 媒体 0/3（r1/r3 pred [62,306] 误点左侧栏“我的视频”致 pd_after 107.9/0.499、restore 0.37/0.49；r2 pred [30,34] in GT 但 pd_r 0.0958）、VLC 视图 2/3（trial1 pd_r 0.186）、Writer 打印 2/3（trial3 pred GT pd_r 0.165）、Writer 拼写 2/3（trial1 pd_r 0.147）；infer 0.99–5.72s（较 M747 0.76–2.54s ≈1.5–2× 慢），trial 9.46–40.24s → 判断为系统/GPU 负载时序瞬态 + 6 模型媒体热图近并列在微小截图变化（基准图与 M747 pd 0.1874）下翻转；M747（22/23 目标 66/69 严格 restored 66/69）保持当前最佳目标率/严格率

> 日期：2026-12-30（M747 22/23 目标 66/69 严格后，按预注册 `M748_PREREG.md` 将 `打印` 也路由到 2 模型分支以冲 restored 69/69）
> 成本：0 训练/0 采集；live 1653.2s≈27.5min（69 trials；VLC 9.5–12s；LO 27–40s；Sumatra 9.5–10s；infer 0.99–5.72s）；仅自己进程/temp profile/temp PDF 清理；截图 `m748_scratch/m748_*`。

## 1. 结果（`experiments/computer_use/m748_word_routed_ensemble_suite_v9_guarded.py` → `results/computer_use/m748_word_routed_ensemble_suite_v9_guarded.json`）
| 应用 | 目标数 | 目标达标 | 严格成功 | operational | restored | 说明 |
|---|---:|---:|---:|---:|---:|---|
| VLC | 7 | 3/7 | 12/21 | 12/21 | 12/21 | **帮助 0/3**（pred [418,34] in GT 3/3，pd_after 0.1735/0.1805/0.1608，但 pd_restore 4.01588/0.18595/0.18671 未恢复）；**媒体 0/3**（r1/r3 pred [62,306] 误点左侧“我的视频” pd_after 107.9/0.499、pd_r 0.37015/0.48783；r2 pred [30,34] in GT 但 pd_r 0.09578）；视图 2/3（t1 pd_r 0.18618，t2/3 pass）；工具/播放/播放列表/字幕各 3/3 严格 |
| Writer | 4 | 3/4 | 10/12 | 10/12 | 10/12 | PDF 3/3（[162,66] 严格）；查找与替换 3/3；**打印 2/3**（t3 pred [198,66] in GT 但 pd_r 0.16507，2 模型分支）；**拼写 2/3**（t1 pd_r 0.14699，6 模型分支） |
| Calc | 5 | 5/5 | 15/15 | 15/15 | 15/15 | 全 3/3 严格（pd_r ≤0.00244） |
| Impress | 2 | 2/2 | 6/6 | 6/6 | 6/6 | 全 3/3 严格（pd_r ≤0.00209） |
| Draw | 3 | 3/3 | 9/9 | 9/9 | 9/9 | 全 3/3 严格（图像 3/3，pd_r ≤0.00162） |
| SumatraPDF | 2 | 1/2 | 3/6 | 3/6 | 6/6 | **打开 3/3 严格**（2 模型分支 pred [18,38] in GT [2,26,28,26]，pd_restore 0.00115/0.00266/0.00016，infer 1.01–1.10s）；**打印 0/3 严格但 restored 3/3**（2 模型分支 pred [630,50] vs GT [30,26,28,26]，pd_after 0.00986/0.00859/0.00918 <0.01 无反馈，pd_restore 0.00911/0.00878/0.01007，restored 3/3） |
| **合计** | **23** | **20/23** | **57/69** | **57/69** | **60/69** | pred_in_client 69/69，**guard 0，nonown 0**，infer 0.99–5.72s |
- **判定**：`748-ok` 要求 ≥22/23 目标严格且 restored≥68/69；实际 20/23、60/69 → **partial**；**未替换 M747 最佳**。
- **诊断**：① `打印`→2 模型路由核心目的达成：SumatraPDF 打印从 M747 restored 0/3 → 3/3（错点击持久改变消除），Calc/Impress/Draw 打印全 3/3，Writer 打印仅 t3 出现正确 pred 后 pd_r 0.165 的瞬态恢复失败（M740/M747 同目标曾 3/3）；② 多处正确 pred_in_gt 的恢复失败（VLC 帮助 3/3、视图 t1、Writer 拼写 t1/打印 t3）分散在 2 模型与 6 模型分支，且 infer 全局慢 ~1.5–2×（0.99–5.72s vs M747 0.76–2.54s）、总时长 +305s，疑似系统/GPU 负载瞬态使固定恢复等待（Esc 后 0.3–0.5s、neutral 0.5–0.8s）不足；③ VLC 媒体在 6 模型分支出现近并列翻转：M747 基准图预测 [30,34] in GT 3/3，本轮基准图与 M747 pd 0.1874（微小差异，bbox 全屏）后 r1/r3 pred [62,306]（左侧栏“我的视频”），点击触发 VLC 媒体库加载（restore 图见橙色等待光标/Playlist [00:00]），造成 pd_after 107.9/0.499 与恢复失败；r2 [30,34] in GT 但 pd_r 0.0958 略超阈；④ 恢复等待加长 + 将 `媒体` 加入 2 模型分支（M740 2 模型媒体 [30,38] in GT 3/3 稳定）应对两项问题；guard 0/nonown 0 保持。
- **诚实边界**：本轮失败是瞬态恢复 + 近并列稳定性问题，不是 `打印`2 模型路由破坏功能（除 Writer 打印 t3 瞬态）；不掩饰 partial；M747 仍为最佳目标率/严格率（22/23、66/69），M740 为最佳 restored 绝对数（63/63、60/63 严格）；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M749，0 训练；路由集成 v10 稳健重试：`打开`+`打印`+`媒体`→2 模型，其余 20 目标→6 模型；加长恢复等待；23 目标×3=69 trials；预注册）
- **稳健性修正重试（M748 第 1 次失败后按 §5 换路改进，非机械重复）**：① 路由增加 `媒体(M) Alt+M` 到 2 模型分支（`打开`,`打印`,`媒体` → M687+M698；其余 20 目标 → 6 模型；仍仅按目标词；并集 6 checkpoint 1,184,160 ≤10⁸，0 训练；M740 2 模型媒体 [30,38] in GT [0,23,60,22] 3/3 稳定、pd_r ≤0.0418）；② 加长恢复等待以吸收时序瞬态：VLC Esc 后 0.6s、鼠标中性后 1.2s；Writer/Calc/Impress/Draw Esc 后 0.8s、WM_CLOSE 后 1.2s、鼠标中性后 0.8s；SumatraPDF Esc 后 0.8s、WM_CLOSE 后 1.2s、鼠标中性后 0.8s；其余协议/护栏不变；判据 `749-ok` = ≥22/23 目标 ≥2/3 严格 且 restored ≥68/69 且 guard_violations=0 且 nonown=0（预期 22/23 目标、strict 66/69=95.65%、operational 66/69、restored 69/69=100%；Sumatra 打印 0/3 严格边界保留但 restored 3/3；若再失败记录并保持 M747/M740 主证据；0 训练/0 采集；预计 ~24–27min live；10¹⁰ 仍 boundary 未测）。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M748：路由 v9（打开+打印→2 模型）guarded 套件 **partial 20/23 目标、57/69 严格、57/69 operational、60/69 restored、guard 0 nonown 0**（打印→2 模型达成预期：Sumatra 打印 restored 3/3 vs M747 0/3、打开 3/3 严格；Calc/Impress/Draw 全 3/3、Writer PDF 3/3；但 VLC 帮助 pred GT 3/3 restore 0/3 pd_r 0.186–4.016、媒体 6 模型近并列 pred [62,306] 误点“我的视频” 0/3、视图/Writer 打印/拼写各 2/3 正确 pred 后瞬态 restore 失败；infer 0.99–5.72s 慢 ~1.5–2×；1653.2s 0 训练/0 采集；M747 仍最佳；下一步 M749 加长恢复等待 + 媒体也走 2 模型分支稳健重试） |
