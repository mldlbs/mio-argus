# M751 结果：最小 6 模型路由 v12（同 M750 路由 + 点击后反馈等待加长：LO 2.0s / Sumatra 1.6s / VLC 1.2s）guarded live 套件 **partial（22/23 目标达标、infer_median 0.93s ≤1.3 达成（较 M749 2.95s 快 3.2×）、restore failures 部分源于外部向日葵远程桌面通知浮窗；严格 63/69、operational 63/69、restored 66/69 <68；guard 0；nonown 0；1436.0s≈23.9min，0 训练/0 采集）**——**Calc `打印` 3/3 恢复并严格成功**（pred [198,66] in GT [177,48,33,35]，pd_after 2.3822–2.3824，pd_restore 0.00046–0.00140，验证 M750 失败为 1.2s 反馈等待不足）；但本轮出现 3 个非模型瞬态：① **Writer `直接导出为 PDF` trial1 `window_not_found`**（LO 启动 35s 超时，trial 35.76s；trial2/3 3/3→2/3 仍达标）；② **Impress `打印` trial1 `window_not_foreground`**（ensure_fg 一次失败；trial2/3 成功仍 2/3 达标）；③ **Impress `直接导出为 PDF` trial3 pred GT 3/3 但 restored False（pd_restore 3.82942）——保存的 base 截图右下角含外部 Windows 通知“向日葵远程控制 DESKTOP-H8IDHNV 正在远程桌面 2026/12/30 13:25:46 好的”，restore 时通知已消失，造成基线/恢复比较被外部浮窗污染（非应用状态失败）**；所有 22 个非 Sumatra 打印目标仍达标（Sumatra 打印 0/3 严格边界 restored 3/3）

> 日期：2026-12-30（M750 最小路由 partial 21/23 目标、Calc 打印 0/3 因 1.2s 点击后等待不足，infer median 1.23s；按预注册 `M751_PREREG.md` 加长点击后等待重试）
> 成本：0 训练/0 采集；live 1436.0s≈23.9min（69 trials：VLC 9.0–?；LO 24–35.8s；Sumatra 10.6–10.8s；infer 0.76–3.48s，median **0.93s**）；仅自己进程/temp profile/temp PDF 清理；截图 `m751_scratch/m751_*`；桌面/进程清理核对干净。

