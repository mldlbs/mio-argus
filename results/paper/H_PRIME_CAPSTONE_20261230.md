# H' Capstone — 小参数 screenshot-only grounded policy + 通用环境反馈（6 应用 21 目标 live 闭环与本地 8B 公平对照）

> 日期：2026-12-30（M745，docs-only 里程碑 consolidation；0 训练/0 采集/0 live eval）
> 范围：非画布通用 GUI（VLC、LibreOffice Writer/Calc/Impress/Draw、SumatraPDF）；离线 RTX 3060 12GB + 34GB RAM；所有 live 结果来自真实桌面截图与真实应用进程，临时 profile/scratch 隔离、仅清理自己进程/temp 文件。

## 0. 一句话结论（claim）
冻结的 **394,720 参数**（2×197,360，≤10⁸）screenshot-only 中文 UI grounding 集成（M687+M698 平均 logits 热图）+ **通用 client-area 几何安全护栏** + **通用环境反馈**（新窗口 / Qt popup / float32 像素差 + Esc/WM_CLOSE 可逆恢复）在单次会话 **6 个真实开源应用、21 个目标、63 trials** live 闭环中达到 **20/21 目标 ≥2/3 严格成功、严格 60/63（95.24%）、operational 60/63、restored 63/63、guard_violations=0、nonown_new_windows=0、infer 0.76–0.98s/步**；同一批 63 张截图/21 目标上本地 **Qwen3-VL-8B-Instruct 4-bit NF4** 零样本在最佳已测条件（1600×900 + 同 live 协议）只有 **6/63（9.52%）、2/21 目标**（静态 1600×900 同为 6/63；800×450 静态/live 均 1/63），**关闭了下采样与静态/live 两项公平性争议**。参数/存储/显存占优约 **20,000×**（0.39M vs 8B；checkpoints 共 ~1.6MB vs 本地 Qwen 缓存 17.55GB）；但 **10¹⁰ 权重本地不可用且离线不可下载 → 10¹⁰ 效果与成本对照未测（boundary）**；live GUI 推理延迟仅快约 **4×**（0.98s vs 3.61s 中位），**不宣称 live GUI 延迟 1/100**。任务为旧 vocab80 静态/菜单目标，**不宣称 screenshot-only 通用 GUI 已解**。

## 1. 目标与假设（从 `AUTONOMY_STATE.goal_metrics.general_gui_benchmark.hypothesis_H_prime`）
- 10⁷–10⁸ grounded policy，screenshot-only 输入（通用 OCR only），通用反馈（rescreenshot diff/reversibility），跨应用混合训练，leave-one-app-out whole-app holdout（+ held-out version），same-input/protocol 对照本地 Qwen3-VL-8B 4-bit（8B；10¹⁰ 不可用 boundary）。
- Kill criteria：held-out app ≤ trivial baseline/~0；generic feedback 不能判定成功；8B ≥ small policy；10¹⁰ 不可用 → boundary only；同一动作 3 连败按 §5 换路。
- 当前证据下的逐项判定：
  - held-out app：**非 ~0**（M687/M698 显式 holdout 非 LO 应用 SumatraPDF 在 client 护栏下 `打开` 3/3 严格；`打印` 0/3 仍是边界）；但 M687 裸模型无护栏 M735 0/6（OOD 预测落底部任务栏/页面），护栏是必要的通用几何反馈修正。
  - generic feedback 语义边界：**确认存在**——像素差/可恢复反馈会把“错动作但开窗/可恢复”当 operational（M733 Draw 图像 0/3 严格但 operational 3/3；M738 VLC 帮助错菜单 operational 3/3 严格 0/3）；严格成功必须依赖离线 GT/任务状态 oracle。这是 H' 诚实边界。
  - 8B vs small policy：**small policy 显著领先**——同 63 截图/21 目标，M740 小集成 live strict 60/63（20/21 目标）vs Qwen 8B 4-bit 最佳 live 1600×900 6/63（2/21 目标）；800×450 静态/live 1/63。方向与 M676（8B 4-bit 0/40）一致。
  - 10¹⁰：本地无权重 + 离线不可下载 → **未测 boundary**；不用 8B 结果冒充 10¹⁰。
  - 3 连败换路：Impress `拼写` 0/6 后放弃（M731/M732）；SumatraPDF 路线 M735 0/6 后加 client-area guard 复测 M736 打开 3/3（不是机械重复）；M698 回归经诊断用集成解决。

