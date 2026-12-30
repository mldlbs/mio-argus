# H' Capstone — 小参数 screenshot-only grounded policy + 通用环境反馈（6 应用 23 目标最终证据与边界，M745 v1 → M753 v2）

> 日期：2026-12-30（M745 v1.0 初版；M753 v2.0 最终 consolidation；M754 离线阻塞仪诊断补充边界精确指标；docs-only 里程碑 consolidation + offline diagnosis，0 训练/0 采集/0 live eval）
> 范围：非画布通用 GUI（VLC、LibreOffice Writer/Calc/Impress/Draw、SumatraPDF）；离线 RTX 3060 12GB + 34GB RAM；所有 live 结果来自真实桌面截图与真实应用进程，临时 profile/scratch 隔离、仅清理自己进程/temp 文件；GIMP/QGIS 等用户应用未触碰。

## 0. 一句话结论（claim）
**最终最佳完整 live 结果（M749，749-ok）**：冻结的 **6 个 197,360 参数 checkpoint 并集（6×197,360=1,184,160 ≤10⁸；2 模型分支 M687+M698=394,720）** screenshot-only 中文 UI grounding 集成 + **固定目标词路由**（仅按用户指令标签，不用 GT/窗口信息：`打开`/`打印`/`媒体(M) Alt+M` → 2 模型均值，其余 20 目标 → 6 模型均值）+ **通用 client-area 几何安全护栏** + **通用环境反馈**（新窗口 / Qt popup / float32 像素差 + Esc/WM_CLOSE 可逆恢复）在单次会话 **6 个真实开源应用、23 个目标、69 trials** live 闭环中达到 **22/23 目标 ≥2/3 严格成功（95.65%）、严格 66/69（95.65%）、operational 66/69、restored 69/69（100%）、guard_violations=0、nonown_new_windows=0、infer 0.97–3.48s/步（median 2.95s）、1478.1s≈24.6min**；唯一严格失败为 **SumatraPDF `打印` 0/3（OOD 边界，2 模型 pred [630,50] 无副作用、restored 3/3）**。此前 2 模型基线 **M740**（394,720 参数，21 目标 63 trials）为 **20/21 目标、60/63 严格（95.24%）、restored 63/63、infer 0.76–0.98s**；6 模型单支 **M746** 为 21/23 目标、63/69 严格、restored 66/69。同 63 张截图/21 目标上本地 **Qwen3-VL-8B-Instruct 4-bit NF4** 零样本最佳已测条件（1600×900 静态/live）只有 **6/63（9.52%）、2/21 目标**（800×450 静态/live 1/63、0/21 目标）；**8B 不是 10¹⁰，10¹⁰ 权重本地不可用且离线不可下载 → 10¹⁰ 效果与成本 parity 未测（boundary）**。**最小 6 模型效率路由 M750–M752** 把 infer median 压到 **1.23/0.93/1.08s（均 ≤1.3s，较 M749 2.95s 快 2.4×/3.2×/2.7×）**、M751/M752 保持 22/23 目标，但三次均未同时满足 **restored≥68** 联合判据（restored 69/66/67；M750 Calc 打印反馈等待不足、M751 三项环境瞬态、M752 两处 pd_restore≈0.106 微超阈）→ **按 §5 停止最小路由 live 重试，保留为 partial 效率证据/blocker，M749 为最终最佳完整结果**。参数/存储优势明确：并集 1,184,160 vs 8B 名义参数约 **6,750×**（2 模型分支 394,720 约 **20,300×**）；6 个 checkpoint 文件共 ~4.78MB vs 本地 Qwen 缓存 17.55GB 约 **3,670×**；live GUI 推理延迟仅按分支快约 **1.2–4×**（2 模型分支 ~0.97–1.06s vs Qwen 1600×900 3.61s ≈3.4–3.7×；M749 全 trial median 2.95s ≈1.2×；M751 最小路由 median 0.93s ≈3.9× 但为 partial），**不宣称 live GUI 延迟 1/100**（历史 M4 synthetic cell cost_ratio ~1/112 为独立小合成任务证据）。任务为旧中文 vocab80 静态/菜单目标，**不宣称 screenshot-only 通用 GUI 已解**。

