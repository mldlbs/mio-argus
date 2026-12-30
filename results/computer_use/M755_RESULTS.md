# M755 结果：定向 SumatraPDF `打印` 工具栏新数据采集 **755-capture-ok（collection-only，0 训练/0 live；36 张唯一 2560×1440 新截图、792 条 UIA GT 标注、36 个 `打印` GT 箱全部 [30,26,28,26]；12 个自建 PDF × main/find_bar/goto_page 三状态；own 进程/临时 PDF 清理完成，guard 0，桌面未留窗口；107.0s）**——按 M754 诊断（冻结 6 checkpoint/63 均匀子集 0/6 top1 命中，仅弱 GT 信号）换新数据杠杆；**显式记录：本数据用于训练后 SumatraPDF 不再作为显式 holdout**（targeted augmentation/in-domain）；M749 主结果不变；下一 M756 预注册后离线训练新 197,360-param checkpoint 并在已保存 M749/M752 Sumatra `打印` base 上验证（0 live）

> 日期：2026-12-30（M754 离线诊断后，状态 next_action = M755；运行开始 15:38:51 距 last_run 2026-12-30T15:16:56 = 21m55s ≥20min；按预注册 `M755_PREREG.md` 先写预注册再采集）
> 成本：**0 训练 / 0 live**；采集 1 次会话（~1.8min；今日 2026-12-30 collect 0→1，collect_cap unlimited）；0 live 23-target；无桌面残留；未触碰 explorer/GIMP/QGIS/用户已有窗口/凭据/系统设置。
> 证据：`experiments/computer_use/m755_sumatra_toolbar_capture.py` → `results/computer_use/m755_sumatra_toolbar_dataset.json`；截图目录 `artifacts/computer_use/m5v/noncanvas_m672/m755_capture/`（36 PNG，gitignored artifacts）；预注册 `results/paper/M755_PREREG.md`。

## 1. 采集协议与安全执行
- 桌面探测：`pyautogui.screenshot()` OK size 2560×1440；采集前确认无已有用户 SumatraPDF 进程（existing_user_sumatrapdf_present_before=false）。
- 仅启动 own `SumatraPDF-3.6.1-64.exe`（`M.APPS["sumatrapdf"]`）+ `m755_scratch/` 下自建 12 个最小多页 PDF（`m755_doc01.pdf`..`m755_doc12.pdf`；页数 1–4 循环、部分 portrait/landscape、内容仅 `M755 Sumatra capture doc XX page Y of N`，无隐私/用户数据）；每个 doc `SW_MAXIMIZE` + `ensure_fg`（重试 ≤3，记录 foreground_tries）后才操作；仅当 own 窗口为前景才发送键盘快捷键；不点击任何工具栏/不点 `打印`/不打开打印对话框/不保存/不写用户文件。
- 每 doc 三状态：`main`（主窗）→ `find_bar`（Ctrl+F，Esc 关闭）→ `goto_page`（Ctrl+G，Esc 关闭；若 own 对话框出现则一并 UIA 标注，仅关闭 own 对话框）；共 12×3=36 状态；每个状态 `pyautogui.screenshot().convert("RGB")` 存 2560×1440 PNG，`M247.capture_uia` 读 own 窗口控件候选（仅作 GT 标注，不作策略决策/不进入 live）；过滤/去重规则同 M696；UIA 文本 `打印 (Ctrl + P)` 经 `M687.norm_label` 归一为 `打印`。
- **清理/护栏**：每个 doc 结束仅 `M.kill_tree(proc.pid)` own 进程（12 个 launched_pids 全部结束；alive_launched_pids_after=[]）；12 个临时 PDF 全部删除（temp_pdfs_removed=12，m755_scratch 无 PDF 残留）；采集前后可见顶层窗口快照：own_new_windows_after_cleanup=[]、nonown_new_windows=[]、guard_violations=0、cleanup_ok=true；不触碰 explorer/GIMP/QGIS/user docs；无外部通知/隐私内容纳入；错误 []、跳过 []。

## 2. 结果统计（`m755_sumatra_toolbar_dataset.json`）
| 指标 | 结果 | 预注册判据 |
|---|---:|---|
| 有效截图总数 | **36**（12 docs × 3 states） | — |
| 唯一 sha256 截图 | **36 / 36** | ≥12 |
| 含 `打印` GT 的屏幕 | **36 / 36** | ≥12 |
| 总标注行 | **792**（main 264 + find_bar 264 + goto_page 264） | ≥200 |
| `打印` GT 箱 | **36**（每屏 1 个；全部 rect **[30,26,28,26]**，与 M696/M740/M749 GT 一致） | ≥12 |
| 屏幕尺寸 | 全部 2560×1440（all_screens_2560x1440=true） | 2560×1440 |
| 每屏控件数 | 23（9 docs：doc01–03,05–07,09–11）或 19（3 docs：doc04,08,12；1 页文档部分分页控件不可用/不显示） | — |
| 文档页数/方向 | pages 1–4 循环；landscape doc03/06/09/12 | — |
| 清理/护栏 | own pids 全结束；临时 PDF 12 删；own/nonown 新窗 0；guard 0；cleanup_ok=true | 必需 |
| 耗时 | 107.0s≈1.8min（含 12 次启动/最大化/清理） | — |