## 1. 结果（`experiments/computer_use/m751_minimal6_routed_suite_v12_guarded.py` → `results/computer_use/m751_minimal6_routed_suite_v12_guarded.json`）
| 应用 | 目标数 | 目标达标 | 严格成功 | operational | restored | 关键说明 |
|---|---:|---:|---:|---:|---:|---|
| VLC | 7 | 7/7 | **21/21** | 21/21 | 21/21 | 帮助 6 模型 3/3 严格 [418,34] in GT（infer 2.83–3.14s）；媒体等 2 模型 18/18（infer 0.93–0.96s） |
| Writer | 4 | 4/4 | **11/12** | 11/12 | 11/12 | **直接导出为 PDF trial1 `window_not_found`**（35s 启动超时；trial2/3 严格 [162,66] in GT，pd_r 0.00111/0.00334；infer 2.76s）；查找与替换/打印/拼写 9/9 严格 |
| Calc | 5 | 5/5 | **15/15** | 15/15 | 15/15 | **打印 3/3 恢复** pred [198,66] in GT [177,48,33,35]，pd_after 2.38226/2.38241/2.38221，pd_restore 0.00111/0.00046/0.00140，infer 0.77–0.78s；其余 12/12 严格 |
| Impress | 2 | 2/2 | **4/6** | 4/6 | 4/6 | **直接导出为 PDF 2/3**：t1/t2 严格 pd_r 0.00099/0.00223；**t3 pred GT 3/3 但 pd_after 8.12055 / pd_restore 3.82942**——base 截图含外部向日葵远程桌面通知浮窗、restore 时浮窗消失（非应用失败）；**打印 2/3**：t1 `window_not_foreground`（ensure_fg 失败，trial 24.4s），t2/t3 严格 |
| Draw | 3 | 3/3 | **9/9** | 9/9 | 9/9 | 全 3/3 严格（PDF 6 模型 3/3 infer 2.68–2.69s；打印/图像 2 模型 6/6 infer 0.89–0.91s） |
| SumatraPDF | 2 | 1/2 | **3/6** | 3/6 | **6/6** | 打开 2 模型 3/3 严格 [18,38] in GT（infer 0.89–0.91s，pd_r 0.001–0.00135）；打印 0/3 严格边界 [630,50] pd_after 0.00867–0.00977 <0.01 无副作用，restored 3/3（pd_r 0.00851–0.01002） |
| **合计** | **23** | **22/23（95.65%）** | **63/69** | **63/69** | **66/69** | pred_in_client 66/66（3 个 error trial 无预测），**guard 0，nonown 0**；**infer median 0.93s（≤1.3 达成，M749 2.95s 的 3.2× 快）**，infer 0.76–3.48s |
- **判定**：`751-ok` 需 ≥22/23 目标 ≥2/3 严格且 restored≥68/69 且 guard=0 且 nonown=0 且 infer_median≤1.3s；实际 **22/23 目标达标**（唯一未达标 Sumatra 打印）、**infer_median 0.93s 达成**、guard 0、nonown 0，但 3 个瞬态失败使 **restored 66/69 <68**、strict 63/69 → **partial**；M749（22/23、66/69 strict、restored 69/69、infer median 2.95s）仍为当前最佳完整结果。
- **诊断**：① **Calc 打印 3/3 严格恢复**，证明 M750 的 0/3 确为 1.2s 点击后等待不足（M751 2.0s 后 pd_after 2.382 弹窗被捕获、pd_r ≤0.0014）；② 效率：infer median **0.93s**（63/69 trials 走 2 模型 ~0.76–0.96s，6/69 走 6 模型 ~2.3–3.5s），显著优于 M749 2.95s；③ 3 个失败均为非模型/非路由环境瞬态：LO 启动 >35s 超时（需 60s timeout 或重试）、ensure_fg 一次失败（需重试）、外部向日葵远程桌面通知浮窗污染 base/restore 比较（需基线双截图稳定检测或等浮窗消失后再取 base）；④ 路由/模型本身对 22 目标仍全部达标；Sumatra 打印仍 OOD 严格 0/3 但 restored 3/3。
- **诚实边界**：本轮 partial；M749 仍最佳完整结果；M751 证明最小 6 模型路由 + 2.0s 点击后等待可把 infer median 压至 0.93s（3.2× 快）并保持 22/23 目标达标；外部通知浮窗为环境干扰，需通用基线稳定机制；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M752，0 训练；最小 6 模型路由 v13 环境稳健性修正 + 第三次尝试：基线双截图稳定检测 / LO 启动 60s 超时 / ensure_fg 重试；23 目标×3=69 trials；判据 ≥22/23 目标、restored≥68/69、guard 0、nonown 0、infer_median≤1.3s；预注册）
- **通用环境稳健性修正（针对 M751 三个非模型瞬态；若再失败则按 §5 换路/保持 M749 主证据）**：① 路由与等待保持 M751（`帮助`/`直接导出为 PDF`→6 模型；其余 21→2 模型；恢复等待 M749 + 点击后等待 VLC 1.2s/LO 2.0s/Sumatra 1.6s）；② **基线双截图稳定门**：取 base 前连续截图两次（间隔 0.6s），pixdiff_f32 >0.01（如外部通知浮窗消失/出现）则重试最多 5 次，直到稳定（两帧差 <0.01）以最新帧为 base，避免外部向日葵通知等浮窗污染 restore 判定；③ **LO 启动等待 35→60s**（应对慢启动 `window_not_found`）；④ **ensure_fg 重试最多 3 次**（每次 0.5s，应对 `window_not_foreground`）；⑤ 其余护栏/清理/反馈不变；23 目标×3=69 trials；判据 `752-ok` = ≥22/23 目标 ≥2/3 严格 且 restored≥68/69 且 guard_violations=0 且 nonown=0 且 infer_median≤1.3s（预期 22/23 目标、strict 66/69=95.65%、operational 66/69、restored 69/69=100%、infer median ~0.9–1.0s；Sumatra 打印 0/3 严格边界但 restored 3/3）；0 训练/0 采集；预计 ~25–27min live；10¹⁰ 仍 boundary 未测。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M751：最小 6 模型路由 v12（+点击后等待 VLC 1.2/LO 2.0/Sumatra 1.6）guarded 套件 **partial 22/23 目标、infer_median 0.93s≤1.3（3.2× 快）、严格 63/69、operational 63/69、restored 66/69、guard 0 nonown 0**（Calc 打印 3/3 恢复；3 个非模型瞬态：Writer PDF t1 window_not_found 35s 超时、Impress 打印 t1 window_not_foreground、Impress PDF t3 base 含外部向日葵远程桌面通知浮窗致 pd_r 3.829；Sumatra 打开 3/3 严格、打印 0/3 restored 3/3；1436.0s 0 训练/0 采集；M749 仍最佳完整；下一步 M752 基线双截图稳定 + LO 60s 超时 + ensure_fg 重试） |