## 1. 目标与假设（从 `AUTONOMY_STATE.goal_metrics.general_gui_benchmark.hypothesis_H_prime`）
- 10⁷–10⁸ grounded policy，screenshot-only 输入（通用 OCR only），通用反馈（rescreenshot diff/reversibility），跨应用混合训练，leave-one-app-out whole-app holdout（+ held-out version），same-input/protocol 对照本地 Qwen3-VL-8B 4-bit（8B；10¹⁰ 不可用 boundary）。
- Kill criteria：held-out app ≤ trivial baseline/~0；generic feedback 不能判定成功；8B ≥ small policy；10¹⁰ 不可用 → boundary only；同一动作 3 连败按 §5 换路。
- 当前证据下的逐项判定：
  - held-out app：**非 ~0**（M687/M698 显式 holdout 非 LO 应用 SumatraPDF 在 client 护栏下 `打开` 3/3 严格，M740/M749/M752 2 模型分支保持 [18,38] in GT [2,26,28,26]；`打印` 0/3 仍是 OOD 边界，但 2 模型分支 restored 3/3）；M687 裸模型无护栏 M735 0/6（OOD 预测落底部任务栏/页面），护栏是必要的通用几何反馈修正。
  - generic feedback 语义边界：**确认存在**——像素差/可恢复反馈会把“错动作但开窗/可恢复”当 operational（M733 Draw 图像 0/3 严格但 operational 3/3；M738 VLC 帮助错菜单 operational 3/3 严格 0/3；M742 Qwen 错点击仍可 operational/restored）；严格成功必须依赖离线 GT/任务状态 oracle。这是 H' 诚实边界。
  - 8B vs small policy：**small policy 显著领先**——同 63 截图/21 目标，M740 小集成 live strict 60/63（20/21 目标）vs Qwen 8B 4-bit 最佳 live 1600×900 6/63（2/21 目标）；800×450 静态/live 1/63；M749 扩展 2 个 in-domain 目标后 66/69（22/23 目标）strict/restored 69/69。方向与 M676（8B 4-bit 0/40）一致；kill criterion “8B ≥ small policy” 未满足。
  - 10¹⁰：本地无权重 + 离线不可下载 → **未测 boundary**；不用 8B 结果冒充 10¹⁰。
  - 3 连败换路：Impress `拼写` 0/6 后放弃（M731/M732）；**最小 6 模型效率路由 M750/M751/M752 连续 3 次未同时达 22/23 目标 + restored≥68 + infer_median≤1.3s 联合判据 → 按 §5 停止 live 重试，降级保留 M749 主结果**；SumatraPDF 路线 M735 0/6 后加 client-area guard 复测 M736 打开 3/3（不是机械重复）；M698 回归经诊断用集成解决。
  - 效率 vs 可靠性：M749 用固定路由把 3 个目标（打开/打印/媒体）走 2 模型以保 Sumatra 打开/恢复与 VLC 媒体稳定，其余走 6 模型修复 VLC 帮助/Writer PDF；M750–M752 尝试更激进最小 6 模型路由（仅帮助+Writer PDF→6 模型）降低 infer 中位，证明延迟可降至 1s 级，但恢复/环境稳健性未达联合判据；不再重复该路线 live 重试。

## 2. 最终最佳完整 live 结果：M749（`m749_word_routed_ensemble_suite_v10_guarded.json` / `M749_RESULTS.md`）
- 策略：6 个冻结 checkpoint，各 197,360 参数、同一旧中文 vocab80：`policy_gui_ground_m687_crop_v5.pt`、`policy_gui_ground_m689_crop_v5_seed1.pt`、`policy_gui_ground_m690_crop_v7.pt`、`policy_gui_ground_m693_crop_v8.pt`、`policy_gui_ground_m698_crop_v10.pt`、`policy_gui_ground_m702_crop_v11_dedup.pt`；并集 **6×197,360=1,184,160 ≤10⁸**；ensemble/routing **0 训练**（复用冻结 checkpoint）。
- 路由（仅用户指令目标词，固定预注册专用策略设计，非学习路由器；不用 GT/app/窗口信息）：`打开`、`打印`、`媒体(M) Alt+M` → **M687+M698 2 模型均值**（394,720 参数，M740 分支）；其余 **20 目标 → 6 模型均值**（1,184,160 参数，M746 分支）。
- 协议：单次会话 6 应用 23 目标×3=69 trials；决策不用 UIA/GT（Impress 模板模态关闭用主窗 UIA `关闭` 按钮）；所有应用点击前 `GetClientRect+ClientToScreen` 内缩 2px 掩码热图，仅 client 内点击（pred_in_client 69/69）；点击后通用反馈（新窗/Qt popup/float32 pd_after>0.01）；Esc + 自己新窗 WM_CLOSE；恢复要求无自己新窗 + float32 `pd_restore<0.05`，0 次 restore failures；点击前后可见顶层窗口快照检测非自己新窗；own kill_tree/temp profile/temp PDF 清理；恢复等待加长（VLC Esc 0.6s/neutral 1.2s；LO Esc 0.8s/WM_CLOSE 后 1.2s/neutral 0.8s；Sumatra Esc 0.8s/WM_CLOSE 后 1.2s/neutral 0.8s）；截图 `m749_scratch/m749_*`。
- 结果（0 训练/0 采集，live 1478.1s≈24.6min，infer 0.97–3.48s，median 2.95s；trial 9.02–34.75s 合计 1477.8s）：

| 应用 | 目标数 | 目标达标 | 严格成功 | operational | restored | 关键说明 |
|---|---:|---:|---:|---:|---:|---|
| VLC | 7 | 7/7 | **21/21** | 21/21 | 21/21 | 2 模型 `媒体` 3/3 严格 [30,38] in GT [0,23,60,22] pd_r 0.0410–0.0415；6 模型 `帮助` 3/3 严格 [418,34] in GT [388,23,57,22] pd_r 0.0398–0.0410；其余 5 目标 15/15 |
| Writer | 4 | 4/4 | **12/12** | 12/12 | 12/12 | 6 模型 `直接导出为 PDF` 3/3 严格 [162,66] in GT [144,48,33,35] pd_after 4.572–4.574，pd_r 0.0–0.00182；查找与替换/打印/拼写 9/9（打印 2 模型 3/3，pd_r 0.00041–0.00158） |
| Calc | 5 | 5/5 | **15/15** | 15/15 | 15/15 | 全 3/3 严格 restored 15/15，pd_r ≤0.00192；含打印预览/打印 2 模型严格 |
| Impress | 2 | 2/2 | **6/6** | 6/6 | 6/6 | 全 3/3 严格 restored 6/6，模板模态关闭 6/6，pd_r ≤0.00217 |
| Draw | 3 | 3/3 | **9/9** | 9/9 | 9/9 | 全 3/3 严格 restored 9/9（图像 [666,66] in GT [646,48,33,35]，pd_r ≤0.00111） |
| SumatraPDF（显式 holdout，非 LO） | 2 | 1/2 | **3/6** | 3/6 | **6/6** | 2 模型分支：`打开` 3/3 严格 [18,38] in GT [2,26,28,26] pd_r 0.00004–0.0002；`打印` 0/3 严格边界 [630,50] vs GT [30,26,28,26]，pd_after 0.00805–0.00987 <0.01 无副作用、pd_restore 0.00802–0.00889，**restored 3/3** |
| **合计** | **23** | **22/23（95.65%）** | **66/69（95.65%）** | **66/69** | **69/69（100%）** | pred_in_client 69/69，**guard 0，nonown 0，restore failures 0**；infer 0.97–3.48s median 2.95s |