## 2. 最好 live 结果：M740（`m740_ensemble_full_suite_v6_guarded.json` / `M740_RESULTS.md`）
- 策略：冻结 M687（197,360 params，77 屏/1876 train anns，35 epochs，train 255.1s，旧中文 vocab80）+ M698（197,360 params，97 屏=M679–M686+M696，2009 train anns，train 251.4s，同 vocab80；HOLDOUT_APPS 仍含 sumatrapdf）；**平均 logits** 滑窗热图（raw_max stride 128×96，cell 4px，512×288 crop）→ 2×197,360=**394,720 参数**；ensemble 0 训练（复用冻结 checkpoint）；离线 RTX 3060。
- 协议：单次会话 6 应用 21 目标×3=63 trials；决策不用 UIA/GT（Impress 模板模态关闭用主窗 UIA `关闭` 按钮）；所有应用点击前 `GetClientRect+ClientToScreen` 内缩 2px 掩码热图，仅 client 内点击；点击后通用反馈；Esc + 自己新窗 WM_CLOSE；恢复检查无自己新窗 + float32 `pd_restore<0.05`；点击前后可见顶层窗口快照检测非自己新窗；own kill_tree/temp profile/temp PDF 清理。
- 结果（0 训练/0 采集，live 1162.1s≈19.4min，infer 0.76–0.98s，trial 7.55–30.52s）：

| 应用 | 目标数 | 目标达标 | 严格成功 | operational | restored | 关键说明 |
|---|---:|---:|---:|---:|---:|---|
| VLC | 6 | 6/6 | 18/18 | 18/18 | 18/18 | 媒体/视图/工具/播放/播放列表/字幕，pd_r 0.0331–0.0418 |
| Writer | 3 | 3/3 | 9/9 | 9/9 | 9/9 | 查找与替换/打印/拼写，pd_r 0.0008–0.0027 |
| Calc | 5 | 5/5 | 15/15 | 15/15 | 15/15 | 含打印预览 3/3 恢复（M698 单模型回归 0/3 被集成修复），pd_r ≤0.0029 |
| Impress（M687 未见） | 2 | 2/2 | 6/6 | 6/6 | 6/6 | PDF/打印；模板模态主窗 UIA 关闭 6/6；M687 未见应用零样本 |
| Draw（M687 未见） | 3 | 3/3 | 9/9 | 9/9 | 9/9 | PDF/打印/图像 9/9；图像 raw [1390,1410] 被 client 掩码纠正到 [662,66] in GT |
| SumatraPDF（显式 holdout，非 LO） | 2 | 1/2 | 3/6 | 3/6 | 6/6 | 打开 3/3 严格（raw [1234,1410]→masked [18,38] in GT [2,26,28,26]，#32770 打开，pd_r 0.0005–0.0026）；**打印 0/3 唯一未达标**（pred [630,50] vs GT [30,26,28,26]，pd_after<0.01 无反馈） |
| **合计** | **21** | **20/21** | **60/63（95.24%）** | **60/63** | **63/63** | **pred_in_client 63/63，guard 0，nonown 0** |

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
| **M740** | **2×197k 集成修复 Calc 预览同时保 Draw 图像：20/21 目标、60/63 严格、restored 63/63、guard 0（当前最佳）** | `m740_ensemble_full_suite_v6_guarded.json`, `M740_RESULTS.md` |
| M741–M744 | Qwen3-VL-8B 4-bit 公平对照：静态/live 800×450 1/63（0/21 目标）；静态/live 1600×900 6/63（2/21 目标：VLC 媒体 3/3 + Sumatra 打开 3/3）；live 1600×900 operational 58/63、restored 61/63、refusals 0、guard 0、infer 中位 3.61s、1358.8s | `M741`–`M744` JSON/MD |

