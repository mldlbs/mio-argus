# M695 预注册（端到端微调 Florence-2-base DaViT + 上采样 per-word 80 头；总参数 90,657,104 <10⁸；1 训练 ≤90min；0 采集）

> 日期：2026-12-29（M694 冻结 DaViT+289k 头 holdout 39/333=11.71% 与 M687 从零 197k 12.61% 持平略低；本步检验解冻微调 90.4M 视觉塔能否突破；防抖动窗口内仅准备预注册与代码，训练留待下轮）
> - `experiments/computer_use/m695_davit_e2e_finetune_crop.py`（audit_env transformers 4.51.3 + `experiments/computer_use/timm_stub` 离线 remote-code）：
>   1. 模型：Florence-2-base `vision_tower` DaViT（90,368,000 参数，**全部解冻**）+ M694 `DavitHead`（289,104 参数：tokens [B,144,1024]→[B,1024,9,16]→Conv1×1 1024→128→ReLU→双线性上采样 ×8 至 72×128（4px cell）→Conv3×3 128→128→ReLU→Conv1×1 128→80）；总参数 **90,657,104 < 10⁸**。
>   2. 训练：M687 数据/协议（77 截图/1876 train_apps/111 holdout SumatraPDF 匹配标注，vocab80 过滤捷径，不用 holdout 标签）；每 epoch 从 train_apps 随机选最多 **1400** 标注，各生成 1 个随机偏移 crop + 温和增强（M687 `sample_crop_aug` scale 0.9–1.1；`aug_batch` 亮度/对比 0.8–1.2 + 噪声 0.02 + 模糊 p=0.2）；batch **8**，bf16 autocast（RTX 3060 支持），**10 epochs**，Adam 分组 lr（backbone **1e-5**、head **1e-3**），weight_decay=0，seed0；pos_weight=20，Gaussian 中心目标 σ=1 cell（同 M687）。训练时间守卫：若累计训练 > 60 分钟则在 batch 循环内立即停止（即使 epoch 未完成）并照实记录已完成 epoch/步数，保证总时长 <90 分钟。
>   3. 评估：训练后冻结模型，按 M687 完全相同的固定裁剪 holdout SumatraPDF 333 / train sanity 1200（RandomState(29) 协议，eval bs16 + bf16 autocast），报告 top1-in-box vs 随机面积下界、命中词、按 app 统计；对比 M687 seed0（42/333=12.61%、train 0.7558）与 M694 冻结（39/333=11.71%、train 0.6492）。
> - **判定**：`695-ok` = 微调训练+评估+JSON/MD+check_status_numbers；若 holdout 提升保留 crop v9；否则记录预训练微调负边界并转数据/应用覆盖路线；1 训练 ≤90min；0 采集；不触碰 GIMP/QGIS；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 1. 边界
- 1 次训练 seed0 ≤90min；holdout 仅评估不调参；0 采集；夜间不需要桌面；不宣称 10¹⁰。

## 2. 判定
- **695-ok**：训练+评估+JSON/MD+check_status_numbers；**partial**：缺项。
