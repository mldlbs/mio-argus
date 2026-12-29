# M738 预注册（M698 97 屏 197k 专用策略边界目标 guarded live 复测：VLC 帮助 / Writer PDF / Draw 图像 / SumatraPDF 打开+打印 ×3=15 trials；client-area 掩码护栏；0 训练）

> 日期：2026-12-30（M737 6 应用 guarded 套件 19/20 目标 57/60 严格，剩余模型 grounding 边界 VLC 帮助 0/3、Writer 直接导出为 PDF 0/3、Draw 图像 0/3、SumatraPDF 打印 0/3；M698 用 97 屏 = M679–M686 77 屏 + M696 20 屏训练 old-vocab80 V=80 GuiGroundV5 197,360 params，train 251.4s，HOLDOUT_APPS 仍含 sumatrapdf → Sumatra 仍是显式 holdout；M698 train sanity crop：Draw 95.83%、Impress 100%、Writer 80.18%、Calc 69.79%）
> 本轮（2026-12-30 02:08:59 起）距 last_run 2026-12-30T02:01:08 仅 7m51s <20min → 防抖动窗口，仅写预注册+脚本+state prep，不启动 live 评估；M738 执行留待下一轮（≥20min）。
> - `experiments/computer_use/m738_m698_boundary_guarded.py`（0 训练/0 采集；桌面探测失败 abort；**冻结 M698 checkpoint** `policy_gui_ground_m698_crop_v10.pt`；决策仅截图+冻结模型+前台窗口 client 几何掩码 heat grid，不用 GT/UIA；仅自己 VLC/soffice/SumatraPDF 进程、temp profile/PDF 清理；保存截图）：
>   1. 目标（5 个，各 3 trials=15 trials）：VLC `帮助(H) Alt+H`（GT [388,23,57,22] MenuItem/Button）、Writer `直接导出为 PDF`（GT [144,48,33,35] Button）、Draw `图像`（GT [646,48,33,35] Button，UIA 原文 `图像…`）、SumatraPDF `打开`（GT [2,26,28,26] Button，`打开 (Ctrl + O)`）与 `打印`（GT [30,26,28,26] Button，`打印 (Ctrl + P)`）。
>   2. 流程完全沿用 M737 已验证 guarded 实现：VLC 6 应用 run_vlc（Qt5QWindowIcon、Qt5QWindowPopup* 或 float32 pd_after>0.01、Esc 关 popup、无新 popup 且 pd_restore<0.05）；Writer/Draw 用 run_lo（Writer 临时 profile sleep2+close_template，Draw sleep4+主窗 UIA 模板检查，聚焦/最大化、截图、client 掩码预测、点击、1.2s、自己新窗或 pd_after>0.01、Esc、自己 soffice 新窗 WM_CLOSE、无新窗且 pd_restore<0.05）；SumatraPDF 用 run_sumatra（临时最小 PDF、SUMATRA_PDF_FRAME、MAXIMIZE+ensure_fg、截图、client 掩码预测、点击、1.2s、自己新窗或 pd_after>0.01、Esc、WM_CLOSE 自己新窗、无自己新窗且 pd_restore<0.05、own kill_tree+temp PDF 删除）。**统一 client-area 掩码护栏**（GetClientRect+ClientToScreen 内缩 2px 掩码 heat grid；仅 client 内点击；记录 raw 无掩码 xy 与 pred_in_client；点击前后可见顶层窗口快照检测非自己新窗记 guard_violation，若诱导系统安全窗仅对该单窗 WM_CLOSE 清理并记录）。
>   3. 严格成功 = pred_in_gt 且 opened_feedback 且 restored；另报 operational/restored/pred_in_client/guard_violations；输出 `m738_m698_boundary_guarded.json` + MD；判据 `738-ok` = 3 个 in-domain 边界（Writer PDF / Draw 图像 / VLC 帮助）中 **≥2 个达到 ≥2/3 严格成功** 且 guard_violations=0 且无非自己新窗（Sumatra holdout 打开/打印如实报告，预期仍 OOD 基本盘）；0 训练/0 采集；预计 ~4–5min live；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅点击前台 app client 矩形内（绝不任务栏/OS chrome）；仅自己进程/temp profile/temp PDF；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **738-ok**：3 个 in-domain 边界中 ≥2 个 ≥2/3 严格成功且 guard_violations=0 且无非自己新窗 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用（记录逐目标诊断；若未达标记录 97 屏数据杠杆仍不足并保持 M687/M737 主证据）。
