# M767 预注册（Notepad++ screenshot-only guarded live 套件：5 可逆菜单 File/Edit/Search/View/Settings ×3=15 trials；**条件执行：仅当 M766 recipe v2 判定 `765-ok` 后运行**；本轮仅 docs prep，0 训练/0 采集/0 live）

> 日期：2026-12-30（M765 prep 后；本轮运行开始 22:08:54 距 last_run 2026-12-30T21:46:45=22m09s ≥20min；但今日 2026-12-30 train_runs_today=3/10.46min 已达 §7.1「当日训练≥3次 或 累计≥90min」上限 → 禁止训练，仅允许分析/评测（零训练）/写作；本轮只写 M767 条件预注册 docs prep，0 训练/0 采集/0 live/桌面未触碰）
> **执行条件（硬门）**：必须先有 M766 执行 `results/paper/M765_PREREG.md` recipe v2 的结果 JSON/MD 且 verdict == `765-ok`（key menu overall top1 ≥80% 且 Replace All ≥2/3，fresh 240 实例/Replace All 4 屏需 ≥3/4；或 fallback 78/2 屏 2/2；train_seconds≤5400；params=188,588≤10⁸；audit PASS）。若 M766 为 partial/negative → **M767 不执行**，按 §5 换路/降级（新预注册改数据/模型/配方），不盲目 live；旧 M758 6 应用 23 目标主结果/路线不变；10¹⁰ 离线 boundary 不变。若 M766 尚未运行或仍受今日训练上限/新训练日限制 → 保持本预注册排队，不启动桌面/live。

## 1. 要产出的命名文件
- 本轮（M767 prep）：`results/paper/M767_PREREG.md`（本文件）；更新 GOAL v3.183、report v3.210、M486、`AUTONOMY_STATE.json` v1026（budget 不变：2026-12-30 train 3/10.46min、collect 4；0 训练/0 采集/0 live；next_action 仍为 M766 排队，附注 M767_PREREG 已备）。
- M767 执行（仅在 M766 `765-ok` 后；1 次 guarded live 会话；0 训练/0 采集；needs_desktop=true）：`experiments/computer_use/m767_npp_live_suite_guarded.py`（执行前先写/确认脚本与 py_compile）、`results/computer_use/m767_npp_live_suite_guarded.json`、`results/computer_use/M767_RESULTS.md`、截图 `artifacts/computer_use/m5v/noncanvas_m672/m767_scratch/`；更新 GOAL v3.184、report v3.211、M486、state v1027（若 `767-ok` 或 partial 均如实记录；0 训练/0 采集）。

## 2. 模型/路由/数据（仅用 M766 已通过验收的冻结 checkpoint；0 训练）
- **单模型**：`artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m765_npp_v2.pt`（M765 recipe v2，V_task=12，`GuiGroundV5(12)` = **188,588 params ≤10⁸**；加载时断言 n_params=188588、vocab 为 12 任务词表、split=fresh 或 fallback 与 M766 结果一致；0 训练/不微调/不改 checkpoint）。
- **目标词/标签（5 个可逆菜单）**：`File`、`Edit`、`Search`、`View`、`Settings`（均为 V_task=12 中的英文标签；不涉及 Replace All/Find/打印等有副作用或系统对话框动作；不用旧 vocab80 中文路由/旧 7 checkpoint，不改 M758 路线）。
- **离线 GT 对照（仅用于严格评分/安全验证，不用于策略决策）**：菜单栏精确 rect（与 M765_PREREG/M764 数据一致）：`File` [0,23,33,19]、`Edit` [33,23,36,19]、`Search` [69,23,53,19]、`View` [122,23,41,19]、`Settings` [302,23,60,19]；策略推理只用 screenshot + 目标词，**不得使用 UIA 选点/坐标提示**；UIA 仅用于打开 own 文档/安全状态准备/验证菜单打开与清理（与 M758/M764 安全协议一致）。
- **应用/会话**：仅 own Notepad++ `C:\Users\gf191\AppData\Local\Programs\oss_gui\Notepad++\notepad++.exe -multiInst -nosession` + 1 个新自建 ASCII 临时文档（`m767_live_doc.txt`，无用户/隐私数据，放在 `artifacts/computer_use/m5v/noncanvas_m672/m767_scratch/`）；启动前若存在已有用户 Notepad++ 进程 → abort；桌面探测必须 OK（2560×1440；运行前 `pyautogui.screenshot()` 探测）；仅 own NPP 窗口前景时截图/点击；own `kill_tree` + temp 清理；非 own 新窗严格 guard（0 容忍）；不触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置；不保存设置/不修改文件/不点菜单内命令（只点菜单栏目标，Esc 关闭菜单）。

