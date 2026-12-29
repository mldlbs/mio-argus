# M718 结果：修复后多目标 live screenshot-only 闭环试点 **partial（0/3 目标达严格成功；61.8s，0 训练/0 采集）**——点击/反馈链路 9/9 跑通（popup 9/9、pd_after 1.24–3.58）；**目标定位正确率 6/9**（`媒体` 3/3、`视图` 3/3 预测在 GT 内；`帮助` 0/3 预测 x=142/202,38 vs GT [388,23,57,22]）；但 Esc 后 pd_restore 0.186–0.274 (>0.05) 致 restored 0/9（疑似鼠标停留在菜单项引起 hover 高亮/Qt 焦点残差，非菜单未关）

> 日期：2026-12-29（M717 pixdiff PIL bug 修复 + 3 目标×3 trials；预注册 `M718_PREREG.md`；冻结 M687 197,360 参数全屏滑窗 raw_max stride 128×96；决策不用 UIA；截图保存于 `artifacts/computer_use/m5v/noncanvas_m672/m717_scratch/`）
> 成本：0 训练/0 采集；live 61.8s；桌面 OK；仅自己 VLC 进程清理。

## 1. 结果（`experiments/computer_use/m718_live_screenshot_only_multitarget.py` → `results/computer_use/m718_live_screenshot_only_multitarget.json`）
| 目标 | 预测在 GT 内 | popup/反馈 | pd_after | pd_restore | 严格成功 | infer |
|---|---:|---:|---:|---:|---:|---:|
| `帮助(H) Alt+H`（GT [388,23,57,22]） | **0/3**（pred [202/142,38]） | 3/3 popup=1 | 2.40/1.24/2.40 | 0.269/0.266/0.269 | 0/3 | 0.94/0.54/0.52s |
| `媒体(M) Alt+M`（GT [0,23,60,22]） | **3/3**（pred [38,38]） | 3/3 popup=1 | 3.07/2.98/2.98 | 0.274/0.186/0.186 | 0/3 | 0.47–0.50s |
| `视图(I) Alt+I`（GT [336,23,52,22]） | **3/3**（pred [362–366,34]） | 3/3 popup=1 | 3.58/3.50/3.50 | 0.262/0.188/0.187 | 0/3 | 0.48–0.49s |
| **合计** | **6/9 (66.7%)** | **9/9** | — | — | **0/9** | ~0.49s |
- 进展：① pixdiff 修复后点击→popup 检测→Esc 链路 9/9 执行；② **目标定位正确 6/9（媒体/视图全对，帮助全错）**，与 M715/M716 VLC 全屏 ~8/9 一致但暴露单目标失败（帮助预测在 x=142/202,38，疑为邻近菜单项峰值）；③ **恢复判定失败为统一 0.186–0.274 pd**：Esc 后 popup 窗口已消失（若 popup 仍在 popup_after_esc 会非零，但 pd_r 一致 ~0.19-0.27 更像鼠标悬停在菜单项时的 hover 高亮/焦点态残差或菜单栏焦点框，未在 baseline 出现）→ 需 Esc 后把鼠标移到中性位置（如屏中心）并等待再比较恢复。
- 诚实边界：partial 0/3 严格成功；目标正确命中 6/9；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M719，0 训练；live 3 trials/目标；预注册修正）
- **M718 修复（第 3 次尝试）**：同 3 目标（帮助/媒体/视图）×3 trials，但恢复步骤在 Esc 后 `pyautogui.moveTo(1280,720)` 移开鼠标悬停→等 0.8s→保存 restore 截图并测 pd_restore；若 pd_restore 仍 >0.05，记录差异区域/样本供诊断；**成功判据收紧为 `pred_in_gt_rect`（正确目标）且 `menu_opened_feedback` 且 `restored`（无 popup + pd_restore<0.05）**；同时记录操作完成率（不要求 pred_in_gt 的点击→菜单→恢复）。判据 `719-ok` = ≥2/3 目标 ≥2/3 成功；若 restored 仍失败记录边界；0 训练/0 采集。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M718：修复后多目标 screenshot-only live **partial 0/3 严格**（点击/popup 链路 9/9；pred_in_gt 6/9：媒体 3/3、视图 3/3、帮助 0/3；Esc 后 pd_restore 0.186–0.274 疑似 hover 高亮未移开鼠标→restored 0/9；61.8s 0 训练/0 采集；下一步 M719 Esc 后移鼠标中性位置并收紧成功判据） |
