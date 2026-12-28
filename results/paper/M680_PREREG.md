# M680 预注册（GuiGroundV2 真实域混合微调：M679 真实 train_apps 305 标注 + M677 合成 rehearsal，1024×576，1 次训练 ≤90min；0 采集）

> 日期：2026-12-28（M679：合成-only 模型真实三分辨率零样本 0/318，域差+词表覆盖不足；本步测试真实域微调能否起步）
> - `experiments/computer_use/m680_realmix_finetune.py`：
>   - 初始化：M678 checkpoint `policy_gui_ground_m678.pt`（GuiGroundV2 53,342 参数，46 词 per-word 热图头，stride4 cell=4px）。
>   - 数据：M679 真实集（`results/computer_use/m679_real_dataset.json`）train_apps（Writer/Calc/Notepad+/VLC）46 词表匹配标注 **305 条**（holdout_apps={SumatraPDF, Explorer} 不训练）；输入 resize **1024×576**（GT 框 ×0.4，真实框高 ~10px）。合成 rehearsal：M677 合成 train 3000（512×288）每 epoch 随机抽 305 条（1:1 real:synth），图像 batch 内 ×2 上采样到 1024×576、框 ×2。
>   - 训练：Adam lr **3e-4** 固定（不做超参搜索）、batch 32、12 epochs、seed0、GPU fp32；损失 = 样本目标词通道 BCEWithLogits（σ=1 cell 高斯，pos_weight=20）。
>   - 评估（权重冻结后）：① M679 真实 **holdout_apps SumatraPDF** 词表匹配 13 条（3 截图）top1-in-box（1024×576 + 1280×720）；② M679 真实 **train_apps 305 条**（过拟合/学习信号 sanity）；③ 合成 holdout 500（512×288 原生，遗忘检查）；报告 vs 随机面积下界。
> - **判定**：`680-ok` = 训练+评估+JSON/MD+check_status_numbers；**信号参考**：真实 holdout hit>0 或 >随机下界（0.000364）；若仍 0 → 如实记录真实域微调负边界（不调参/不重跑 lr sweep），下一步规划更大真实数据/词表/域随机化。1 次训练 ≤90min；0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰。

## 1. 边界
- 1 次训练固定配置；真实 holdout 仅评估不调参；0 采集；不宣称通用 GUI 已解或 10¹⁰。

## 2. 判定
- **680-ok**：训练+评估+JSON/MD+check_status_numbers；**partial**：缺项。
