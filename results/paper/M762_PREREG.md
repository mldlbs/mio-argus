# M762 预注册（Notepad++ 独立英文词表专家 checkpoint 离线训练+离线评估；0 采集/0 live/desktop-free；1 GPU train ≤90min）

> 日期：2026-12-30（M761 采集后，状态 next_action = M762；运行开始 20:08:53 距 last_run 2026-12-30T19:48:37 = 20m16s ≥20min；防抖动已过；开跑前 `nightly_audit.py --fast` 需 crop_fit/label_health PASS；预算 今日 train 1 run/4.42min、collect 3，本轮 0 采集/0 live）
> 背景：M761 761-capture-ok（40 唯一 2560×1440 NPP 屏/1932 UIA GT 标注/186 规范标签/19-19 关键标签含 Replace All；独立 `m761_npp_vocab.json` V_NPP=80；旧中文 vocab80/旧 7 checkpoint/M758 路线未改）。M760 规划 NPP 第 7 个开源 app 分阶段路线；M762 离线训练 NPP 专家 checkpoint 并离线评估，不 live、不采集、不动桌面。

## 1. 要产出的命名文件
- `results/paper/M762_PREREG.md`（本预注册）
- `experiments/computer_use/m762_npp_expert_crop_v1.py`（离线训练+离线评估脚本；不 import pyautogui/win32，不启动应用/桌面）
- `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m762_npp_v1.pt`（NPP 专家 checkpoint，GuiGroundV5(V=80)=197,360 params ≤10⁸）
- `results/computer_use/m762_npp_crop_v1.json`（训练配置/loss/时间 + 离线评估逐 label/逐实例指标 + 判定）
- `results/computer_use/M762_RESULTS.md`
- 更新：`GOAL_MILESTONES.md`（v3.179）、`M5_REAL_GUI_REPORT.md`（v3.206）、`M486_CLAIM_GAP_ANALYSIS.md`、`AUTONOMY_STATE.json`（v1022；预算 train_runs_today 1→2、train_minutes_today 4.42→实际；collect 保持 3）

## 2. 数据 split（显式无泄漏）
- 词表：`results/computer_use/m761_npp_vocab.json` 的独立 **V_NPP=80**（与旧 vocab80 完全独立；旧 7 checkpoint/M758 路线不动）；`vmap` 从该 manifest vocab 构造并断言 V=80。
- **训练集**：M761 `m761_npp_dataset.json` 中 **docs 1–3 = 30 screens** 的所有 V_NPP 匹配标注（实际统计 1131 行、79 个唯一标签；每 epoch 抽 min(1400, len)=1131 行）；screens 截图均 2560×1440；labels 经 `M687.norm_label` 过滤只保留 V_NPP。
- **留出评估集（eval-only，不入训练）**：
  1. M761 `doc04` 10 screens（main/6 menus/replace/find/preferences）；
  2. 既有 **M696 Notepad++ 4 screens**：`notepadpp_main`、`notepadpp_replace_dialog`、`notepadpp_menu_Settings`、`notepadpp_preferences_dialog`（`artifacts/computer_use/m5v/noncanvas_ground/m696_screens/`；M696 real_dataset.json 的 NPP annotations）；**不入训练**；脚本逐条 assert eval 截图路径不在训练截图集合中；标签按 `M687.norm_label` + V_NPP 过滤。
- 合计 eval 14 screens（doc04 10 + M696 4）；不修改任何旧数据集/旧结果。

## 3. 训练配方（精确 M698 同构，仅换 NPP V_NPP 词表与数据；1 GPU run ≤90min）
- 模型：`M687.GuiGroundV5(V=80)`，**197,360 params**（断言；≤10⁸）；输入 2560×1440 RGB，crop 512×288，cell 4px（与 M687/M698/M756 一致）。
- 超参：EPOCHS=35，BATCH=32，Adam LR=1e-3，SEED=0（torch/numpy/random 固定），POS_W=20.0，MAX_TRAIN_ANN_PER_EP=1400，`M687.sample_crop_aug` + `aug_batch` 温和增广，loss `binary_cross_entropy_with_logits(sel, M687.boxes_to_target(bb), pos_weight=20)`；每 epoch 从 train_s 抽 min(1400,len) 行（此处 1131，全量无放回），crop-aug、shuffle、mini-batch；无额外 trick；0 采集/0 live/desktop untouched；1 GPU run 预计 ~4–6min（若 >90min 记录并停）。
- 输出 checkpoint：`policy_gui_ground_m762_npp_v1.pt`（state_dict/vocab=V_NPP/vocab_map/arch/n_params/epochs/batch/lr/version='m762_npp_crop_v1'/split info）；记录 loss_history、train_seconds、elapsed、train screens/annotations/labels。