## 3. Live 协议（M758 guarded 协议 + NPP 专用设置；每 trial 独立重置到 main 基线）
- **5 目标 × 3 trials = 15 trials**（目标顺序固定 File/Edit/Search/View/Settings，每目标 3 次；每次点击前确保 NPP 最大化、前台、无菜单/对话框、main 基线）。
- **推理**：screenshot-only full-screen sliding raw_max（M749/M736/M754 精确协议：stride 128×96、cell 4px、crop 512×288、NPP mask `[2,0,2558,1390]` 含原生菜单栏 GT y23–42）；取 masked top1 cell 中心为点击坐标（预测点必须在 NPP client mask 内；记录 pred_xy/logit/rank/margin/in_gt/in_client/infer_seconds；strict 判定使用 offline GT rect，仅评分）。
- **安全点击/恢复**：M752 稳健性（基线双截图稳定门 max5/0.6s/pd<=0.01；ensure_fg 重试≤3；LO/NPP 等待；点击后等待菜单打开观察 1.2s；Esc 关闭菜单；恢复等待 Esc 0.6s + 中性 1.2s + 截图稳定检查）；restore 循环≤3 attempts：要求无 own 新窗（M724.new_windows=0）、无可见菜单/对话框、own NPP 前台且 main 基线恢复（pd_restore<0.05；记录 pd_restore/restore_attempts）；若 Esc 未关闭菜单，用 own `WM_CLOSE`/再次 Esc 安全关闭，不点菜单项；非 own 新窗按严格 guard 记录（不主动点击/不关闭非 own 窗口，除系统安全弹窗外；正常 NPP 菜单/对话框均为 own 窗口）。
- **菜单打开验证（operational）**：点击后若 own NPP 菜单弹出（UIA 检测到目标菜单项/弹出菜单窗口或截图/窗口状态变化，记录 `menu_opened=True`）→ operational_complete；若点击未中目标/菜单未开 → 记录 failure 原因，仍尝试 Esc/恢复并检查 restored；strict 成功需 pred_in_gt（GT 菜单栏 rect）+ operational_complete + restored。
- **清理/护栏**：own NPP pid `kill_tree`、temp 文档删除、own/nonown 新窗快照检查、无可见 NPP/无 NPP 进程残留、guard_violations=0、nonown_other=0、errors=[]、cleanup_ok=true；不保存设置/不改文件/不点 Replace/Replace All/Find/Print/Preferences/OK/Apply。

## 4. 判据 `767-ok`（M767 执行后判定；若未达记 partial，不宣称 NPP live 可用）
1. 执行门：M766 verdict == `765-ok` 且已提交；M767_PREREG.md 存在；0 训练/0 采集（仅 1 次 live 会话）；仅 own NPP + own temp；cleanup_ok=true、无 NPP 残留、guard_violations=0、nonown_other=0、errors=[]；JSON/MD/check_status_numbers/命名 commit+push 完整；
2. **目标达标 ≥4/5**（每个目标 3 trials 中至少 2/3 strict 成功）；
3. **strict 总计 ≥13/15**（pred_in_gt + operational_complete + restored）；
4. **restored 总计 ≥14/15**（pd_restore<0.05 且无 own 新窗/无菜单/无对话框）；
5. **pred_in_client 15/15**（点击点均在 NPP client mask 内）；报告每目标/每 trial 的 pred_xy/in_gt/rank/margin/menu_opened/restored/pd_restore/infer_seconds/失败混淆；infer 时间仅报告，不做 1/100 延迟主张。
- **partial/negative**：任一判据未达 → 记 partial；不进入 7 应用合并；按 §5 换路/降级（如扩大 NPP 屏/增强外观变化/更宽模型/更多 epoch 等新预注册，不盲目重复同配方/live）；旧 M758 主结果/路线不变；10¹⁰ 离线 boundary 不变；不宣称 NPP 可用或通用 GUI 已解。
- **若 `767-ok`**：下一步 M768 预注册/执行 7 应用 28 目标合并（6 应用 23 目标旧 vocab80 M758 路线保持原样 + NPP 5 可逆菜单 NPP 专家分支；先写 M768_PREREG；0 训练/0 采集，live guarded 1 次；报告合并目标数/严格/恢复/guard/预算与边界）。

## 5. 边界与预算
- NPP 仍为第 7 个开源 app in-domain 专家路线（非 held-out 泛化证明；screenshot-only 5 个可逆菜单任务，不覆盖 NPP Replace All/文件编辑等全部能力）；M758（6 应用 23 目标）主结果/路线不变；10¹⁰ 本地不可用/离线未测 boundary 不变；广义 H' 未证明；不宣称通用 GUI 已解或 1/100 延迟。
- 本轮 M767 prep 仅 docs（0 训练/0 采集/0 live/桌面未触碰）；M767 执行需 M766 `765-ok` 且桌面可用，预计 1 次 live ~8–15min，0 训练/0 采集；今日 2026-12-30 train_runs_today=3/10.46min（§7.1 上限已达，不再训练）、collect_sessions_today=4（cap unlimited）不变。