- **判定**：`749-ok` 判据（≥22/23 目标 ≥2/3 严格成功 且 restored≥68/69 且 guard_violations=0 且 nonown=0）**全部达成**（22/23、66/69、69/69、0、0）；**最终最佳完整结果**。
- **2 模型基线 M740（保留为同输入对照与 2 模型分支证据）**：394,720 参数（M687+M698），21 目标（不含 VLC 帮助/Writer PDF）×3=63 trials，20/21 目标、严格 60/63（95.24%）、operational 60/63、restored 63/63、guard 0、nonown 0、infer 0.76–0.98s、live 1162.1s≈19.4min；修复 Calc 打印预览同时保 Draw 图像；Sumatra `打印` 0/3 严格但 restored 3/3，`打开` 3/3 严格 [18,38]。M740 也是 M741–M744 Qwen 8B 同输入公平对照的 63 张 base 截图来源。

### 2.1 M740–M752 全套件演进（均 0 训练/0 采集；guard 0/nonown 0）
| 里程碑 | 策略/路由（目标词） | 目标数 | 目标达标 ≥2/3 | 严格 | operational | restored | infer（s） | 时长（s） | 结论 |
|---|---|---:|---:|---:|---:|---:|---|---:|---|
| M740 | 2 模型（M687+M698） | 21 | 20/21 | 60/63（95.24%） | 60/63 | 63/63 | 0.76–0.98 | 1162.1 | 2 模型基线；同输入 Qwen 对照源 |
| M746 | 6 模型均值 | 23 | 21/23（91.30%） | 63/69（91.30%） | 63/69 | 66/69 | 2.27–2.54 | 1357.3 | 修 VLC 帮助+Writer PDF；Sumatra 打开回归 0/3、打印 0/3 restored 0/3 |
| M747 | v8：`打开`→2，其余→6 | 23 | 22/23（95.65%） | 66/69（95.65%） | 66/69 | 66/69 | 0.76–2.54，median 2.30 | 1348.6 | 恢复 Sumatra 打开 3/3；Sumatra 打印 6 模型错点击 restored 0/3 |
| M748 | v9：`打开`+`打印`→2，其余→6 | 23 | 20/23（86.96%） | 57/69（82.61%） | 57/69 | 60/69（86.96%） | 0.99–5.72 | 1653.2 | 打印→2 模型使 Sumatra 打印 restored 3/3；但多项正确 pred 后瞬态恢复失败 + VLC 媒体近并列翻转 |
| **M749** | **v10：`打开`+`打印`+`媒体`→2，其余→6 + 加长恢复等待** | **23** | **22/23（95.65%）** | **66/69（95.65%）** | **66/69** | **69/69（100%）** | **0.97–3.48，median 2.95** | **1478.1** | **最终最佳完整结果**；唯一边界 Sumatra 打印 0/3 strict、restored 3/3 |
| M750 | 最小路由 v11：仅 `帮助(H) Alt+H`+`直接导出为 PDF`→6，其余 21→2 | 23 | 21/23（91.30%） | 63/69（91.30%） | 64/69 | 69/69（100%） | 1.01–5.69，median 1.23 | 1597.7 | 效率达成（2.4× 快）；Calc 打印 0/3（pred GT 3/3 但 1.2s 反馈等待不足，pd_after 0.001–0.004，restored 3/3）→ partial |
| M751 | 最小路由 v12：同 M750 + 点击后等待 VLC 1.2/LO 2.0/Sumatra 1.6s | 23 | 22/23（95.65%） | 63/69（91.30%） | 63/69 | 66/69（95.65%） | 0.76–3.48，median 0.93 | 1436.0 | Calc 打印 3/3 严格恢复；infer median 0.93s（3.2× 快）；3 项环境瞬态（LO 35s 超时、ensure_fg 一次失败、外部向日葵通知污染 base/restore）→ partial |
| M752 | 最小路由 v13：同 M751 + 基线双截图稳定门 + LO 启动 60s + ensure_fg 重试≤3 | 23 | 22/23（95.65%） | 64/69（92.75%） | 64/69 | 67/69（97.10%） | 0.93–4.00，median 1.08 | 1651.8 | errors []、稳定门/重试生效；仅 Writer PDF t2 pd_r 0.10635 + Calc 查找 t1 pd_r 0.10581 微超阈 → restored 67/69 差 1；**§5 最小路由三连败停止**，M749 保留主结果 |

- 所有套件 checkpoint 并集均 ≤1,184,160（≤10⁸），0 训练/0 采集；M740 2 模型为 394,720。M752 robustness 记录：`errors=[]`、`base_stability_tries` 全 1、`foreground_tries` 全 1（本次无外部浮窗事件触发重试）。

