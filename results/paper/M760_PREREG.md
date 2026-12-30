# M760 预注册（新 goal-level lever 规划：第 7 个开源应用 Notepad++ + 新英文 UI 词表/专家 checkpoint + 可逆菜单/Replace All 语义验证路线；docs/offline prep，0 训练/0 采集/0 live）

> 日期：2026-12-30（M759 capstone v3.0 后，状态 next_action = M760；运行开始 19:08:54 距 last_run 2026-12-30T18:42:00 = 26m54s ≥20min；本轮 **docs/offline 只读调研 + 规划/预注册**，0 训练/0 采集/0 live，不启动桌面/应用）
> 背景：M758 为 6 应用/23 目标旧中文 vocab80 in-domain 套件新最佳完整结果（23/23 目标、strict/op/restored 69/69=100%、guard0/nonown0、infer median 2.29s、1479.2s；7 冻结 checkpoint 并集 1,381,520≤10⁸；0 训练/0 采集；M749 历史 22/23 保留）；M755/M756 使 SumatraPDF 不再显式 holdout（targeted in-domain）；广义 H'（10¹⁰ parity + 通用 GUI）仍未证明——10¹⁰ 本地无权重/离线不可下载 boundary；当前 suite 仅 6 应用/23 个旧 vocab80 单步菜单/工具栏目标、固定目标词路由、generic feedback 语义盲区仍在（strict 依赖离线 GT oracle）。按 §9.1 需要新 goal-level lever（不是重复已停最小路由/冻结 Sumatra 打印 live）。

## 1. 只读调研结果（离线，0 桌面/0 采集/0 训练/0 live）
- 已安装开源 GUI 应用（只读枚举）：`oss_gui` 下 Firefox / LibreOffice / **Notepad++** / SumatraPDF / VLC；Program Files 下 Inkscape / Scribus / Blender / Notepad++ / Everything；用户程序 FreeCAD / GIMP / KiCad / VS Code / Obsidian；GIMP/QGIS 保持不触碰。
- 既有新应用证据（`results/computer_use/m703`–`m713` JSON/MD）：Firefox prefs/addons 与 VS Code Save As 在 M703–M710 有 restore 波动（Firefox 2/3–3/3、Firefox addons 2/3–3/3、VS Code Save As 2/3–3/3，partial 多次）；Obsidian UIA 控件极少（M696 1 屏 4 控件）；Electron/浏览器英文 UIA 标签多且恢复不稳。Inkscape/Scribus/Blender/FreeCAD/KiCad 有旧 M4/M5 非点击/剂量任务数据（M338–M505），不是可见标签 grounding 数据，暂不优先。
- **Notepad++（选定新 app）**：`C:\Users\gf191\AppData\Local\Programs\oss_gui\Notepad++\notepad++.exe`（8,594,928 bytes，开源 GPL；Program Files 同版本副本存在）。已有 M696 4 屏真实标注（main / replace_dialog / menu_Settings / preferences_dialog），80 个去重规范标签（`File`、`Edit`、`Search`、`View`、`Settings`、`Tools`、`Window`、`Macro`、`Run`、`Plugins`、`Replace`、`Replace All`、`Find Next`、`Close`、`Find what:`、`Replace with:`、`Preferences...` 等），UIA 有明确矩形（如 main 菜单栏：`File` [0,23,33,19]、`Edit` [33,23,36,19]、`Search` [69,23,53,19]、`View` [122,23,41,19]、`Settings` [302,23,60,19]、`Tools` [362,23,46,19]；Replace 对话框：`Replace All` [1419,660,137,23]、`Find Next` [1419,602,137,23]、`Replace` [1419,631,137,23]、`Close` [1419,729,137,23]）。M706/M710/M711/M713 已验证 **Notepad++ Replace All 可逆文件反馈闭环 3/3 success**（scratch file `M706_OLD`→`NEW`→reverse→disk exact restore；当时用 M220 7,745-param UIA ranker，不是 screenshot-only）。**关键限制**：旧 vocab80 只含中文标签，M696 NPP 仅 5 条 `打开` 匹配旧 vocab80（`File`/`Edit`/`Search` 等英文标签全不在旧词表）→ 旧 6/7 checkpoint 无法直接 grounding NPP 英文菜单；需要 NPP 独立英文词表/新 head checkpoint（`GuiGroundV5` enc 187,040 params + 128×V head；V=80 总 197,360；V=120 约 202,480，均 ≪10⁸；训练 1 次 GPU run ~4–6min，可行）。**选 NPP 理由**：第 7 个真实开源应用、新英文 UI/非 LO 非旧 vocab80、UIA 标签/矩形干净、可逆菜单 & Replace All 磁盘语义验证已证明可行、独立新 checkpoint 不改旧 vocab80/M758 路线、0 old regression 风险（旧 23 目标路由保持 M758 原样）。
- 不选路线/边界：10¹⁰ 权重本地不可用/离线不可下载 → 10¹⁰ parity 仍 untested boundary；Firefox/VS Code/Obsidian 暂不优先（restore/UIA 问题）；GIMP/QGIS 不触碰；不重复 M750–M752 最小路由或冻结 Sumatra 打印 live；本轮不做训练/采集/live。

