# M762 结果：Notepad++ 独立英文词表专家 checkpoint 离线训练+离线评估 **partial（未达 762-ok：训练完成 1 GPU run 180.8s≈3.01min，197,360 params ≤10⁸；0 采集/0 live/桌面未触碰；但 key menu held-out top1 52/78=66.67% <80%；Replace All 2/2=100% 达标；其它 Replace 对话框标签/菜单 File/Search/View 弱；不进入 live，M758 主结果不变；下一步 M763 离线失败诊断 + recipe v2/新数据预注册）**——首轮运行在训练完成后因聚合代码 `KeyError: 'metrics'` 崩溃（181.3s，无 JSON；未 live/未采集），修复聚合 bug 后同配方重训 180.8s 完整产出；今日 2 次 GPU train（+M756=3 runs，约 10.46min；§7.1 当日 3 次训练上限已达，后续仅离线分析/文档，不再训练）

> 日期：2026-12-30（M761 采集后，状态 next_action = M762；运行开始 20:08:53 距 last_run 2026-12-30T19:48:37 = 20m16s ≥20min；开跑前 `nightly_audit.py --fast` 20:10 crop_fit/label_health PASS、无并发训练）
> 成本：**2 次 GPU 训练 run**（首轮崩溃 run 181.3s≈3.02min 无有效 JSON + 修复后 canonical run 180.8s≈3.01min；合计 362.1s≈6.04min；今日 2026-12-30 train_runs_today 1→3（含 M756）、train_minutes_today 4.42→10.46min / cap600；**0 采集**（collect 保持 3）、**0 live/桌面未触碰**；canonical run 总 220.1s 含 eval 37.0s）；未修改旧 vocab80/旧 7 checkpoint/M758 路线/旧结果 JSON。
> 证据：`experiments/computer_use/m762_npp_expert_crop_v1.py` → `results/computer_use/m762_npp_crop_v1.json`；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m762_npp_v1.pt`（796,261 bytes）；预注册 `results/paper/M762_PREREG.md`。

## 1. 数据 split（显式无泄漏）与训练
- 词表：独立 `m761_npp_vocab.json` **V_NPP=80**（旧中文 vocab80/旧 7 checkpoint/M758 路线完全独立未改）；`vmap` 构造断言 V=80。
- **训练集**：M761 docs 1–3 = **30 screens**，V_NPP 匹配标注 **1131 行**（实际每 epoch crops=1121，因 `sample_crop_aug` 对部分边缘/框返回 None）、79 个唯一标签；每 epoch min(1400,1131)=1131 行全部采样；screens 截图 2560×1440。
- **留出评估集（eval-only，不入训练，脚本 assert 无泄漏）**：M761 doc04 10 screens（main/6 menus/replace/find/preferences）+ M696 Notepad++ 4 screens（main/replace_dialog/menu_Settings/preferences_dialog）共 **14 screens**；每屏标签按 `M687.norm_label` + V_NPP 过滤；训练截图集合与 eval 截图路径 resolve 后无交集。
- 模型/配方：`M687.GuiGroundV5(V=80)` **197,360 params ≤10⁸**（断言）；M698 配方 35 epochs、batch32、Adam lr1e-3、seed0、POS_W20、MAX_TRAIN_ANN_PER_EP=1400、M687 mild aug、BCEWithLogits；loss BCE epoch1 **0.26964** → epoch35 **0.02540**；canonical train_seconds **180.8s≈3.01min**（首轮 181.3s 崩溃 no JSON）；0 采集/0 live/desktop untouched。
- **首轮崩溃（诚实记录）**：首次运行在训练+eval 完成后聚合函数误用输入 pair 行（缺 `metrics` 键）抛 `KeyError: 'metrics'`，未写 JSON；未进入 live/采集；随后修复聚合行（用 `per_pair` 行）并按同一配方重训/重评，canonical JSON 以上述 180.8s run 为准；首轮 checkpoint 被覆盖，不计结果。

## 2. 离线评估（仅读保存截图；NPP mask [2,0,2558,1390] 含菜单栏；M749/M736 精确滑窗）
- 评估对：14 held-out screens → **90 (screen,label) 实例**：key menu 6 标签×13 屏=**78**（File/Edit/Search/View/Settings/Tools 各 13）；replace_dialog 6 标签×2 张 replace_dialog 屏（doc04 replace_dialog + M696 replace_dialog）=**12**；其中 **Replace All 2 实例**。
- 协议：2560×1440 RGB、512×288 crop、raw_max stride 128×96、cell 4px、grid 640×360、221 positions；mask `[2,0,2558,1390]`（M761 client_rect=[2,45,2558,1390] 上扩 top→0 包含 NPP 原生菜单栏 GT y=23–42；raw sliding 不变；仅 NPP 评估用，不改旧 M758 mask/路线）；同屏同 label 多 GT rect 取并集；M754 `_metrics` 计算 top1/GT best/rank/margin/top-k。

### 2.1 Key menu（held-out 78 实例）
| key label | hits/n | hit_rate | GT rank median | GT margin median | 诊断 |
|---|---:|---:|---:|---:|---|
| Edit | **13/13** | 100% | 1.0 | 0.0 | 稳定 |
| Settings | **12/13** | 92.31% | 1.0 | 0.0 | 强 |
| Tools | **11/13** | 84.62% | 1.0 | 0.0 | 较强 |
| View | **7/13** | 53.85% | 1.0 | 0.0 | 弱（失败屏 pred 偏到编辑区/邻近菜单） |
| Search | **6/13** | 46.15% | 2.0 | -0.4045 | 弱（邻近混淆、菜单打开时更差） |
| File | **3/13** | 23.08% | 2.0 | -0.5997 | 很弱（菜单左边缘/邻近混淆，pred [394,26] 等） |
| **合计** | **52/78** | **66.67%** | — | — | **<80% 判据 → key_ok=False** |

- 失败样本（`result.key_menu.failures`）：File 主屏 pred [394,26] vs GT [0,23,33,19] rank2 margin -0.0868（近但错）；File in menu_File pred [138,118] rank3 margin -0.8357；Search in menu_File pred [90,394] rank2 margin -0.8143；View in menu_File pred [146,126] rank2 margin -0.0399；Tools in main pred [570,86] rank2 margin -0.2509；多在菜单打开状态/邻近菜单标签混淆，局部信号弱（rank 2–6, margin -0.04 至 -2.70）而非完全无信号。

### 2.2 Replace 对话框标签（held-out 2 张 replace_dialog 屏，12 实例）
| label | hits/n | hit_rate | GT rank median | GT margin median | 说明 |
|---|---:|---:|---:|---:|---|
| **Replace All** | **2/2** | **100%** | 1.0 | 0.0 | **判据 ≥2/3 达成**（2/2） |
| Find Next | 0/2 | 0% | 3.5 | -0.4731 | rank 3–4，近但非 top1 |
| Replace with: | 0/2 | 0% | 4.5 | -0.4555 | rank 4–5，近但非 top1 |
| Find what: | 0/2 | 0% | 58.0 | -0.5290 | rank 高/字段框并集歧义 |
| Replace | 0/2 | 0% | 9.0 | -3.6722 | 同屏多 GT rect（tab+button/toolbar）且 pred 偏 |
| Close | 0/2 | 0% | 29.0 | -3.7938 | 同屏多 Close/工具条歧义，pred 偏 |
| **replace_dialog 合计** | **2/12** | **16.67%** | — | — | 仅 Replace All 达标；其它弱 |

### 2.3 判定
- `762-ok` 判据：train_seconds≤5400（180.8s PASS）、params=197,360≤10⁸（PASS）、0 采集/0 live/desktop untouched（PASS）、audit gate PASS、key menu overall top1≥80%（实际 **52/78=66.67% FAIL**）、Replace All top1≥2/3（实际 **2/2=100% PASS**）→ **verdict 762-partial**。
- **M762 是 NPP 新路线首次离线尝试的负/部分结果**：训练与 Replace All 成功，但 key menu（尤其 File/Search/View）未达 80%；**不进入 NPP live（M763 live 暂缓/不执行）**；不宣称 NPP 可用或通用 GUI 已解；按 §5 第一次失败先诊断/改配方，不盲目重复同配置。
- **预算**：2 次 GPU train run（181.3s+180.8s≈6.04min），0 采集/0 live；今日 train_runs_today=3（含 M756）、train_minutes_today≈10.46min（cap600）；**§7.1 当日训练 ≥3 次已达上限：今日不再训练**（只可分析/评测零训练/写作）；M758 主结果/路线不变；旧 vocab80/旧 7 checkpoint 未改；10¹⁰ 离线 boundary 不变。

## 3. 下一步（M763：离线失败诊断 + recipe v2/新数据预注册；docs/offline，0 训练/0 采集/0 live；不违反今日训练上限）
- **M763（下一轮，docs/offline only；0 train/0 collect/0 live）**：
  1. **离线失败诊断**（读已保存 M762 JSON/M761/M696 数据；不训练）：逐状态/逐 label 分析 File/Search/View 失败与菜单打开状态遮挡/邻近混淆；检查 M761 训练标注中 File 位于 x=0 边缘（crop 采样/边界截断）、各 label 正样本/负样本比例、Replace/Close 多 GT rect 歧义（tab+button/toolbar/menu duplicates）、Find what: 双 ComboBox/Edit 并集干扰；量化 M762 预测偏置/rank 分布（File rank median2 margin -0.60；View/Search 近失；Edit/Settings/Tools 强）。
  2. **写出 M764_PREREG.md（recipe v2/data v2）**：拟议改动（在预注册中选定并写明）——例如：(a) 新采更多 NPP screens（M761b 采集：额外不同文档/滚动/换主题/不同 tab 数/菜单打开/不同窗口状态，目标 ≥24 新屏；用新屏做 held-out 而不是 M696，避免 eval 与旧 M696 布局歧义）；(b) 训练数据加入 M696 NPP 4 屏（若新采集屏作为 eval，不再用 M696 eval，消除 eval-only 泄漏歧义）；(c) 训练配方 v2：延长 epochs（如 70）或分阶段训练+更低 LR，增加 menu-bar 邻近负样本/边缘裁剪 padding（对 x=0 边缘 box 做 padding crop），对 hard labels（File/Search/View）平衡采样/过采样；(d) 评估定义修正：Replace/Close 等只取任务按钮主 GT rect（或明确多 rect 命中规则），Find what:/Replace with: 取 Edit 主 rect 而非 ComboBox+Edit 并集；仍保持 key menu overall≥80% + Replace All≥2/3 主判据；(e) 新训练日执行 1 GPU run ≤90min；0 采集/0 live（采集若需另写 M764/M765 预注册并单独计预算）；旧 M758 主结果/路线不变；失败则记录 negative/换路；不宣称 NPP 已 live 可用；10¹⁰ 离线 boundary 不变。
  3. 输出 `results/computer_use/M763_DIAGNOSIS.md`（或 `M763_RESULTS.md`）+ `M764_PREREG.md` + 同步 GOAL v3.180/report v3.207/M486/state v1023；0 训练/0 采集/0 live；check_status_numbers + 命名 commit/push。
- 若 M763 发现无可行 recipe/data 改动（或 NPP 路线成本过高），按 §5 记录 blocker 并回到已成立 M758 主结果/其他 lever；不重复 M762 同配方。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M762 NPP 专家离线训练+评估 **partial**（PASS：train 180.8s≤5400、197,360 params≤10⁸、0采集/0live/桌面未触碰、audit PASS、Replace All 2/2=100%≥2/3、loss0.26964→0.02540；FAIL：key menu 52/78=66.67%<80%；Edit 13/13、Settings 12/13、Tools 11/13 强；View 7/13、Search 6/13、File 3/13 弱；replace 其它标签 0/2；replace_dialog 总2/12）；首轮训练后聚合 KeyError 崩溃（181.3s 无 JSON）→修复后重训 canonical 180.8s（2 次 GPU train 合计≈6.04min；今日 train_runs=3，§7.1 当日不再训练）；**不进入 live**，M758 主结果/路线不变；下一步 M763 离线失败诊断 + recipe v2/新数据预注册（0训练/0采集/0live） |