## 4. 离线评估协议（仅读保存截图，0 live/0 桌面）
- 全屏滑窗与 M749/M736/M754 精确一致：2560×1440 RGB、512×288 crop、raw_max stride x=128/y=96、cell 4px、grid 640×360、221 positions；对每个 (eval screen, target label) 用 NPP checkpoint 计算该 label 的 logit heat map。
- **NPP mask 说明**：M761 实测 `GetClientRect+ClientToScreen` client_rect=[2,45,2558,1390]（排除 NPP 原生菜单栏，菜单栏 GT 在 y=23–42）；为使 NPP 菜单栏目标可见，评估 mask 采用 **`[2,0,2558,1390]`**（client_rect 向上扩到 0，含NPP title/menu bar；仍排除任务栏/底边/左右边框；raw sliding 不变）；该 NPP mask 仅用于本 NPP 专家评估，不改旧 M758 路线/mask。
- 评估目标标签与实例（held-out 14 screens 中 GT 出现者）：
  - **Key menu labels（6）**：`File`、`Edit`、`Search`、`View`、`Settings`、`Tools`；每 held-out 屏若 GT 含该 label 则形成一个 (screen,label) 实例；预计 doc04 10 屏各 6 ×? + M696 3 屏各6 = **78 实例**（File/Edit/Search/View/Settings/Tools 各 13 屏；若实际略有差异以数据统计为准）。
  - **Replace dialog labels（6）**：`Replace All`、`Find Next`、`Replace`、`Close`、`Find what:`、`Replace with:`；在 held-out 的 2 张 replace_dialog 屏（M761 doc04 replace_dialog + M696 replace_dialog）上评估（`Replace All` 2 屏实例）；同屏同 label 多 GT rect 时取并集 GT 区域。
- 指标：每 (screen,label) 计算 masked top1（xy/logit/in_gt 并集）、GT 最佳 logit/rank/margin、top-20 命中；汇总：
  - key menu **overall hit rate** = hits / all key-menu instances（目标 ≥80.0%）；同时报告每个 key label 的 hits/n 作为诊断（目标每 label ≥70%）；
  - `Replace All` 在 held-out replace 屏上 hits / n（n=2；判据 ≥2/3 → 需 2/2 命中）；同时报告其余 replace 标签；
  - 失败实例列表（pred xy、gt rects、rank、margin）。
- 不修改旧 checkpoint/M758 路线；不宣称 NPP 为 held-out 泛化（NPP 是 in-domain 新 app 训练后评估；M696/doc04 仅为留出截屏评估）。

## 5. 判据
- **762-ok**：
  1. 训练完成且 `train_seconds ≤ 5400s`（单次 ≤90min）；checkpoint params=197,360 ≤10⁸；0 采集/0 live/桌面未触碰；开跑前 `nightly_audit.py --fast` crop_fit/label_health PASS；`check_status_numbers` 通过；命名文件 commit/push unpushed0；
  2. **Key menu 判据**：held-out key menu overall top1 hit rate **≥80.0%**（预计 78 实例；每 key label 报告 hits/n，诊断 ≥70%）；
  3. **Replace All 判据**：held-out replace 屏 `Replace All` top1 **≥2/3**（2 屏需 2/2）；
  4. JSON/MD 完整记录训练/评估/失败；旧 M758 主结果/路线不变。
- **762-partial/negative**：训练失败/>90min；或 key menu overall <80%；或 Replace All <2/3（2屏未全中） → 记录 partial/negative，**不进入 live**，不重复相同配方盲目再训（按 §5 换路/降级：更多 NPP 屏/数据增强/微调配方新预注册；不达则 M765/multi-step 路线暂缓）；M758 主结果不变；不宣称 NPP 已 live 可用或通用 GUI 已解；10¹⁰ 离线 boundary 不变。
- 若 **762-ok**：下一 M763 预注册 NPP screenshot-only guarded live 套件（5 可逆菜单 File/Edit/Search/View/Settings ×3=15 trials；NPP mask 需含菜单栏，安全 click 仅 own NPP；判据草案 ≥4/5 目标、strict≥13/15、restored≥14/15、guard0、nonown_other0；0 训练/0 采集；M763_PREREG 细化）；再后续 M764 7 应用 28 目标。

## 6. 边界
- 仅离线训练/离线评估已有保存截图；不采集/不 live/不桌面；不触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置；不修改旧结果 JSON/MD；不删除用户数据。
- NPP 是第 7 个开源应用的 in-domain 新专家路线（非 held-out 泛化证明）；旧 M758（6 应用/23 目标）主结果与路线保持不变；10¹⁰ 本地不可用/离线未测 boundary 不变；广义 H' 未证明。
- 预算：1 次 GPU 训练 run（预计 ~4–6min ≤90min，0 采集/0 live；今日 2026-12-30 train 1 run/4.42min → 1→2 runs，collect 保持 3，cap unlimited）。