## 3. 方法演进与关键里程碑（均可追溯 artifacts/results）
| 里程碑 | 结果/教训 | 证据 |
|---|---|---|
| M687 crop_v5 | GuiGroundV5 197,360 params 最佳 crop 单模型；legacy holdout Sumatra 12.61%（17.39% 重复标注污染，M700 audit） | `m687_crop_v5.json`, `M687_RESULTS.md` |
| M688–M702 | 负结果/边界：更大 CNN、seed/TTA、web 稀释、dropout/wd、DaViT 90.4M、V=160 多语言、旧 vocab+97 屏、dedup 训练均未超过 M687 legacy；RapidOCR dense small-font 召回不足（strict 3.4–4.6%） | 各 M688–M702 JSON/MD |
| M696 | 新采集 20 屏/1050 anns/8 apps（含 VS Code/Firefox/Impress/Draw/VLC/NPP/Sumatra），累计 97 屏/5262 anns | `m696_real_dataset.json` |
| M714–M716 | M687 零样本 M696 crop-oracle 75.00%（unique 79.42%）；全屏滑窗 53.57%（raw_max stride128×96 最佳） | `m714`–`m716` JSON |
| M717–M723 | 截图-only live 闭环（无 UIA 决策）从 VLC Help 0/3（bug/uint8 修复）到 VLC 6/7 目标 18/21 严格、operational/restored 21/21；Help 0/3 模型混淆边界 | `m723_live_screenshot_vlc_suite_v1.json` |
| M724–M730 | Writer 3/3 目标 8/9 严格（直接导出 PDF 0/3 边界）；Calc 3/3 9/9 + round2 PDF/打印预览 6/6；跨 3 应用套件 v2 14/14 目标 42/42 严格 | `m730_crossapp_live_screenshot_suite_v2.json` |
| M731–M732 | Impress 模板模态主窗 UIA `关闭` 9/9 成功；PDF/打印 3/3 严格；`拼写` 0/6（side-effect：右侧格式 16:9屏幕→用户、布局+1行，pd_r 0.55，非未关窗），按 §5 放弃 | `M731_RESULTS.md`, `M732_RESULTS.md` |
| M733 | Draw（M687 未见）PDF/打印 3/3 严格；`图像` 0/3 误点打印（operational 3/3 掩盖语义错） | `m733_draw_live_screenshot_suite.json` |
| M734 | 5 应用 18 目标 54/54 严格（VLC6+Writer3+Calc5+Impress2+Draw2）guard 0 | `m734_crossapp_live_screenshot_suite_v3.json` |
| M735–M736 | **安全事件**：M735 Sumatra 无护栏 raw 预测落底部任务栏 [2362,1426] 两次打开 Windows 安全中心（hwnd 170002838 仅 WM_CLOSE 关闭，桌面核对，own 进程/temp pdf 清理）；引入 client-area 掩码护栏，M736 打开 3/3（raw [1234,1410]→[18,38] in GT），打印 0/3 | `M735_RESULTS.md`, `M736_RESULTS.md` |
| M737 | 6 应用 20 目标 60 trials guarded 套件 19/20 目标、57/60 严格、restored 60/60、guard 0 | `m737_crossapp_live_screenshot_suite_v4.json` |
| M738–M739 | M698 97 屏模型修复 Draw 图像 3/3 并保持 Sumatra 打开 3/3，但 Calc 打印预览 0/3 回归；21 目标套件 19/21、57/63 严格 | `M738_RESULTS.md`, `M739_RESULTS.md` |
| M740 | 2×197k 集成修复 Calc 预览同时保 Draw 图像：20/21 目标、60/63 严格、restored 63/63、guard 0，infer 0.76–0.98s；2 模型基线 | `m740_ensemble_full_suite_v6_guarded.json`, `M740_RESULTS.md` |
| M741–M744 | Qwen3-VL-8B 4-bit 公平对照：静态/live 800×450 1/63（0/21 目标）；静态/live 1600×900 6/63（2/21 目标：VLC 媒体 3/3 + Sumatra 打开 3/3）；live 1600×900 operational 58/63、restored 61/63、refusals 0、guard 0、infer 中位 3.61s、1358.8s | `M741`–`M744` JSON/MD |
| M745 | H' capstone v1.0 初版（基于 M740 + M741–M744）；后续 M746–M752 证据在 M753 v2.0 合并 | `H_PRIME_CAPSTONE_20261230.md` |
| M746 | 6 模型均值（1,184,160）：21/23 目标 63/69 严格 66/69 restored；修复 VLC 帮助 3/3 [418,34] 与 Writer PDF 3/3 [162,66]，但 Sumatra 打开回归 0/3 [102,38]、打印 0/3 restored 0/3；1357.3s | `m746_6model_ensemble_suite_v7_guarded.json`, `M746_RESULTS.md` |
| M747 | 路由 v8 `打开`→2 / 其余→6：22/23 目标 66/69 严格 66/69 restored；Sumatra 打开 3/3 严格 [18,38]，打印 6 模型 [362,22] restored 0/3；1348.6s | `m747_word_routed_ensemble_suite_v8_guarded.json`, `M747_RESULTS.md` |
| M748 | 路由 v9 `打开`+`打印`→2 / 其余→6：partial 20/23 目标 57/69 严格 60/69 restored；打印→2 达成 Sumatra 打印 restored 3/3，但 VLC 帮助/媒体等瞬态恢复失败；1653.2s | `m748_word_routed_ensemble_suite_v9_guarded.json`, `M748_RESULTS.md` |
| **M749** | **路由 v10 `打开`+`打印`+`媒体`→2 / 其余→6 + 加长恢复等待：22/23 目标、66/69 严格、op 66/69、restored 69/69、guard 0、nonown 0、infer median 2.95s、1478.1s；最终最佳完整结果** | `m749_word_routed_ensemble_suite_v10_guarded.json`, `M749_RESULTS.md` |
| M750 | 最小路由 v11（仅帮助+Writer PDF→6 / 其余 21→2）：partial 21/23 目标 63/69 严格 64/69 op 69/69 restored、median 1.23s；Calc 打印 0/3（1.2s 反馈等待不足）；1597.7s | `m750_minimal6_routed_suite_v11_guarded.json`, `M750_RESULTS.md` |
| M751 | 最小路由 v12 + 点击后等待 VLC1.2/LO2.0/Sumatra1.6s：partial 22/23 目标、infer median 0.93s（3.2× 快）、strict 63/69、restored 66/69；Calc 打印 3/3 恢复；3 项环境瞬态；1436.0s | `m751_minimal6_routed_suite_v12_guarded.json`, `M751_RESULTS.md` |
| M752 | 最小路由 v13 + 基线双截图稳定门 + LO 60s + ensure_fg 重试≤3：partial 22/23 目标、infer median 1.08s（≤1.3）、strict 64/69、op 64/69、restored 67/69、guard 0、nonown 0、errors []；2 处 pd_r≈0.106 微超阈；§5 三连败停止最小路由；1651.8s | `m752_minimal6_routed_suite_v13_guarded.json`, `M752_RESULTS.md` |
| M753 | H' capstone v2.0 最终文档收口（docs-only，0 训练/0 采集/0 live）：合并 M746–M752 证据链，确认 M749 最终最佳完整结果，记录最小路由 partial/§5 停止、8B 公平对照、10¹⁰ 离线 boundary、安全/清理与声明边界 | `H_PRIME_CAPSTONE_20261230.md`, `M753_PREREG.md` |