## 2. 新路线（分阶段，每阶段单独预注册/判据；M760 只规划，不执行后续阶段）
### M761（下一轮，collection-only，0 训练/0 live；needs_desktop=true；须先写 M761_PREREG.md）
- **Notepad++ 定向数据采集 + NPP 词表 manifest**：仅 own `Notepad++` 进程（`-multiInst -nosession`）与 own `m761_scratch/` 自建临时文本文件（如 `M761_OLD M761_OLD`，无用户文件/无隐私内容）；最大化 + ensure_fg 后才截图；UIA **仅用于 GT/manifest 标注与安全状态准备**（不作策略决策）；不修改系统设置/不保存用户文件/不触碰已有 NPP 窗口；own 进程 `kill_tree` + temp 清理 + 非自己新窗 guard。
- 采集屏幕（目标 **≥24 张唯一 2560×1440 截图、≥300 条 UIA GT 标注、≥20 个新 NPP 英文规范标签**）：
  1. `main`：own NPP 最大化 + 不同自建文本内容/tab 数/长度（至少 4 个不同文档状态）；
  2. 菜单打开状态：`File`、`Edit`、`Search`、`View`、`Settings`、`Tools`（用 UIA 发现菜单项矩形安全点击打开，Esc 关闭；每菜单至少 1 屏，记录菜单项 GT；不保存/不执行危险项）；
  3. Replace 对话框（`Ctrl+H`，Esc 关闭；不同文档/填写状态，捕获主窗+对话框 GT：`Find what:`、`Replace with:`、`Find Next`、`Replace`、`Replace All`、`Close` 等；**采集阶段不点 Replace All**，避免修改文件/持久状态）；
  4. Preferences 对话框（Settings→Preferences...，Esc/Cancel 关闭，不修改设置；捕获主窗+对话框 GT）；
  5. 可选 Find 对话框（`Ctrl+F`，Esc 关闭）等安全状态。
- 产出：截图 `artifacts/computer_use/m5v/noncanvas_m672/m761_npp_capture/`；`results/computer_use/m761_npp_dataset.json`（screens+annotations+stats+cleanup/guard）；`results/computer_use/m761_npp_vocab.json`（NPP 词表 manifest：从所有 NPP 标注规范标签中选定的 V_NPP 标签列表，建议 V_NPP=80 或去重 top ≤120，明确映射/顺序，保存为独立 NPP vocab，不改旧 vocab80）；`results/computer_use/M761_RESULTS.md`；`results/paper/M761_PREREG.md` 先写。
- 判据 `761-capture-ok`：桌面探测通过；own 进程/temp 清理/guard0；唯一 2560×1440 屏 ≥24；UIA GT 标注 ≥300；新 NPP 规范标签 ≥20（含 `File`/`Edit`/`Search`/`View`/`Settings`/`Replace All` 等）；不含用户数据/Explorer/GIMP/QGIS 操作；`check_status_numbers` + 命名 commit/push；不宣称模型能力。失败/桌面不可用则记录 partial，不进入 M762。

### M762（collection 后，离线训练+离线评估；0 采集/0 live；1 次 GPU 训练 ≤90min）
- **NPP 专家 checkpoint（独立 NPP vocab V_NPP，与旧 vocab80 并行，不改旧 7 checkpoint/M758）**：`GuiGroundV5(V=V_NPP)`（enc 187,040 + 128×V_NPP head；预计 197k–210k ≤10⁸）；训练数据 = M761 NPP screens（+可选既有 M696 NPP 4 屏/已保存旧 NPP 数据，须在 M762_PREREG 明确；不得使用 eval 图）；精确 M698 配方（或按预注册调整）：35 epochs、batch32、Adam lr1e-3、seed0、pos_weight20、max1400 anns/epoch、M687 mild aug、BCEWithLogits；1 GPU run 预计 ~4–7min；0 采集/0 live。产出 `policy_gui_ground_m762_npp_v1.pt` + `results/computer_use/m762_npp_crop_v1.json` / `M762_RESULTS.md`。
- 离线评估：在 M761 留出屏/既有 M696 NPP 屏上做全屏滑窗（M749/M736 协议）报告 GT top1/rank/margin，目标（草案，M762_PREREG 细化）NPP 目标菜单/Replace 按钮 top1 命中 ≥80% 留出屏；同时确认旧 M758 7 checkpoint 路线未修改（M758 主结果不变）。不达则记录负结果/换路。

