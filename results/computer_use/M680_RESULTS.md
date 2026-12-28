# M680 结果：GuiGroundV2 真实域混合微调（M679 真实 train_apps 305 + 合成 rehearsal，1024×576） **680-ok / 出现真实信号但仅 15% 且多为关闭按钮捷径**——真实 1024×576 **48/318=0.151**（holdout SumatraPDF 2/13=0.154，随机 0.000266）；train_apps 46/305=0.151；合成 holdout 遗忘降至 0.428（M678 0.748）；1 次训练 88.2s、0 采集

> 日期：2026-12-28（M679 合成-only 真实零样本 0/318；本步测试真实域混合微调能否起步）　预注册：`M680_PREREG.md`（680-ok = 训练+评估+JSON/MD+check_status_numbers；信号参考：真实 holdout >0 或 >随机下界）
> 成本：**1 次训练**（train 88.2s=1.47 分钟；总 97.1s）；0 采集；53,342 参数（<10⁸）；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m680_realmix.pt`（gitignored）。

## 1. 设置（`experiments/computer_use/m680_realmix_finetune.py` → `results/computer_use/m680_realmix_finetune.json`）
- 初始化：M678 checkpoint（GuiGroundV2 53,342 参数，46 词 per-word 热图头，stride4 cell=4px）。
- 数据：M679 真实 train_apps（Writer/Calc/Notepad++/VLC）词表匹配 **305 条** + M677 合成 rehearsal 每 epoch 随机 305 条（1:1；合成图像 ×2 上采样至 1024×576、框 ×2）；评估 holdout_apps SumatraPDF 13 条（Explorer 无标注）不训练。
- 训练：Adam lr 3e-4 固定、batch32、12 epochs、seed0；目标词通道 BCE（σ=1 cell，pos_weight=20）；损失 0.02221(ep1)→0.01156(ep12)。

## 2. 结果
| 评估 | M680 realmix | M678 合成-only |
|---|---:|---:|
| 真实 M679 1024×576 总（318 词表匹配） | **48/318=0.1509**（随机面积 0.000364） | 0/318 |
| 真实 holdout_apps（SumatraPDF 13） | **2/13=0.1538**（随机 0.000266） | 0/13 |
| 真实 train_apps（305） | 46/305=0.1508 | 0/305 |
| 真实 1280×720 | 35/318=0.1101（holdout 2/13） | 0/318 |
| 合成 holdout 500（512×288） | **214/500=0.428**（遗忘下降） | 374/500=0.748 |
- 分 app（1024）：Calc 17/86=0.198、Writer 18/140=0.129、Notepad++ 9/69=0.130、VLC 2/10=0.200、SumatraPDF 2/13=0.154。
- **命中性质分析（关键）**：48 条命中大量为重复的标准标题栏 `关闭` 按钮（Notepad++/VLC/Writer/SumatraPDF 等窗口右上角固定位置，预测 ~1024 坐标 (1022,6)）；holdout SumatraPDF 的 2 条命中均为此 `关闭` 按钮（main/page2 相同框）。这属于学到的通用窗口关闭按钮位置捷径，**不是广泛控件语义 grounding**；train≈holdout 均 15% 也说明主要来自跨窗口共享模板（关闭按钮等），而非真实 train_apps 文本泛化。
- 合成保持下降：1:1 rehearsal 在 1024 上采样合成（训练尺度与原生 512 不同）+ 真实小数据导致合成 holdout 0.748→0.428；真实 1280 评估更差（0.110）。
- **诚实边界**：真实域微调出现 >随机 400× 信号但仅 15%、以关闭按钮捷径为主；合成能力遗忘；46 词表仅覆盖 318/2533 真实标注；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰；下一步需扩展词表/真实标注与多分辨率联合训练，抑制捷径/遗忘。

## 3. 下一步（M681）
- 词表/真实覆盖扩容 + 联合多分辨率训练：从 M679 train_apps 标注提取高频标签扩展词表（如 100+ 词，含更多真实中英文控件），合成渲染器支持扩展词表重新生成数据；训练 per-word 热图模型（或 M678 架构扩展 head 到新词表）在合成 512 + 真实 1024 联合训练（native scale 不遗忘 + 加权采样），评估真实 holdout 全部标注与合成 holdout；1 次训练 ≤90min，0 采集。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-28 | v1.0 | M680：真实域混合微调 **680-ok**（真实 1024 48/318=0.151，holdout SumatraPDF 2/13 均为关闭按钮捷径；1280 0.110；合成 0.748→0.428 遗忘；1 训练 88.2s 0 采集） |
