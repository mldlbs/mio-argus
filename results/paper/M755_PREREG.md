# M755 预注册（定向 SumatraPDF `打印` 工具栏新数据采集：collection-only，0 训练/0 live；先预注册再采集；目标 ≥12 不同 2560×1440 屏幕 / ≥200 标注 / ≥12 `打印` GT；显式放弃 SumatraPDF holdout 口径）

> 日期：2026-12-30（M754 离线诊断后，状态 next_action = M755；当前 15:38:51 距 last_run 2026-12-30T15:16:56 = 21m55s ≥20min，防抖动窗口已过；预算：2026-12-30 train 0/600min、collect 0（collect_cap unlimited））
> 背景：M754 离线诊断（`M754_RESULTS.md`）显示冻结 6 checkpoint 与全部 63 个均匀子集在 SumatraPDF `打印` 上均 0/6 top1 命中 GT，仅弱 GT 信号（2 模型 GT 最佳 [38,50] rank 12–14 median 13、margin -0.3599、top-20 6/6）；按预注册判 PARTIAL weak/inconclusive（非 GO 非 NO_GO），冻结内无 top1 修复信号，不重复冻结 Sumatra `打印` live 试验；下一步按新路线写 explicit prereg + 定向新数据采集。
> 口径变更（显式记录）：本采集用于训练含 SumatraPDF 的新 checkpoint；**训练后 SumatraPDF 不再是显式 holdout**，而作为 targeted augmentation/in-domain 数据。现有 M749 主结果与 capstone v2.0 保持不变（本步不训练/不评估/不 live）；新模型作为独立新路线在 M756 预注册训练+离线验证后再决定是否 live。

## 1. 要产出的命名文件/目录
- `results/paper/M755_PREREG.md`（本预注册）
- `experiments/computer_use/m755_sumatra_toolbar_capture.py`（collection-only 采集脚本：仅 own SumatraPDF 进程 + own temp PDF；不训练/不 live 23-target；不触碰已有用户文档/凭证/系统设置）
- `artifacts/computer_use/m5v/noncanvas_m672/m755_capture/`（新截图 PNG；gitignored artifacts 内，仅 own maximized SumatraPDF + own temp PDF 内容，避免其他窗口/隐私内容；采集前桌面清场/仅 own app 前景）
- `results/computer_use/m755_sumatra_toolbar_dataset.json`（screens + annotations + 统计 + 安全/清理核对）
- `results/computer_use/M755_RESULTS.md`（结果与判定）
- `results/paper/GOAL_MILESTONES.md`（追加 v3.172）
- `results/paper/M5_REAL_GUI_REPORT.md`（追加 v3.199）
- `results/paper/M486_CLAIM_GAP_ANALYSIS.md`（追加 M755 条）
- `results/paper/AUTONOMY_STATE.json`（version 1012→1013；attempts/attention/goal_metrics/next_action；budget collect_sessions_today 0→1；train 不变 0）

## 2. 采集协议（安全、collection-only）
- **桌面探测**：先 `pyautogui.screenshot()` 探测；失败 → 写 `status=desktop_unavailable, verdict=partial`，不启动应用，不修改状态预算（或记录 abort），退出并保留 M754 blocker。
- **应用/窗口**：仅启动 `M.APPS["sumatrapdf"]`（已有安装），参数为 own `m755_scratch/` 下自建最小 PDF；等待 class `SUMATRA_PDF_FRAME`（timeout 20s）；若已有用户 SumatraPDF 进程/窗口则记录并 abort（不 kill 非自己进程）；启动后 `ShowWindow(SW_MAXIMIZE)`，等待 0.6–0.8s，`ensure_fg` 检查 own 窗口前景；若前景不是 own 窗口则 abort 该 doc/整体，不发送点击/键盘。
- **文档变化（不同 PDF/document states）**：生成 12 个不同自建 PDF（`m755_doc01.pdf`..`m755_doc12.pdf`；页数 1–4 循环、页面文字/标题不同、部分 portrait/landscape MediaBox 变化；内容仅 `M755 Sumatra capture doc XX page Y` 无隐私数据）保存在 `m755_scratch/`，逐个启动 own SumatraPDF 采集。
- **每 doc 采集状态（varied UI states）**：
  1. `main`：最大化主窗初始状态；
  2. `find_bar`：own 窗口前景下 `pyautogui.hotkey("ctrl","f")`，等待 0.8s，截图+UIA；随后 `Esc` 关闭（0.4s）；
  3. `goto_page`：own 窗口前景下 `pyautogui.hotkey("ctrl","g")`，等待 0.8s，截图+UIA（若出现 own 新对话框，将其 hwnd 一并标注；否则标注主窗）；随后 `Esc` 关闭（0.4s）。
  - 可选 `zoom_in`/`zoom_out` 等安全键盘视图状态（不点击任何工具栏/不点 `打印`、不保存/不写用户文件）；每状态保存 2560×1440 RGB PNG 与 UIA 标注（`annotate_hwnds` 同 M696：去重、enabled、有效 rect 裁到屏幕内；app='sumatrapdf'；state 名称唯一）。
  - 不点击 `打印` 按钮、不打开打印对话框、不触碰用户已有窗口/文件/凭证/系统设置；键盘快捷键仅在 own 窗口确认前景后发送。