## 4. 本地 Qwen3-VL-8B-Instruct 4-bit 公平对照（M741–M744）
- 模型：本地 HF 缓存 `Qwen3-VL-8B-Instruct` 4-bit NF4（8B，**不是 10¹⁰**；缓存 17.55GB；M667 记录加载内存 6.75GB；M741 加载 21.9s / M743 1600×900 加载 11.9s）。离线 `HF_HUB_OFFLINE=1`/`TRANSFORMERS_OFFLINE=1`。
- 同一批 63 张 M740 base 截图、同 21 目标/同 prompt/同 greedy max_new_tokens=12：

| 实验 | 输入/协议 | 严格/命中 | 目标达标 ≥2/3 | operational / restored | infer 中位 | 备注 |
|---|---|---|---:|---|---:|---|
| M741 Qwen 8B | 800×450 静态 | 1/63（1.59%） | 0/21 | — | 1.31s | 仅 VLC 视图 r3；elapsed 121.5s |
| M742 Qwen 8B | 800×450 live 同协议 | 1/63（1.59%） | 0/21 | 31/63 / 52/63（拒 8） | 1.36s | y 预测超屏 ~3052–3066 被拒绝；elapsed 1200.9s |
| M743 Qwen 8B | 1600×900 静态（4×像素） | 6/63（9.52%） | 2/21 | — | 3.61s | VLC 媒体 3/3 + Sumatra 打开 3/3；无 OOM fallback；elapsed 257.8s |
| **M744 Qwen 8B** | **1600×900 live 同协议** | **6/63（9.52%）** | **2/21** | **58/63 / 61/63** | **3.61s** | 与 M743 命中完全一致；refusals 0、guard 0；Writer 2 trial 错点击恢复失败（own temp profile）；1358.8s |
| **M740 小集成（2 模型）** | **全分辨率滑窗 live guarded** | **60/63（95.24%）** | **20/21** | **60/63 / 63/63** | **0.76–0.98s** | 394,720 参数，guard 0，nonown 0，1162.1s |
| **M749 小集成（路由 v10）** | **同协议扩展 23 目标** | **66/69（95.65%）** | **22/23** | **66/69 / 69/69** | **2.95s（0.97–3.48s）** | 并集 1,184,160 参数，guard 0，nonown 0，1478.1s；新增 VLC 帮助/Writer PDF 两目标 |

- 公平性结论：下采样（800→1600）影响 Qwen（1→6/63），但即使最佳已测 1600×900 + 同 live 协议，8B 4-bit 仍只有 6/63（2/21 目标）；同批小集成 M740 live 60/63（20/21 目标）；M749 扩展 2 目标后 66/69（22/23 目标）、restored 100%。静态 1600×900 与 live 1600×900 Qwen 命中一致，静态不能解释为低估。
- 延迟诚实分层：2 模型分支 ~0.97–1.06s vs Qwen 1600×900 3.45–4.33s（median 3.61s）约 **3.4–3.7× 快**；M749 全 trial（含 6 模型分支 ~2.8–3.5s）median 2.95s 约 **1.2× 快**；M751 最小路由 median 0.93s 约 **3.9× 快**（partial，仅效率证据）。**不宣称 live GUI 成本 1/100**；历史 M4 synthetic cell cost_ratio ~1/112（M135：170ms vs 19,089ms 同会话校准）为独立小合成任务证据，不与本 live 结果混写。
- 参数/存储/显存：M749 并集 1,184,160 params vs 8B 名义 8e9 约 **6,750×** 小（M740 2 模型 394,720 约 **20,300×** 小）；6 个 checkpoint 文件共 ~4.78MB（2 模型 ~1.59MB）vs 本地 Qwen 缓存 17.55GB 约 **3,670×** 小；Qwen 4-bit 加载显存 6.75GB（M667）vs 小模型 CPU/GPU 轻量。训练 0（ensemble/routing 复用冻结 checkpoint；部分单 checkpoint 历史训练约 250s 级（M687 255.1s、M698 251.4s））；诚实起见不以 8B 缓存/显存数字外推 10¹⁰。
- 10¹⁰：本地无权重 + 离线 → 10¹⁰ 效果/成本对照未测 boundary；kill criterion “8B ≥ small policy” 未被满足（8B 远低）；10¹⁰ 部分按 boundary 记录，不冒充；离线/权重不可得是当前不可自行解决的 blocking boundary。

