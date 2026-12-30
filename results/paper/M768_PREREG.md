# M768 预注册（7 应用 28 目标 guarded live 合并套件：旧 6 应用 23 目标 M758 路线 + Notepad++ 5 可逆菜单专家分支；**条件执行：仅当 M767 判定 `767-ok` 后运行**；本轮仅 docs prep，0 训练/0 采集/0 live）

> 日期：2026-12-30（M766 preflight 后；本轮运行开始 23:08:51 距 last_run 2026-12-30T22:41:00=27m51s ≥20min；但今日 2026-12-30 train_runs_today=3/10.46min 已达 §7.1「当日训练≥3次 或 累计≥90min」上限 → 禁止训练，M766 保持排队；按 §7.1 上限允许的「分析、评测（零训练）、写作」只写 M768 条件预注册 docs prep，0 训练/0 采集/0 live/桌面未触碰）
> **执行硬门**：必须已有 M767 执行结果且 verdict == `767-ok`（M767_PREREG：targets≥4/5、strict≥13/15、restored≥14/15、pred_in_client 15/15、cleanup/guard0/nonown_other0/errors[]、0 训练/0 采集），且 M767 结果已提交；若 M767 为 partial/negative → **M768 不执行**，按 §5 换路/降级（先修 NPP 分支再谈合并）；若 M767 尚未运行/仍受训练上限或桌面条件阻塞 → 保持本预注册排队，不启动桌面/live。旧 M758 6 应用 23 目标主结果/路线保持原样；10¹⁰ 离线 boundary 不变。

## 1. 要产出的命名文件
- 本轮（M768 prep）：`results/paper/M768_PREREG.md`（本文件）；更新 GOAL v3.185、report v3.212、M486、`AUTONOMY_STATE.json` v1028（budget 不变：2026-12-30 train 3/10.46min、collect 4；0 训练/0 采集/0 live；next_action 仍为 M766 排队，附注 M768_PREREG 已备）。
- M768 执行（仅在 M767 `767-ok` 后；1 次 guarded live 会话；0 训练/0 采集；needs_desktop=true）：`experiments/computer_use/m768_7app_28target_live_suite_guarded.py`（执行前先写/确认脚本与 py_compile）、`results/computer_use/m768_7app_28target_live_suite_guarded.json`、`results/computer_use/M768_RESULTS.md`、截图 `artifacts/computer_use/m5v/noncanvas_m672/m768_scratch/`；更新 GOAL v3.186、report v3.213、M486、state v1029（无论 `768-ok` 或 partial 均如实记录；0 训练/0 采集）。

## 2. 模型/路由（0 训练/不微调；旧 6 应用路线原样 + NPP 单模型分支）
- **旧 6 应用 23 目标分支（M758 路线原样，不修改旧结果/路由/checkpoint）**：
  - 7 冻结 checkpoint 并集 **1,381,520 params ≤10⁸**：6 旧模型 + M756 `policy_gui_ground_m756_crop_v12_sumatra.pt`（各 197,360 params，旧 vocab80）。
  - 路由：`打印` → M756 new_alone 单模型（197,360）；`打开`、`媒体(M) Alt+M` → M687+M698 2 模型（394,720）；其余 20 目标 → 6 冻结模型均值（1,184,160，不含新模型）；断言 7 个 vocab 一致；记录 ensemble_branch。
  - 23 目标按应用：VLC 7（帮助(H) Alt+H / 媒体(M) Alt+M / 视图(I) Alt+I / 工具(S) Alt+S / 播放(L) Alt+L / 播放列表 / 字幕(T) Alt+T）、Writer 4（直接导出为 PDF / 查找与替换 / 打印 / 拼写）、Calc 5（查找与替换 / 打印 / 拼写 / 直接导出为 PDF / 打印预览）、Impress 2（直接导出为 PDF / 打印）、Draw 3（直接导出为 PDF / 打印 / 图像）、SumatraPDF 2（打开 / 打印）。
  - 协议：M758 全部协议原样（6 应用 23 目标×3=69 trials；client-area 2px mask + generic feedback + Esc/WM_CLOSE own windows + restore check + own cleanup；M752 稳健性基线双截图稳定门 max5/0.6s/pd<=0.01、LO 60s 超时、ensure_fg 重试≤3；post-click waits VLC1.2/LO2.0/Sumatra1.6；restore waits VLC Esc0.6/neutral1.2；LO 0.8/1.2/0.8；Sumatra 0.8/1.2/0.8；仅 target==`打印` 的预期系统打印对话框分类/关闭/restore 验证，其它非 own 新窗严格 guard）。
