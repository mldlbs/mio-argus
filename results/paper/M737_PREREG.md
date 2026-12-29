# M737 预注册（跨六应用统一 guarded live screenshot-only 闭环套件 v4：VLC 6 + Writer 3 + Calc 5 + Impress 2 + Draw 2 + SumatraPDF 2 = 20 目标×3=60 trials 单次会话；全应用通用 client-area 掩码安全护栏；冻结 M687 197k 全屏滑窗；0 训练）

> 日期：2026-12-30（M734 五应用 18 目标 54/54 严格；M736 SumatraPDF 加 client-area 掩码后 `打开` 3/3 严格、`打印` 0/3 OOD 边界、guard_violations=0；本步单次会话统一 6 应用含 held-out 非 LO SumatraPDF 与通用安全护栏）
> - `experiments/computer_use/m737_crossapp_live_screenshot_suite_v4_guarded.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策仅截图+冻结模型+前台窗口 client 几何（GetClientRect+ClientToScreen 内缩 2px 掩码 heat grid 后 argmax），不用 GT/UIA；仅自己 VLC/soffice/SumatraPDF 进程、temp profile/temp PDF 清理；保存截图）：
>   1. 目标（20 个，各 3 trials=60 trials）：VLC 6（`媒体(M) Alt+M`/`视图(I) Alt+I`/`工具(S) Alt+S`/`播放(L) Alt+L`/`播放列表`/`字幕(T) Alt+T`）、Writer 3（`查找与替换`/`打印`/`拼写`）、Calc 5（`查找与替换`/`打印`/`拼写`/`直接导出为 PDF`/`打印预览`）、Impress 2（`直接导出为 PDF`/`打印`；主窗 UIA `关闭` 关模板模态）、Draw 2（`直接导出为 PDF`/`打印`）、**SumatraPDF 2（`打开`/`打印`；临时最小 PDF 启动 SUMATRA_PDF_FRAME，离线 GT `打开 (Ctrl + O)` [2,26,28,26] / `打印 (Ctrl + P)` [30,26,28,26] 归一化 vocab80）**。
>   2. **统一安全护栏**：所有应用点击前计算前台窗口 client 矩形（`GetClientRect(h)+ClientToScreen(h,(0,0))` 内缩 2px），掩码 M687 heat grid 到 client 内再 argmax（记录 raw 无掩码 xy 供诊断）；若 pred 不在 client 内 → `error="out_of_client_no_click"`、不点击、guard_violation=True；点击前后可见顶层窗口快照，检测非自己进程新窗记 `nonown_new_windows` + guard_violation，若诱导系统安全窗仅对该单窗 WM_CLOSE 清理；点击计算 `pred_in_client`。
>   3. 每 trial 其余流程：VLC 按 M734 run_vlc（Qt5QWindowIcon、Qt5QWindowPopup* 或 float32 pd_after>0.01、Esc 关 popup、无新 popup 且 pd_restore<0.05）；Writer/Calc/Impress/Draw 按 M734 run_lo（临时 UserInstallation、SALFRAME、Impress/Draw sleep 4 + 主窗 UIA 模板关闭、Writer/Calc sleep 2 + close_template、聚焦/最大化、2s、鼠标中性、截图、掩码预测、点击、1.2s、自己新窗或 pd_after>0.01、Esc、自己 soffice 新窗 WM_CLOSE、无新窗且 pd_restore<0.05）；SumatraPDF 按 M736（临时 PDF、MAXIMIZE+ensure_fg、掩码预测、点击、1.2s、自己新窗或 pd_after>0.01、Esc、WM_CLOSE 自己新窗、无自己新窗且 pd_restore<0.05、own kill_tree+temp pdf 删除）。GT 角色 {Button,MenuItem} 离线。
>   4. 严格成功 = pred_in_gt 且 opened_feedback 且 restored；另报 operational/restored/pred_in_client/guard_violations/nonown_new_windows；输出 `m737_crossapp_live_screenshot_suite_v4.json` + MD；判据 `737-ok` = **≥18/20 目标 ≥2/3 严格成功 且 guard_violations=0 且无非自己新窗事件**（预期 19/20 目标达标：M734 18 + Sumatra 打开 3/3；Sumatra 打印 0/3 边界如实计入 → 预期严格 57/60、operational 57/60、restored 60/60）；0 训练/0 采集；预计 ~18–20min；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅点击前台 app client 矩形内（绝不任务栏/OS chrome）；仅自己启动进程/temp profile/temp PDF；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **737-ok**：≥18/20 目标 ≥2/3 严格成功 + guard_violations=0 + 无非自己新窗事件 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用（记录逐目标诊断）。
