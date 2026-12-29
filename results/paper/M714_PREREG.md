# M714 预注册（冻结 crop 模型对 M696 20 张新截图的零样本泛化评估——blocking-instrument；0 训练/0 采集）

> 日期：2026-12-29（M713 live 套件 v2 后，评估 screenshot-only crop 路线对全新真实屏幕/新状态/未见应用的诚实泛化边界；决定是否值得继续真实数据扩充/换路）
> - `experiments/computer_use/m714_frozen_crop_zeroshot_m696.py`（离线，0 训练/0 采集）：
>   1. 数据：M696 的 20 张新截图（`m696_real_dataset.json`；M687/M698/M702 训练时均未见过）中旧中文 vocab80 匹配标注 **140 条**（Impress 62 / Draw 57 / VLC 9 / SumatraPDF 6 / NPP 5 / Obsidian 1）；每条 3 裁剪（`M687.sample_crop_fixed` + `RandomState(714)`，512×288，围绕标注）→ 420 裁剪；标注同屏同标签重复>1 记 `is_dup`（按旧 vocab80 匹配集合统计），报 unique vs dup、按 app、按状态。
>   2. 模型：冻结 **M687**（77 屏 1876 train，legacy holdout 12.61%）、**M698**（97 屏 2009 train，含 M696 训练标注，但 M696 之外的训练集/眼未见 M696? 注意 M698 训练包含 M696，所以 M698/M702 是“见过 M696 标注”的对照）、**M702**（dedup-first 1616 train 也含 M696）三 checkpoint；M687 为真正零样本（未见过任何 M696 截图/标注），M698/M702 评估仅作同数据内部对照并明确标注非零样本。
>   3. 指标：top1-in-box 总体/按 app/按状态/unique vs dup、chance area mean；输出 `m714_frozen_crop_zeroshot_m696.json` + MD；判据 `714-ok` = 3 模型评估 + JSON/MD + check_status_numbers；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅评估（0 训练/0 采集/离线；冻结模型不调参）；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **714-ok**：评估+JSON/MD+check_status_numbers；**partial**：缺项。