- **词表80 匹配核对（离线只读补查）**：792 条标注中 `M687.norm_label` 命中旧 vocab80 共 **72 条**（`打印` 36 + `打开` 36；其余 720 条为 `m755_docXX.pdf`/页码 `/ 1`/`Home` 等 35 类非 vocab80 文本，M756 训练按 M698 配方只保留 vocab80 匹配项；新数据对 `打印` 的 GT 样例从 M696 仅 3 屏/3 条增至额外 36 屏/36 条，12×）。`打印` GT rect 36/36 = [30,26,28,26]（M696/M740/M749 原 GT 同）。
- **判定**：`755-capture-ok` 全部判据满足（36 唯一屏 ≥12；含打印 GT 36 ≥12；792 标注 ≥200；打印 GT 36 ≥12；全 2560×1440；cleanup_ok；guard 0；check_status_numbers 通过 + 命名 commit/push）。不是模型能力提升结果；仅为新数据采集完成。

## 3. 口径与诚实边界
- **显式口径变更**：M755 新数据用于训练后，**SumatraPDF 不再是显式 holdout**；它成为 targeted augmentation / in-domain 应用（现有 M687/M698/M749 主结果仍按当时训练集口径记录，不追溯改写；M749 22/23 目标、66/69 严格、restored 69/69、guard 0、infer median 2.95s 保持不变）。M754 的诊断结论仍成立：冻结 6 checkpoint/63 子集无 top1 修复信号；本步用新数据而非重复冻结 live 试验。
- 未训练新模型、未运行 23-target live、未修改任何旧结果 JSON/MD、未触碰桌面其他应用；不宣称 SumatraPDF `打印` 已修复或 screenshot-only 通用 GUI 已解；10¹⁰ 本地不可用/离线未测 boundary 不变。
- 数据只包含 own 自建 PDF 的 SumatraPDF 最大化窗口文本/工具栏内容（`M755 Sumatra capture doc XX` 标签），不含用户文档/私有内容；截图仅存 artifacts（gitignored），JSON 存标注与统计；未采集其他窗口隐私。

## 4. 下一步（M756：预注册后离线训练+离线评估；不在本轮执行）
- **M756（0 采集/0 live，GPU 训练 1 次 ≤90min）**：先写 `results/paper/M756_PREREG.md`（训练配方/数据构造/判据），按 M698 配方（GuiGroundV5 197,360 params，旧中文 vocab80）用 **M698 原训练数据 + M755 新 SumatraPDF 数据**（只保留 vocab80 匹配项，含 36 `打印` +36 `打开` 新样例；明确不再把 SumatraPDF 作为 holdout；**M749/M752 保存的 Sumatra `打印` base 截图不进入训练，仅作离线评测**）训练新 checkpoint（1 次训练 ≤90min，预计 ~5–10min GPU；0 采集/0 live），然后在保存的 M749/M752 Sumatra `打印` base 6 张（及 M740–M752 共 24 张历史 base）上做离线全屏滑窗评估：报告新 checkpoint / 与 M687+M698 组合后的 GT top1 命中、rank、margin，并检查旧目标是否有回归（离线保存图/或 23 目标保存图若可得）。目标/判据（草案，M756 预注册细化）：新模型或新组合在 6 张主集上 GT top1 ≥5/6（≥20/24 历史）且无其它目标明显回退 → 才可进入 M757 预注册 23 目标 live 评估；若离线失败/部分 → 记录负结果，不重复同配方，按 §5 换路（如更大定向数据/微调配方），不宣称修复。
- **预算**：M756 训练 1 次（0/600min 今日 → 预计 1 次 ~5–10min），0 采集，0 live；needs_desktop=false（离线 GPU；仍不依赖桌面）。

## 5. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M755 定向 SumatraPDF `打印` 工具栏新数据采集 **755-capture-ok（collection-only 0 训练/0 live；107.0s）**：12 自建多页 PDF × main/find_bar/goto_page = **36 唯一 2560×1440 新截图、792 UIA GT 标注、36 `打印` GT 箱全部 [30,26,28,26]**（vocab80 匹配 72 条 = 打印36+打开36）；own pids 全结束、12 临时 PDF 删除、own/nonown 新窗 0、guard 0、cleanup_ok=true；桌面探测 OK、无已有用户 SumatraPDF；**显式记录训练后 SumatraPDF 不再 holdout**；M749 主结果不变；下一步 M756 预注册训练新 197,360 GuiGroundV5 checkpoint + 离线在 M749/M752 保存 base 上验证 top1/rank/margin（0 采集/0 live） |