### M763（NPP 新应用 screenshot-only guarded live 套件；0 训练/0 采集；需桌面）
- 新 7th app Notepad++，目标建议 5 个可逆菜单目标×3=15 trials：`File`、`Edit`、`Search`、`View`、`Settings`（点击打开菜单 → 通用菜单窗/像素反馈 → Esc 关闭 → 恢复检查；client-area guard、非自己新窗 guard、own 进程/temp 清理；旧 M761 采集只含安全菜单操作，不执行菜单内危险项）。策略：NPP 专家 checkpoint 仅用于 NPP 英文标签；0 live 训练。判据 `763-ok`（草案）：≥4/5 目标 ≥2/3 严格、strict ≥13/15、restored ≥14/15、guard0、nonown_other0；expected_print_dialog 不适用；0 训练/0 采集。若通过则 7 个开源应用覆盖（2→第 7 个 app），记录新 app 泛化（仍为 in-domain 训练后的 NPP，不冒充 held-out）。
- **M764（后续，若 M763 通过）**：7 应用 28 目标（旧 23 + NPP 5）×3=84 trials 合并 guarded live 套件：旧 23 目标保持 M758 7-checkpoint 路由/结果，NPP 5 目标用 M762 NPP checkpoint；并集 7×197,360 + NPP params ≈1.58M ≤10⁸；0 训练/0 采集；判据 ≥27/28 目标、strict≥?（目标 ≥80/84 或更严，M764_PREREG 细化）、restored≥?、guard0/nonown0；确认旧 23 目标无回退并新增 NPP 菜单任务；M758 主结果保留到 M764 通过。
- **M765（可选后续，语义反馈 verifier 路线）**：基于 M706/M710/M711/M713 已验证的 Notepad++ Replace All 可逆磁盘闭环，用 M762 screenshot-only NPP grounder 点击菜单/dialog `Replace All`，以独立磁盘文件内容验证语义成功（OLD→NEW、reverse→disk exact restore），验证 generic feedback 语义盲区可被外部 verifier 缓解（verifier 仅用于评估/环境反馈，不作政策输入）；须单独预注册；不宣称已解通用语义反馈。

## 3. 判据（M760 本轮）
- **760-plan-ok**：`results/paper/M760_PREREG.md` 完成只读调研记录与具体分阶段路线（Notepad++ 第 7 开源 app + 独立 NPP 英文词表/专家 checkpoint + 可逆菜单 + Replace All 磁盘语义验证可选后续；M761–M765 各阶段范围/数据/训练/评估/安全/数字判据/失败降级明确）；说明为何不选其它 app/路线及 10¹⁰ offline boundary；0 训练/0 采集/0 live；未修改旧结果 JSON；GOAL/report/M486/state 同步（state v1020；next_action M761 NPP targeted collection + M761_PREREG first；预算今日 train 1/4.42min、collect 1 不变）；`check_status_numbers` 通过；仅命名文件 commit/push unpushed0。
- **partial/fail**：调研不足/路线不可行未记 blocker/过度声明（宣称通用 GUI 已解、10¹⁰ 已测、NPP 未训练已可用）/启动训练采集 live/修改旧结果/check 或 push 失败 → 修复/降级记录。

## 4. 边界
- 本轮仅 docs/offline 只读调研 + 预注册；0 训练/0 采集/0 live/不启动桌面/应用；不触碰 GIMP/QGIS/explorer/用户文件/凭证/系统设置；不修改旧结果 JSON/MD；M758 主结果不变；SumatraPDF 不再显式 holdout 口径不变；10¹⁰ 本地不可用/离线未测 boundary 不变；广义 H'（10¹⁰ parity + 通用 GUI）仍未证明；新路线须按阶段先预注册、桌面探测、own 进程/临时文件清理、非自己新窗 guard、失败按 §5 换路/降级；不重复已停最小路由/冻结 Sumatra 打印 live。