- **UIA GT 标注**：用 `M247.capture_uia(M.wrap(hwnd))` 读取 own 窗口控件候选（仅作 GT，不作策略决策/不进入 live 决策）；过滤与 M696 相同（text 非空、enabled、rect 有效且在屏幕内、去重）；保留 role/rect/text/app/state/enabled 字段；`打印` GT 以 `M687.norm_label(text) == "打印"`（如 `打印 (Ctrl + P)` → `打印`）识别，预期 rect [30,26,28,26]（与 M696/M740/M749 GT 一致）。
- **清理/护栏**：每个 doc 的 own proc 用 `M.kill_tree(proc.pid)` 结束（仅自己 pid 树）；删除 own 临时 PDF/profile；不 kill explorer.exe；不触碰 GIMP/QGIS/已存在用户窗口；采集前后可见顶层窗口快照，检测并记录任何非自己新窗（不主动关闭非自己窗口，仅记录并标 guard_violation；若出现立即停止采集）；结束确认自己进程/临时文件已清理；截图仅保存 own app 最大化内容，不采集其他窗口隐私内容（若出现外部通知/非自己窗口前景，跳过该状态并记录，不纳入 dataset）。**不启动训练、不做 23-target live、不修改既有结果 JSON/MD、不删除用户数据。**

## 3. 判据
- **755-capture-ok**：
  1. 桌面探测通过；collection-only 0 训练/0 live；仅 own SumatraPDF 进程/temp PDF，清理完成；非自己新窗 0 / guard_violations 0（或所有非自己窗均未纳入且已记录并停止）；
  2. 有效新截图 **≥12 张不同（sha256 唯一）2560×1440 屏幕**（含至少 12 张含 `打印` GT 的屏幕）；
  3. 总标注 **≥200 行**（每屏约 22 行预期，12–36 屏约 260–800 行）；其中 `M687.norm_label=="打印"` 的 GT 箱 **≥12 个**（每屏 1 个，预期与 GT [30,26,28,26] 一致，允许 UIA rect 有效且在屏内；记录 rect 分布/校验计数）；
  4. 截图路径全部存在于 `artifacts/computer_use/m5v/noncanvas_m672/m755_capture/`；JSON 含 `meta`/`stats`/`screens`/`verdict`/安全清理字段；`python experiments/paper/check_status_numbers.py` 通过；仅 add 命名文件并 commit/push，unpushed=0。
- **partial/fail**：桌面不可用；有效唯一屏幕 <12；总标注 <200；`打印` GT <12；非自己窗口/安全违规；桌面出现隐私内容；清理失败；任何训练/live/旧结果修改/过度声明 → 记录 partial/fail，不进入 M756 训练；可后续重试/换路（同动作连续失败 3 次按 §5 换路）；**不得用未达标的 M755 数据启动训练或宣称 SumatraPDF 打印已修复**。

## 4. 下一步（不在本轮执行）
- **M756（预注册后执行，0 采集/0 live，GPU 训练）**：用现有 M698 训练数据 + M755 新 SumatraPDF 数据（明确不再 holdout）训练新 197,360-param GuiGroundV5 新 checkpoint（或 fine-tune 现有 checkpoint；种子/配方预注册），先在已保存 M749/M752 Sumatra `打印` base 图上做**离线** GT top1/rank/margin 验证，再决定是否预注册 23 目标 live；M749 仍是主结果。
- 若 M755 失败/不可用，保持 M754 blocker 并转通用语义反馈/verifier 路线预注册；不重复冻结 Sumatra `打印` live 试验。