## 5. 已知边界（不含糊）
| 边界 | 结果 | 诊断/证据 |
|---|---|---|
| SumatraPDF `打印` | **0/3 严格（23 目标套件唯一严格失败）；2 模型分支 restored 3/3** | GT [30,26,28,26]；M687 [90,34]、M689 [358,22]、M693 [38,14]、M698 [406,50]、M702 [38,14]、M740 [630,50]、M749/M752 2 模型 [630,50] 均不在 GT。**M754 离线精确重放（24 张已有 base + 6 冻结 checkpoint，0 训练/0 采集/0 live，99.3s）**：6 个单 checkpoint 与全部 63 个均匀子集在主集 0/6（全 24 张 0/24）masked top1 命中 GT；按本轮可复现口径 GT 最佳格 logit 范围 -2.523（m698）至 -4.6284（m689），2 模型均值 GT 最佳 [38,50]（in GT）logit -3.0316、排名 12–14（median 13/230,400）、margin -0.3599、top-20 6/6 但 top1 [630,50]；6 模型均值 logit -3.8074、排名 38–41（median 39.5）、margin -0.7551、top-50 6/6 但 top1 [362,22]；弱 GT 信号但冻结内无 top1 修复信号（决策 PARTIAL weak/inconclusive，非 GO 非 NO_GO；旧 -4.6 至 -10.4 为不同口径，以 M754 精确重放为准）。M749 2 模型 pd_after 0.00805–0.00987 <0.01 无副作用、pd_restore 0.00802–0.00889 → restored 3/3；M752 2 模型 pd_after 0.00795–0.00983、pd_restore 0.00847–0.00988 → restored 3/3；M747 6 模型 [362,22] pd_restore 0.135–0.139 restored 0/3（错点击持久改变）；M746 6 模型 [362,22] pd_after 0.13414–0.14000、pd_restore 0.13445–0.14114 restored 0/3。 |
| VLC `帮助(H) Alt+H` | 已修复：M746–M752 6 模型 3/3 严格 | M687 [142,38]/M698 [90,34] vs GT [388,23,57,22]（2 模型错菜单但 restored 3/3，operational 掩盖语义错）；M746/M747/M749/M750/M751/M752 6 模型分支 pred [418,34] in GT，3/3 严格；是 6 模型分支存在的关键理由。 |
| Writer `直接导出为 PDF` | 已修复：M746/M747/M749/M750/M751 6 模型 3/3 严格；M752 pred GT 3/3 但 t2 恢复阈值微超（strict 2/3，目标 2/3 仍达标） | M687 [946,66]、M698 [942,66] vs GT [144,48,33,35]；6 模型 [162,66] in GT，pd_after 4.572–4.574（#32770 导出窗），pd_r 0.0–0.00334；M752 t2 pd_r 0.10635 restored False（pred_in_gt 3/3，t1/t3 严格）。 |
| Impress `拼写` | 0/6 严格 | 拼写流程持久改变右侧格式/布局属性（16:9屏幕→用户、布局+1行，pd_restore 0.551–0.552），Esc×2/WM_CLOSE 无法还原；已按 §5 放弃，未纳入 23 目标套件。 |
| Draw `图像` | M687 0/3 → M698/M740/M749/M752 3/3 | 97 屏模型 + client 掩码修复（raw [1390,1410]→[662,66]；2 模型/M749 [666,66] in GT [646,48,33,35]）；不再边界。 |
| Calc `打印` | M687 3/3 → M698 0/3 → M740/M749 3/3 → M750 0/3 → M751/M752 3/3 | M698 回归 pred [1490,106]；平均 logits 集成恢复 [230,66] in GT；M749 2 模型 3/3；M750 pred [198,66] in GT 3/3 但 1.2s 点击后等待不足（pd_after 0.00124–0.00421 无反馈，restored 3/3）；M751/M752 2.0s 后 pd_after 2.382、pd_r ≤0.0014 3/3 严格。M752 Calc 查找与替换 t1 pd_r 0.10581 restored False（pred GT 3/3，目标 2/3 达标）。 |
| 通用反馈语义盲区 | operational ≠ 语义成功 | M733 图像/M738 帮助/M742 Qwen 错点击均“开窗或可恢复”但严格 0；M746–M752 严格评估依赖离线 GT/oracle，通用反馈只能判窗口/像素变化与可恢复性，不能证明语义正确。这是 H' 关键诚实边界。 |
| 任务/词表/路由范围 | 旧中文 vocab80 静态/菜单目标；6 应用 23 目标 | 非开放任务、不支持无词表/英文标签；M749/M752 路由为固定目标词专用策略（非学习路由器），仅用用户指令标签，不用 GT/窗口信息；Impress/Draw 屏幕训练分布见 M698/M737 标注；不宣称通用 GUI 已解。 |
| 环境瞬态 / 稳健性 | M750–M752 三次 partial；M752 修正有效但未全消除恢复阈值问题 | M750 慢速 LO 打印反馈等待不足；M751 Writer PDF t1 `window_not_found`（LO 启动 35s 超时 35.76s）、Impress 打印 t1 `window_not_foreground`（ensure_fg 单次失败）、Impress PDF t3 base 含外部向日葵远程桌面通知“向日葵远程控制 DESKTOP-H8IDHNV 正在远程桌面 2026/12/30 13:25:46 好的”而 restore 时消失 → pd_restore 3.82942 误判；M752 基线与恢复稳定性门（双截图 0.6s，pd>0.01 重试≤5）、LO 60s 超时、ensure_fg 重试≤3 使 `errors=[]`、tries 全 1；但 Writer PDF t2 pd_r 0.10635 + Calc 查找 t1 pd_r 0.10581 两处 0.05 阈值微超 → restored 67/69，仍差 1 未达 68。环境/时序瞬态未被完全消除，不能宣称通用稳健。 |
| 安全事件与清理 | M735 系统窗两次；M736–M752 guard 0/nonown 0 | M735 taskbar 误点打开 Windows 安全中心（hwnd 170002838），仅 WM_CLOSE 该窗口 + 桌面核对，随后 own 进程/temp PDF 清理；后加 universal client-area guard；M736–M752 所有套件 guard_violations=0、nonown_new=0；所有 live 脚本仅 kill_tree 自己启动进程、删除自己 temp profile/PDF、不触碰 explorer/GIMP/QGIS；截图/scratch 在 `artifacts/computer_use/m5v/`；训练不使用全桌面截图（无隐私污染）。 |
| 10¹⁰ parity | 未测 boundary | 本地无 10¹⁰ 权重 + 离线网络不可下载；8B 4-bit 仅本地可测对照；不使用 8B 结果冒充 10¹⁰；H' 目标中的 10¹⁰ 效果/成本对照无法在本机完成。 |

