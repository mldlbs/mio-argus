# M694 预注册（冻结 Florence-2-base DaViT 视觉塔 90.4M 特征 + 轻量上采样 per-word 热图头 crop 定位；总参数 ≤10⁸；1 训练 ≤90min；0 采集）

> 日期：2026-12-29（M693 正则化负结果；M687 从零 197k CNN holdout 12.61% 过拟合；本步测试预训练 DaViT 语义特征能否提升跨应用 crop 定位）
> - `experiments/computer_use/m694_davit_frozen_crop.py`（audit_env transformers 4.51.3 + `experiments/computer_use/timm_stub`，离线缓存 Florence-2-base remote-code）：
>   1. 冻结 `fm.vision_tower`（DaViT 90,368,000 参数，eval + requires_grad=False，不微调）；输入 512×288 crop（normalize /255→[-1,1]），`forward_features_unpool(x)` → tokens [B,144,1024]（stride32 网格 9×16）。
>   2. 轻量头（可训练 ~0.29M 参数，总 ~90.66M <10⁸）：reshape [B,1024,9,16] → Conv1×1 1024→128 + ReLU → 双线性上采样 ×8 到 [B,128,72,128]（4px cell）→ Conv3×3 128→128 + ReLU → Conv1×1 128→80 per-word logits。
>   3. 数据/协议同 M687：合并 77 截图/1876 train_apps/111 holdout SumatraPDF 匹配标注（vocab80 过滤捷径，不用 holdout 标签）；对 train 每标注生成 3 个随机偏移/温和增强 crop（scale 0.9–1.1/亮度对比/噪声/模糊；M687.sample_crop_aug+aug_batch），提取并缓存冻结 DaViT 特征（float16 CPU）；训练头（Gaussian 中心 σ=1 cell、目标词通道 BCE pos_weight20、Adam lr1e-3、batch64、15 epochs、seed0）；评估用 M687 完全相同的 holdout 333 / train sanity 1200 固定裁剪，提取特征后评估 top1-in-box；对比 M687 seed0（holdout 42/333=12.61%、train 0.7558）。
> - **判定**：`694-ok` = 特征提取+头训练+评估+JSON/MD+check_status_numbers；若提升保留，否则记录预训练冻结特征负边界；1 训练 ≤90min；0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰。

## 1. 边界
- 1 次训练（仅头训练+冻结特征提取）seed0 ≤90min；holdout 仅评估不调参；0 采集；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **694-ok**：训练+评估+JSON/MD+check_status_numbers；**partial**：缺项。
