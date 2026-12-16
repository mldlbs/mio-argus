# M203 预注册：真实 GUI 候选排序——**大上下文视觉特征**消融（M202 66.2% → ？；离线，不是闭环）

> 日期：2026-12-16　背景：`M202` 冻结 ViT 的紧裁剪候选特征把真实 QGIS 候选排序 5-fold top-1 从 54.4% 提到 66.2%；
> 但错误仍集中同名控件（多个 `确定`/颜色输入/combobox）和背景对话框，紧裁剪（pad 0.5×）看不到上下文/遮挡。
> 本步为 `M203` 的**离线 fallback**（实时 QGIS 闭环需要专门 fixture/服务，下一步 M204 再单独预注册），明确标记**不是闭环**。
> `expected_delta:` 同一 68 可召回行、同一 5-fold：在 M202（metadata54+tight PCA32）上加大上下文 ViT（pad **2.0×max(w,h)**）PCA32，
> top-1 从 66.2% → **≥75%** 或 top-3 从 83.8% → **≥90%**（任一达到即强通过，可进入闭环）。
> `stop_rule:` 一次 5-fold 消融；若 ≤66.2%（无增益）停止离线视觉特征调参，下一步直接做在线闭环/蒸馏；66.2–75% 记 partial，不继续加特征。
> 成本：**0 采集**、1 次冻结 ViT 特征提取（约 75s）+ 3 个小 MLP（几分钟）；今日预算 600 分钟/天，当前 8.5 分钟。

## 1. 设计

- 数据/候选/标签/折完全复用 M201/M202：`cand_manifest.json` 74 行，68 可召回，SHA-256 5 折，seed 20261216；
- tight 视觉特征复用 `m202_vit_candidates.npz`（21,941×768，frozen ViT-base-224 CLS，pad 0.5×max）；
- **wide 上下文视觉特征**：同 ViT 冻结权重，裁剪窗口 pad **2.0×max(w,h)**（屏幕坐标扩边→截图像素→clamp→224×224→ImageNet normalize），
  21,941 个候选，CLS 768 维，缓存 `artifacts/computer_use_inloop/m203_vit_wide.npz`；
- 每折：tight PCA32、wide PCA32 均在训练候选上拟合（测试折不参与）；
- 模型：M202 相同 MLP 86→64→64→1（对于 118 维输入改为 118→64→64→1，ReLU/dropout0.1，Adam lr1e-3 wd1e-4，80 epoch）——
  预注册**不调超参**；另报告 `meta+tight`（复现 M202）、`meta+wide`、`meta+tight+wide`、`wide_only`。
- 记录 fold top-1/top-3/MRR 与错误 id；输出 `results/computer_use/m203_wide_context_ranker.json`。

## 2. 判据（锁定）

| 5-fold（68 可召回） | 判定 |
|---|---|
| meta+tight+wide **top-1 ≥75%** 或 **top-3 ≥90%** | 强通过 ⇒ 下一步 M204 写实时 QGIS 点击-反馈闭环预注册并尝试 |
| top-1 66.2–75% 且未达上条 | partial：记录；停止加离线特征，直接进入 M204 在线闭环/蒸馏（不改 M202 主表） |
| **top-1 ≤66.2% 且 top-3 ≤83.8%** | 无增益 ⇒ 停用 wide 特征，不再扫视觉特征，直接转 M204 闭环/蒸馏 |

## 3. 边界

1. 离线 68 行、单 QGIS 录制；候选仍来自 UIA/QAction；ViT 冻结 ImageNet；非端到端、非闭环、非对外主张；
2. wide 裁剪 pad 固定 2.0×，可能引入遮挡/桌面壁纸噪声；PCA32 是信息瓶颈；
3. 即使 75%，仍需在真实点击与状态反馈中检验，且需跨软件/新录制泛化。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | 预注册：M202 + wide-context ViT（pad 2.0×）PCA32，5-fold；≥75% top-1 或 ≥90% top-3 通过，否则停止离线特征调参、转 M204 闭环/蒸馏 |