- **Notepad++ 分支（M767 协议原样；5 可逆菜单目标）**：
  - 单模型 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m765_npp_v2.pt`（M765 recipe v2，V_task=12，`GuiGroundV5(12)` = **188,588 params ≤10⁸**；加载断言 n_params=188588、vocab 12、split 与 M766 结果一致；0 训练/不微调）。
  - 5 目标：`File`、`Edit`、`Search`、`View`、`Settings` ×3=15 trials；GT 菜单栏 rect（仅评分/安全验证，不用于策略选点）：File[0,23,33,19]/Edit[33,23,36,19]/Search[69,23,53,19]/View[122,23,41,19]/Settings[302,23,60,19]。
  - 协议：M767_PREREG 全部协议原样（仅 own Notepad++ `oss_gui\Notepad++\notepad++.exe -multiInst -nosession` + 1 个新自建 ASCII 临时文档 `m768_live_doc.txt`；启动前已有用户 NPP 进程则 abort；screenshot-only full-screen sliding raw_max M749/M736/M754 stride128×96 cell4px 512×288，NPP mask [2,0,2558,1390] 含原生菜单栏；UIA 仅 GT/安全状态/菜单打开验证，不用于选点；M752 稳健性/基线双截图稳定门/Esc 关闭菜单/restore≤3 attempts 无 own 新窗 M724.new_windows=0 + 无可见菜单/对话框 + own NPP 前台 + pd_restore<0.05；不点菜单内命令/不保存设置/不改文件；own kill_tree/temp 清理/非 own 新窗严格 guard0/nonown_other0）。
- **合并参数**：旧 7 checkpoint 1,381,520 + NPP 单模型 188,588 = **1,570,108 params ≤10⁸**（断言/记录；0 训练/0 采集）；两分支独立推理/独立 guard/独立恢复；先运行旧 6 应用 23 目标（M758 路线），再运行 NPP 5 目标（M767 路线），每应用前确认 own 进程/temp 干净、无其它 own 残留；总 28 目标×3=**84 trials**；预计 live ~30–40min（M758 69 trials 1479.2s≈24.65min + NPP 15 trials 预计 ~5–10min）；桌面探测 2560×1440 必需；不触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置。

## 3. 判据 `768-ok`（M768 执行后判定；未达记 partial，不宣称 7 应用合并完成）
1. 执行门：M767 verdict == `767-ok` 且已提交；M768_PREREG.md 存在；0 训练/0 采集（仅 1 次 live 会话）；桌面探测通过；仅 own 进程/temp；cleanup_ok=true、无 own 残留/无可见残留窗口、guard_violations=0、nonown_other=0、errors=[]；JSON/MD/check_status_numbers/命名 commit+push 完整；
2. **合计 28 目标 ≥27/28 达标**（每目标 3 trials 中至少 2/3 strict 成功）；**strict 总计 ≥82/84**（pred_in_gt + operational_complete + restored）；**restored 总计 ≥82/84**（pd_restore<0.05 且无 own 新窗/无菜单/无对话框）；**pred_in_client 84/84**；
3. **NPP 分支不回退（M767 gate）**：5 目标 ≥4/5 达标、strict ≥13/15、restored ≥14/15；**旧 6 应用分支保持 M758 路线**：23 目标 ≥22/23 达标、strict ≥67/69、restored ≥68/69；
4. **预期系统打印对话框**：`expected_print_dialogs` 记录、关闭、无可见残留（仅 target==`打印` 匹配规则；不记 guard violation）；记录 `expected_print_dialogs_total` 与每 trial 细节；
5. 报告每应用/每目标/每 trial 的 pred_xy/in_gt/rank/margin/menu_opened（NPP）/restored/pd_restore/infer_seconds/失败混淆/guard/expected_print_dialogs；infer 时间仅报告，不做 1/100 延迟主张。
- **partial/negative**：任一判据未达 → 记 partial；不宣称 7 应用 28 目标新最佳；保留 M758 为 6 应用 23 目标主结果；保留 M767 结果（若 767-ok）；按 §5 换路/降级（不盲目重复同配置；NPP 分支问题回到 M767 级别修，旧 6 应用问题回到 M758 级别修）；10¹⁰ 离线 boundary 不变。
- **若 `768-ok`**：形成 **7 应用 28 目标完整 guarded live 结果**（旧 6 应用 23 目标 M758 路线 + NPP 5 可逆菜单专家分支；8 个冻结 checkpoint 并集 1,570,108 params ≤10⁸；0 训练/0 采集）；下一步 M769 更新 capstone（H_PRIME_CAPSTONE v3.1）与报告/GOAL，明确边界：NPP 仍为 in-domain 第 7 应用（非 held-out 泛化证明；仅 5 可逆菜单）、10¹⁰ 本地不可用/离线未测、screenshot-only 通用 GUI 未解、无 1/100 延迟主张；旧 M758/M749 结果保留为历史。

## 4. 边界与预算
- NPP 仍为第 7 个开源 app in-domain 专家路线（非 held-out 泛化证明；仅 5 个可逆菜单目标，不覆盖 Replace All/文件编辑等全部能力）；旧 M758 6 应用 23 目标主结果/路线保持原样；M749 历史保留；10¹⁰ 本地不可用/离线未测 boundary 不变；广义 H' 未证明；不宣称通用 GUI 已解或 1/100 延迟。
- 本轮 M768 prep 仅 docs（0 训练/0 采集/0 live/桌面未触碰）；M768 执行需 M767 `767-ok` 且桌面可用（1 次 live ~30–40min；0 训练/0 采集）；今日 2026-12-30 train_runs_today=3/10.46min（§7.1 上限已达，不再训练）、collect_sessions_today=4（cap unlimited）不变。