## 6. 声明与不声明
- **声明（有证据）**：
  1. 在离线 RTX 3060 上，冻结 **6×197,360=1,184,160 参数（≤10⁸，0 训练 ensemble/routing）** screenshot-only 中文 UI 定位集成 + 固定目标词路由（`打开`/`打印`/`媒体`→2 模型 394,720；其余 20→6 模型 1,184,160）+ 通用 client-area 几何护栏 + 通用窗口/像素反馈与可逆恢复，在 6 个真实开源应用、23 目标、69 live trials 单次会话（M749，749-ok）达到 **22/23 目标 ≥2/3 严格（95.65%）、66/69 严格（95.65%）、66/69 operational、69/69 restored（100%）、guard 0、nonown 0、infer 0.97–3.48s（median 2.95s）、1478.1s**；唯一边界 SumatraPDF 打印 0/3 strict 但 restored 3/3。
  2. 2 模型基线 M740（394,720 参数）在同 63 张截图/21 目标 live guarded 套件达到 **20/21 目标、60/63 严格（95.24%）、operational 60/63、restored 63/63、infer 0.76–0.98s、1162.1s**；在完全相同 63 张 base 截图/21 目标/同协议下显著优于本地 Qwen3-VL-8B-Instruct 4-bit NF4 零样本（最佳静态/live 1600×900 仅 **6/63（9.52%）、2/21 目标**；800×450 静态/live 1/63、0/21 目标）。
  3. 最小 6 模型效率路由 M750–M752（同一 6 冻结 checkpoint 并集 ≤10⁸，0 训练）证明 infer median 可降至 **1.23/0.93/1.08s（≤1.3s，较 M749 2.95s 快 2.4×/3.2×/2.7×）**，M751/M752 保持 22/23 目标；但三次均未同时满足 restored≥68 联合判据（69/66/67）→ 按 §5 停止 live 重试，保留为 partial 效率证据，不替代 M749。
  4. 参数/存储优势：并集 1,184,160 vs 8B 名义参数约 6,750× 小（2 模型分支约 20,300×）；6 个 checkpoint 文件 ~4.78MB vs 本地 Qwen 缓存 17.55GB 约 3,670× 小；live GUI 推理延迟按分支快约 **1.2–4×**（2 模型分支 ~0.97–1.06s vs Qwen 3.61s ≈3.4–3.7×；M749 全 trial median 2.95s ≈1.2×；M751 最小路由 0.93s ≈3.9× 但 partial）。
- **不声明**：
  - screenshot-only 通用 GUI 已解决（仅 6 个应用/23 个旧 vocab80 静态/菜单目标；固定非学习路由；Impress 拼写 side-effect 排除；Sumatra 打印仍 0/3）。
  - 10¹⁰ 效果/成本 parity 已测（本地无 10¹⁰ 权重，离线不可下载；8B 不等于 10¹⁰）。
  - live GUI 延迟 1/100（实际按分支约 1.2–4×；历史 M4 synthetic cell ~1/112 是独立小合成任务证据，不混写）。
  - 任意任务/任意标签/开放世界/全分辨率/全硬件通用；环境瞬态已完全消除；M752 达到联合判据（restored 67/69 差 1）。
  - 参数/存储统一 20,000× 优势（按并集/2 模型分支与 8B 参数/本地缓存分别精确表述；不将单 checkpoint 394,720 的 20,000× 套到并集 1,184,160 上）。
  - M749 66/69 严格被说成 69/69（Sumatra 打印 0/3 明确保留为边界）。
