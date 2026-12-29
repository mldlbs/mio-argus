# M739 预注册（M698 97 屏 197k 专用策略完整 guarded live screenshot-only 套件 v5：6 应用 21 目标×3=63 trials 单次会话；含 Draw 图像；通用 client-area 掩码护栏；0 训练）

> 日期：2026-12-30（M737 M687 6 应用 20 目标 guarded 套件 19/20 目标 57/60 严格；M738 M698 边界复测修复 Draw 图像 3/3 严格并维持 SumatraPDF 打开 3/3 严格、guard 0；本步用 M698 单 checkpoint 跑完整 21 目标套件检验专用策略覆盖与回归）
> - `experiments/computer_use/m739_m698_full_suite_v5_guarded.py`（0 训练/0 采集；桌面探测失败 abort；**冻结 M698 checkpoint** `policy_gui_ground_m698_crop_v10.pt`（97 屏 M679–M686+M696、old vocab80 V=80、GuiGroundV5 197,360 params、Sumatra 仍显式 holdout）；决策只用截图+冻结模型+前台窗口 client 几何掩码 heat grid，不用 GT/UIA（Impress 模板模态关闭除外）；仅自己 VLC/soffice/SumatraPDF 进程、temp profile/temp PDF 清理；保存截图）：
>   1. 目标（21 个，各 3 trials=63 trials）：VLC 6（媒体/视图/工具/播放/播放列表/字幕）、Writer 3（查找与替换/打印/拼写）、Calc 5（查找与替换/打印/拼写/直接导出为 PDF/打印预览）、Impress 2（直接导出为 PDF/打印）、**Draw 3（直接导出为 PDF/打印/图像）**、SumatraPDF 2（打开/打印）。
>   2. 流程沿用 M737/M738 已验证 guarded 实现：所有应用点击前用 `GetClientRect+ClientToScreen` 内缩 2px 得 client 矩形，掩码 M687/M698 heat grid 外格点为 -1e9 后 argmax（记录 raw 无掩码 xy 与 pred_in_client）；若预测不在 client 内 → `out_of_client_no_click` 不点击、guard_violation=True；点击前后可见顶层窗口快照检测非自己新窗记 nonown_new_windows/guard_violation（若诱导系统安全窗仅对该单窗 WM_CLOSE 并记录）；点击→通用反馈（自己新窗/Qt popup/float32 pd_after>0.01）→Esc→自己新窗 WM_CLOSE→无自己新窗且 float32 pd_restore<0.05；VLC 按 run_vlc（Qt5QWindowPopup*）、Writer/Calc/Impress/Draw 按 run_lo（Writer/Calc sleep2+close_template；Impress/Draw sleep4+主窗 UIA 模板检查；Impress 模板模态 `关闭`）、SumatraPDF 按 run_sumatra（临时最小 PDF、SUMATRA_PDF_FRAME、MAXIMIZE+ensure_fg、own kill_tree+temp PDF 删除）。GT 角色 {Button,MenuItem} 离线。
>   3. 严格成功 = pred_in_gt 且 opened_feedback 且 restored；另报 operational/restored/pred_in_client/guard_violations/nonown_new_windows；输出 `m739_m698_full_suite_v5_guarded.json` + MD；判据 `739-ok` = **≥19/21 目标 ≥2/3 严格成功 且 guard_violations=0 且无非自己新窗事件**（预期 20/21 目标达标：M737 19/20 + Draw 图像 3/3；strict 60/63、operational 60/63、restored 63/63；Sumatra 打印 0/3 边界如实计入；M698 若在其他目标回归如实记录）；0 训练/0 采集；预计 ~18–20min；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅点击前台 app client 矩形内（绝不任务栏/OS chrome）；仅自己进程/temp profile/temp PDF；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **739-ok**：≥19/21 目标 ≥2/3 严格成功 + guard_violations=0 + 无非自己新窗 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用/回归 >2 目标（记录逐目标诊断并保持 M687/M737 为主证据）。
