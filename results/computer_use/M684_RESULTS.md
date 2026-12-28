# M684 结果：合并 M679+M683 真实标注训练 crop 模型 v2（80 词表，50 截图/1304 train 标注） **684-ok（holdout 未提升：17/342=4.97%）**——holdout SumatraPDF **17/342=0.0497**（随机 0.0194，2.56×）；train sanity **491/1200=0.409**（随机 0.0118）；与 M682（5.06%/46%）基本持平；55,552 参数、20 epochs 53s、0 采集

> 日期：2026-12-28（M682 crop 首次非捷径真实信号 5.1%；M683 新状态迁移 25%；本步合并数据+扩词表到 80 训练 crop v2）　预注册：`M684_PREREG.md`（684-ok = 训练+评估+JSON/MD+check_status_numbers）
> 成本：**1 次训练**（train 53.0s；总 58.3s）；0 采集；55,552 参数（<10⁸）；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m684_crop_v2.pt`（gitignored）。

## 1. 设置（`experiments/computer_use/m684_merged_crop_v2.py` → `results/computer_use/m684_merged_crop_v2.json`）
- 合并 M679（34 截图/2533 标注）+ M683（16 截图/283 标注）= **50 截图/2816 标注**。
- 词表：train_apps 高频 top **80**（count≥2，排除 系统/最小化/还原/关闭/最大化/关闭窗口 及 关闭*；不用 holdout 标签）；匹配标注 **1418**（train_apps 1304，holdout SumatraPDF 114；M679 1345/M683 73；Notepad++ 174、VLC 127、Writer 624、Calc 379、SumatraPDF 114；Explorer/Obsidian/FreeCAD 0）。
- 裁剪：512×288 原生 1:1 随机偏移（训练每 epoch 最多 1000 标注）；`GuiGroundV2(vocab=80)` 55,552 参数从头训练 20 epochs、batch32、Adam lr1e-3、pos_weight20、seed0；BCE 0.46936(ep1)→0.04224(ep20)。

## 2. 结果
| 评估 | M684 crop v2 | M682 crop v1 |
|---|---:|---:|
| **holdout SumatraPDF 裁剪（all 匹配标注×3=342）** | **17/342 = 0.0497**（随机 0.019387，2.56×） | 17/336 = 0.0506（随机 0.0196） |
| 命中词分布（holdout） | `打印`5、`帮助`3、`打开`3、`修改日期`3、`名称`1、`图库`1、`本地磁盘`1（多样、无角落捷径） | 打开 9/帮助 3/修改日期 3/本地磁盘 2 |
| **train_apps 裁剪 sanity（400 标注×3=1200）** | **491/1200 = 0.409**（随机 0.0118，34.7×；Writer 266/552、Calc 135/333、NPP 47/171、VLC 43/144） | 345/750 = 0.460 |
| 命中词（train） | 符号/图像/图表/批注/new 1/清除/字符颜色/样式/播放列表/… 多样 | — |
- 结论：合并数据 + 扩词表 80 + 20 epochs **未提升跨应用 holdout**（17/342=4.97% vs 17/336=5.06%），train sanity 也从 46% 略降至 41%；命中词仍多样非捷径（打印/帮助/打开/修改日期等），但绝对命中 5% 且 holdout 仅 SumatraPDF 4 状态/114 标注。
- 诊断：当前 55k 参数从零训练的 per-word 热图 crop 模型在 50 截图/1.4k 真实标注上已饱和：数据量/应用多样性/模型容量/预训练表征是瓶颈；新增 vocab 80 带来的类间混淆可能抵消数据增益。
- 诚实边界：holdout 单一应用/小样本；train 41% 过拟合；新应用（Obsidian/FreeCAD/Explorer）UIA 0 无标注；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 3. 下一步（M685）
- 数据扩容第二轮（0/1 训练视数据）：修复 VLC 7 菜单弹出窗口注释合并（当前仅主窗 13 标注）；继续安全捕获 Writer/Calc 更多对话框/设置标签页/子菜单/不同窗口大小等（目标 50+ 新状态/1500+ 新标注）；尝试用替代 UIA/无障碍入口获取 Explorer 标注；随后在扩容集上训练 crop v3（词表/多尺寸裁剪 512×288 + 384×216，batch，20-30ep）并复测 holdout；1 次训练 ≤90min（若本轮仅采集则 0 训练）。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-28 | v1.0 | M684：合并真实标注 crop v2 **684-ok（holdout 未提升）**（55,552 参数 vocab80 20ep 53.0s；holdout SumatraPDF 17/342=0.0497 vs 随机 0.0194；train 491/1200=0.409；1 训练 0 采集） |