- **收口判断**：M749 为最终最佳完整结果；M740 为 2 模型基线及同输入对照源；M750–M752 为 partial 效率/blocker（§5 最小路由三连败停止）；10¹⁰ 为本地/离线 boundary 未测；H' 广义“screenshot-only 通用 GUI 达到 10¹⁰ 效果 + 成本 1/100”目标**未被证明达成**，本 capstone 只声明上述受限实测证据与诚实边界；不再重复最小路由 live 重试，除非出现新 lever（例如本地可用 10¹⁰ 权重、或新的通用语义反馈/数据路线）并重新预注册。

## 7. 复现/证据索引
- **最终最佳完整 live 结果（M749）**：`experiments/computer_use/m749_word_routed_ensemble_suite_v10_guarded.py` → `results/computer_use/m749_word_routed_ensemble_suite_v10_guarded.json` / `M749_RESULTS.md`（预注册 `M749_PREREG.md`）。
- **2 模型基线 & 同输入对照源（M740）**：`experiments/computer_use/m740_ensemble_full_suite_v6_guarded.py` → `results/computer_use/m740_ensemble_full_suite_v6_guarded.json` / `M740_RESULTS.md`（预注册 `M740_PREREG.md`）。
- **Qwen3-VL-8B 4-bit 公平对照（M741–M744）**：`experiments/computer_use/m741_qwen3vl8b_sameinput_m740_screens.py`、`m742_qwen3vl8b_live_sameprotocol.py`、`m743_qwen3vl8b_resolution_control.py`、`m744_qwen3vl8b_live_1600x900.py` → `results/computer_use/m741_qwen3vl8b_sameinput_m740_screens.json`、`m742_qwen3vl8b_live_sameprotocol.json`、`m743_qwen3vl8b_1600x900_sameinput.json`、`m744_qwen3vl8b_live_1600x900.json` / `M741`–`M744_RESULTS.md`（预注册 `M741_PREREG.md`–`M744_PREREG.md`）。
- **M746–M752 证据链**：
  - `experiments/computer_use/m746_6model_ensemble_suite_v7_guarded.py` → `results/computer_use/m746_6model_ensemble_suite_v7_guarded.json` / `M746_RESULTS.md`（`M746_PREREG.md`）
  - `experiments/computer_use/m747_word_routed_ensemble_suite_v8_guarded.py` → `results/computer_use/m747_word_routed_ensemble_suite_v8_guarded.json` / `M747_RESULTS.md`（`M747_PREREG.md`）
  - `experiments/computer_use/m748_word_routed_ensemble_suite_v9_guarded.py` → `results/computer_use/m748_word_routed_ensemble_suite_v9_guarded.json` / `M748_RESULTS.md`（`M748_PREREG.md`）
  - `experiments/computer_use/m749_word_routed_ensemble_suite_v10_guarded.py` → `results/computer_use/m749_word_routed_ensemble_suite_v10_guarded.json` / `M749_RESULTS.md`（`M749_PREREG.md`）
  - `experiments/computer_use/m750_minimal6_routed_suite_v11_guarded.py` → `results/computer_use/m750_minimal6_routed_suite_v11_guarded.json` / `M750_RESULTS.md`（`M750_PREREG.md`）
  - `experiments/computer_use/m751_minimal6_routed_suite_v12_guarded.py` → `results/computer_use/m751_minimal6_routed_suite_v12_guarded.json` / `M751_RESULTS.md`（`M751_PREREG.md`）
  - `experiments/computer_use/m752_minimal6_routed_suite_v13_guarded.py` → `results/computer_use/m752_minimal6_routed_suite_v13_guarded.json` / `M752_RESULTS.md`（`M752_PREREG.md`）
- **本 capstone 更新（M753）**：`results/paper/H_PRIME_CAPSTONE_20261230.md`（v2.0）、`results/paper/M753_PREREG.md`。
- **M754 后续离线阻塞仪诊断**：`experiments/computer_use/m754_sumatra_print_ood_offline_diagnosis.py` → `results/computer_use/m754_sumatra_print_ood_offline_diagnosis.json` / `M754_RESULTS.md`（预注册 `M754_PREREG.md`；0 训练/0 采集/0 live/桌面未触碰）；边界精确指标见 §5，主结果 M749 不变，下一步 M755 定向 SumatraPDF `打印` 新数据采集（新路线预注册，显式放弃 Sumatra holdout 口径）。
- **冻结 checkpoint（各 197,360 params，旧中文 vocab80）**：`artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m687_crop_v5.pt`、`policy_gui_ground_m689_crop_v5_seed1.pt`、`policy_gui_ground_m690_crop_v7.pt`、`policy_gui_ground_m693_crop_v8.pt`、`policy_gui_ground_m698_crop_v10.pt`、`policy_gui_ground_m702_crop_v11_dedup.pt`。
- **链式事件**：`GOAL_MILESTONES.md` v3.108–v3.171；`M5_REAL_GUI_REPORT.md` v3.126–v3.198；`M486_CLAIM_GAP_ANALYSIS.md` 2026-12-29/30 各条；`AUTONOMY_STATE.json` goal_metrics.general_gui_benchmark m717–m754。
- **安全清理记录**：M735（`M735_RESULTS.md` §1）；M752 robustness 记录见 `M752_RESULTS.md`；所有 live 脚本仅 `kill_tree` 自己启动进程、删除自己的 temp profile/PDF、不触碰 explorer/GIMP/QGIS；capture_uia 只读取 GT 与 Impress 模板关闭；截图/scratch 仅存 `artifacts/computer_use/m5v/`，不采集/训练全桌面截图。
