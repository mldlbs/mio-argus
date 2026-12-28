# M677 结果：程序化非画布 GUI 合成渲染器 + 107,249 参数 screenshot-only 定位模型 **677-ok（验收未达 / 真实迁移近零）**——合成 holdout top1-in-box **217/500=0.434**（目标 ≥0.70 未达）；M676 真实应用零样本迁移 **3/93=0.032**（holdout 0/10；命中均为近左上角固定格巧合），随机面积下界 0.00045；1 次训练 141.9s、0 采集

> 日期：2026-12-28（用户要求通用 GUI 超越画布/记事本；M676 已建 13 真实截图/890 UIA 框 + Qwen3-VL-8B 零样本 0/40）　预注册：`M677_PREREG.md`（677-ok = 渲染器+训练+评估+JSON/MD+check_status_numbers；参考验收：合成 ≥0.70 且真实 >2×随机下界）
> 成本：**1 次训练**（train 141.9s = 2.37 分钟；render 47.5s；总 195.4s）；0 采集；GPU；107,249 参数（<10⁸）；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m677.pt`（gitignored）；合成数据/图 `artifacts/computer_use/m5v/synth_gui/m677/`（gitignored）。

## 1. 设置（`experiments/computer_use/m677_synth_gui_ground.py` → `results/computer_use/m677_synth_gui_ground.json`）
- 合成渲染器：512×288 RGB、16 比例、4 主题、标题栏/菜单栏/下拉/对话框/按钮/输入框/复选/列表/标签，46 词中英文词表（文件/编辑/…/取消/确定/… + File/Edit/…/Cancel/OK/…），每图 8–16 控件精确框；train 3000 图（按词表均衡目标）、holdout 500 图。
- 模型 `GuiGroundNet`（107,249 参数）：4 层 stride2 CNN（512×288→32×18）+ 目标词 Embedding(46,32) 广播拼接 → 3×3 conv → 32×18 热图；高斯中心目标（σ=1 cell=16px）；BCEWithLogits、Adam lr1e-3、batch64、25 epochs、seed0。
- 首跑因 listitem 词表只有 2 词、`random.sample(k=2..4)` 越界在渲染阶段失败（0 训练）；修正 `k=min(len(pool), ...)` 后重跑（仅 1 次实际训练）。

## 2. 结果
| 评估 | 指标 | 结果 |
|---|---|---:|
| 训练曲线 | BCE | 0.14076(ep1)→0.04469(5)→0.03894(10)→0.03243(15)→0.03004(20)→**0.02861**(25)，仍下降未收敛 |
| **合成 holdout 500** | top1-in-box | **217/500 = 0.434**（预注册参考 ≥0.70 未达） |
| **M676 真实应用零样本迁移**（13 截图→512×288，GT 框×0.2；词表匹配 93 条） | top1-in-box | **3/93 = 0.0323**（随机面积占比下界 0.00045；holdout SumatraPDF+Explorer **0/10**；train_apps 3/83=0.0361） |
| 真实命中分析 | — | 3 条命中（Notepad++ `Edit`、LibreOffice Writer `文件(F)` ×2）预测均为近 (8,8) 左上角格，仅因菜单栏控件位于顶部窄条而巧合落入 GT 框，**不是真实语义定位** |

- 失败原因诊断：①目标词条件化弱（embedding 广播拼接，模型更多学位置/布局先验），合成 0.434；②cell=16px 目标框高度 18–24px（真实缩放后仅 3–8px），argmax cell 中心粒度不足；③合成外观/字号/缩放与真实 2560×1440 桌面差距大（真实 512 缩放后中文/小控件文字仅 2–3px）。
- **诚实边界**：验收未达（合成 0.434<0.70；真实零样本接近随机/巧合）；模型小、数据集词表受限（46 词）、无真实域随机化；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰ 打平；GIMP/QGIS 未触碰。

## 3. 下一步（M678）
- 改进架构/训练（1 次训练 ≤90min）：per-word 独立热图头（输出 46 通道按指令词取对应通道，替代弱 embedding 拼接）+ stride-4 更细热图（512×288→128×72，cell 4px）+ sub-cell 偏移回归/soft-argmax + 60 epochs；合成域随机化增强（随机缩放/模糊/字体大小/窗口密度、增加每图多样目标），目标合成 holdout top1-in-box ≥0.70；同时如实报告真实迁移，若仍低则记录合成→真实域差距并规划真实多应用标注数据扩容。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-28 | v1.0 | M677：合成非画布 GUI 渲染器 + 107,249 参数 GuiGroundNet **677-ok（验收未达）**（合成 holdout 217/500=0.434；真实迁移 3/93=0.032 且为左上角巧合；1 训练 141.9s；0 采集；render 首跑 sample 越界已修复） |