## 4. 本地 Qwen3-VL-8B-Instruct 4-bit 公平对照（M741–M744）
- 模型：本地 HF 缓存 `Qwen3-VL-8B-Instruct` 4-bit NF4（8B，**不是 10¹⁰**；缓存 17.55GB；M667 记录加载内存 6.75GB；M741 加载 21.9s/1600×900 11.9s）。离线 `HF_HUB_OFFLINE=1`/`TRANSFORMERS_OFFLINE=1`。
- 同一批 63 张 M740 base 截图、同 21 目标/同 prompt/同 greedy max_new_tokens=12：

| 实验 | 输入/协议 | 严格/命中 | 目标达标 ≥2/3 | operational / restored | infer 中位 | 备注 |
|---|---|---:|---:|---|---:|---|
| M741 Qwen 8B | 800×450 静态 | 1/63（1.59%） | 0/21 | — | 1.31s | 仅 VLC 视图 r3 |
| M742 Qwen 8B | 800×450 live 同协议 | 1/63（1.59%） | 0/21 | 31/63 / 52/63（拒 8） | 1.36s | y 预测超屏 ~3052–3066 被拒绝 |
| M743 Qwen 8B | 1600×900 静态（4×像素） | 6/63（9.52%） | 2/21 | — | 3.61s | VLC 媒体 3/3 + Sumatra 打开 3/3；无 OOM fallback |
| **M744 Qwen 8B** | **1600×900 live 同协议** | **6/63（9.52%）** | **2/21** | **58/63 / 61/63** | **3.61s** | 与 M743 命中完全一致；Writer 2 trial 错点击恢复失败（own temp profile） |
| **M740 小集成** | **全分辨率滑窗 live guarded** | **60/63（95.24%）** | **20/21** | **60/63 / 63/63** | **0.76–0.98s** | 394,720 参数，guard 0，nonown 0 |

- 公平性结论：下采样（800→1600）影响 Qwen（1→6/63），但即使最佳已测 1600×900 + 同 live 协议，8B 4-bit 仍只有 6/63（2/21 目标），小集成 60/63（20/21 目标）；静态 1600×900 与 live 1600×900 命中一致，静态不能解释为低估。
- 速率：小集成 0.76–0.98s vs Qwen 1600×900 3.45–4.33s（约 4× 快）；参数/存储/显存约 20,000× 小；训练 0（ensemble 复用两冻结 197k checkpoint；校验单个训练约 250s）；**不宣称 live GUI 成本 1/100**；历史 M4 synthetic cell cost_ratio ~1/112（M135：170ms vs 19,089ms 同会话校准）为独立小合成任务证据，不与本 live 结果混写。
- 10¹⁰：本地无权重 + 离线 → 10¹⁰ 效果/成本对照未测 boundary；kill criterion “8B ≥ small policy” 未被满足（8B 远低）；10¹⁰ 部分按 boundary 记录，不冒充。

## 5. 已知边界（不含糊）
| 边界 | 结果 | 诊断/证据 |
|---|---|---|
| SumatraPDF `打印` | 0/3 严格（当前 21 目标套件唯一失败） | GT [30,26,28,26]；M687 [90,34]、M689 [358,22]、M693 [38,14]、M698 [406,50]、M702 [38,14]、M740 集成 [630,50]，均不在 GT；保存 base 图 cross-checkpoint GT logits -4.6 至 -10.4，OOD 边界 |
| VLC `帮助` | 0/3 严格 | M687 pred [142,38]/M698 [90,34] vs GT [388,23,57,22]；错菜单但 restored（operational 3/3 掩盖语义错）；**离线 6-checkpoint 候选检查发现 m689/m702 掩码预测 [418,34] in GT，均值集成 [418,34] in GT（待 M746 live 验证，不先计入）** |
| Writer `直接导出为 PDF` | 0/3 严格 | M687 [946,66]、M698 [942,66] vs GT [144,48,33,35]；pd_restore 0.148–0.150 未恢复（错点击持久 UI 变化）；**离线 6-checkpoint 候选检查 m689 [166,66]/m693 [162,70]/m702 [162,66] in GT、均值 [162,66] in GT（待 M746 live 验证）** |
| Impress `拼写` | 0/6 严格 | 拼写流程持久改变右侧格式/布局属性（16:9屏幕→用户、布局+1行，pd_restore 0.551–0.552），Esc×2/WM_CLOSE 无法还原；已按 §5 放弃 |
| Draw `图像` | M687 0/3 → M698/M740 3/3 | 97 屏模型 + client 掩码修复（raw [1390,1410]→[662,66] in GT [646,48,33,35]） |
| Calc `打印预览` | M687 3/3 → M698 0/3 → M740 3/3 | M698 回归 pred [1490,106]；平均 logits 集成恢复 [230,66] in GT |
| 通用反馈语义盲区 | operational ≠ 语义成功 | M733 图像/M738 帮助/M742 Qwen 错点击均“开窗或可恢复”但严格 0；严格 GT 必要 |
| 任务/词表范围 | 旧中文 vocab80 静态/菜单目标 | 非开放任务、不支持无词表/英文标签；Impress/Draw 屏幕训练分布见 M698/M737 标注 |
| 安全事件 | M735 系统窗两次 | taskbar 误点打开 Windows 安全中心；仅 WM_CLOSE 该窗口 + 桌面核对；之后 universal client-area guard 使 M736–M740/M744 `guard_violations=0`、`nonown_new=0` |

