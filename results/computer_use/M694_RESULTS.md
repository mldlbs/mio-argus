# M694 结果：冻结 Florence-2-base DaViT（90.4M）特征 + 轻量上采样 per-word 头 crop 定位 **694-ok（与 M687 持平略低：holdout 11.71% vs 12.61%）**——总参数 90,657,104 <10⁸（DaViT 90,368,000 冻结 + 头 289,104）；holdout SumatraPDF **39/333=11.71%**（随机 0.01966，5.96×）；train sanity **779/1200=64.92%**（M687 75.58%，过拟合更小）；1 训练（特征提取 212.2s + 头 210.6s）总 484.8s、0 采集

> 日期：2026-12-29（M693 正则化负结果；M687 从零 197k CNN holdout 12.61%；本步测试冻结预训练 DaViT 语义特征）　预注册：`M694_PREREG.md`（694-ok = 特征提取+头训练+评估+JSON/MD+check_status_numbers）
> 成本：**1 次训练/特征提取**（train 特征提取 212.2s + 头训练 210.6s；总 484.8s = 8.08min）；0 采集；总参数 **90,657,104 <10⁸**；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m694_davit_head.pt`（仅 289k 头，gitignored）。

## 1. 设置（`experiments/computer_use/m694_davit_frozen_crop.py` → `results/computer_use/m694_davit_frozen_crop.json`）
- 冻结 Florence-2-base DaViT `vision_tower`（90,368,000 参数，audit_env 4.51.3 + timm_stub 离线 remote-code）；512×288 crop normalize [-1,1] → `forward_features_unpool` tokens [B,144,1024]（stride32 9×16）。
- 轻量头 `DavitHead` 289,104 参数：tokens→[B,1024,9,16] → Conv1×1 1024→128 → 双线性上采样 ×8 至 72×128（4px cell）→ Conv3×3 128→128 → Conv1×1 128→80 per-word logits。
- 数据同 M687：77 截图/1876 train_apps/111 holdout SumatraPDF 匹配标注（vocab80 过滤捷径）；每 train 标注 3 个随机偏移/温和增强 crop（scale 0.9–1.1/亮度对比/噪声/模糊）→ 缓存 DaViT 特征 5628×144×1024；头训练 15 epochs、batch64、Adam lr1e-3、seed0（特征噪声 σ0.01）；BCE 0.12294→0.02811（仍下降）。
- 评估用与 M687 完全相同的 holdout 333 / train sanity 1200 固定裁剪（提取特征 → 头 top1-in-box）。

## 2. 结果
| 评估 | M694 DaViT-frozen (90.66M) | M687 from-scratch (197k) |
|---|---:|---:|
| **holdout SumatraPDF 333 裁剪** | **39/333 = 0.1171**（随机 0.019662，5.96×） | 42/333=0.1261（6.41×） |
| 命中词 | `名称`13、`修改日期`9、`大小`6、`类型`6、`打开`3、`帮助`1、`打印`1 | 打开16/修改日期13/名称7/帮助3/类型2/大小1 |
| **train sanity 1200** | **779/1200 = 0.6492**（Calc 260/426=0.610、Writer 456/663=0.688、VLC 63/111=0.568） | 907/1200=0.7558 |
- 结论：① 冻结预训练 DaViT（90.4M，总参数 <10⁸）+ 289k 上采样头达到 holdout 11.71%，与从零 197k CNN 的 12.61% 持平略低（39 vs 42 命中，差异在噪声范围）；② train sanity 更低（64.9% vs 75.6%）说明预训练特征过拟合更小，但 holdout 未获益；③ 更大参数量（460×）与预训练并未带来跨应用提升，瓶颈仍是真实标注数据/应用多样性/词覆盖；④ 特征提取 212s、头训练 211s，端到端微调或更高效特征管线可进一步探索。
- 诚实边界：holdout 仅 SumatraPDF 111 标注（333 裁剪）；冻结特征非微调；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 3. 下一步（M695）
- 端到端微调 DaViT + 上采样 per-word 头（总参数仍 ≤10⁸；1 训练 ≤90min，0 采集）：解冻 `vision_tower` 全部 90.4M，512×288 crop 在线增强，fp16 autocast、batch8、每 epoch 最多 1400 标注、10 epochs、Adam 分组 lr（backbone 1e-5、head 1e-3，固定不搜索）、seed0；评估同 M687 holdout 333 / train sanity 1200；对比 M687 12.61% 与 M694 冻结 11.71%；检验预训练表征微调能否突破。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M694：冻结 DaViT 90.4M 特征+289k 上采样头 **694-ok（holdout 11.71%，M687 12.61% 持平略低）**（holdout 39/333，train 0.649；总参数 90,657,104<10⁸；特征 212.2s+头 210.6s；1 训练 0 采集） |