## 6. 声明与不声明
- 声明：在离线 RTX 3060 上，冻结 394,720 参数 screenshot-only 中文 UI 定位集成 + 通用 client-area 几何护栏 + 通用窗口/像素反馈/可逆恢复，可在 6 个已安装开源应用、21 目标、63 live trials 单次会话达到 20/21 目标、60/63 严格（95.24%）、60/63 operational、63/63 restored、infer 0.76–0.98s；远优于本地 Qwen3-VL-8B-Instruct 4-bit 同输入同协议同 1600×900 公平基线（6/63，2/21 目标）；0 训练 ensemble，checkpoint 共 ~1.6MB。
- 不声明：screenshot-only 通用 GUI 已解决；10¹⁰ 效果/成本 parity 已测；live GUI 延迟 1/100；任意任务/任意标签/开放世界可用；全硬件/全分辨率通用。10¹⁰ 为离线不可用未测 boundary；live GUI 延迟优势约 4×，参数/存储优势约 20,000×；cost 1/100 仅历史 M4 synthetic cell 独立成立（~1/112）。
- 下一候选（M746，未执行，不计入本报告结果）：6-checkpoint 均值集成（M687+M689+M690+M693+M698+M702，6×197,360=1,184,160 params ≤10⁸，0 训练）在 23 目标（M740 21 + VLC 帮助 + Writer PDF）×3=69 trials 单次 live guarded 套件验证——离线保存 base 图掩码诊断显示其可命中 Writer PDF [162,66] in GT [144,48,33,35] 与 VLC 帮助 [418,34] in GT [388,23,57,22]；若 live 通过可望达 22/23 目标、66/69 严格（Sumatra 打印仍 OOD 边界）。

## 7. 复现/证据索引
- 最佳 live 结果：`experiments/computer_use/m740_ensemble_full_suite_v6_guarded.py` → `results/computer_use/m740_ensemble_full_suite_v6_guarded.json` / `M740_RESULTS.md`（预注册 `results/paper/M740_PREREG.md`）。
- 8B 公平对照：`m741_qwen3vl8b_sameinput_m740_screens.py`、`m742_qwen3vl8b_live_sameprotocol.py`、`m743_qwen3vl8b_resolution_control.py`、`m744_qwen3vl8b_live_1600x900.py` 及对应 JSON/MD/PREREG。
- 链式事件：`GOAL_MILESTONES.md` v3.108–v3.162；`M5_REAL_GUI_REPORT.md` v3.126–v3.189；`M486_CLAIM_GAP_ANALYSIS.md` 2026-12-29/30 各条；`AUTONOMY_STATE.json` goal_metrics.general_gui_benchmark m717–m745。
- 安全清理记录：M735（`M735_RESULTS.md` §1）；所有 live 脚本仅 `kill_tree` 自己启动进程、删除自己的 temp profile/PDF、不触碰 explorer/GIMP/QGIS；capture_uia 只读取 GT 与 Impress 模板关闭。
