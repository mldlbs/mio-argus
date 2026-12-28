# M686 结果：真实数据扩容第三轮 + 合并 crop v4 **686-ok（holdout 持平 6.61%，train 59.25%）**——新增 12 截图/822 标注（Writer 样式/表单/帮助菜单+段落对话框；Calc 样式/工作表/数据/工具菜单+函数对话框；NPP Replace 对话框；Sumatra zoom_out/single_page）；合并 77 截图/1987 匹配标注 55,552 参数 `GuiGroundV2(vocab=80)` 30 epochs（111.9s）；holdout SumatraPDF **22/333=0.0661**（随机 0.01966，3.36×；M685 0.0691）；train sanity **711/1200=0.5925**（M685 0.5775）；0 采集

> 日期：2026-12-28（M685 扩容使 holdout 0.0497→0.0691；本步继续扩容第三轮 + crop v4 检验趋势）　预注册：`M686_PREREG.md`（686-ok = 扩容 + crop v4 训练评估 + JSON/MD + check_status_numbers）
> 成本：**1 次训练**（train 111.9s=1.87min；总 194.2s 含捕获）；0 采集；55,552 参数（<10⁸）；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m686_crop_v4.pt`（gitignored）；无残留 GUI 进程。

## 1. 新数据（`results/computer_use/m686_real_dataset.json`，`experiments/computer_use/m686_round3_crop_v4.py`）
- **12 张新截图 / 822 标注**（安全捕获，无状态变更）：
  - Writer 4：菜单 样式 87、表单 103、帮助 95 + `格式→段落` 对话框 19（字数统计未找到/未捕获）；
  - Calc 5：菜单 样式 92、工作表 110、数据 109、工具 109 + `插入→函数` 对话框 28；
  - Notepad++ 1：`Search→Replace...` 对话框 31；
  - SumatraPDF 2：zoom_out 21、single_page_view 18。
- 累计真实数据：M679 34 + M683 16 + M685 15 + M686 12 = **77 截图 / 4212 标注**（其中与 80 词表匹配 1987：train_apps 1876，holdout SumatraPDF 111）。

## 2. 合并 crop v4（`results/computer_use/m686_crop_v4.json`）
- 词表 train_apps top 80（过滤捷径，M685 同口径）；`GuiGroundV2(vocab=80)` 55,552 参数，30 epochs、每 epoch 最多 1400 标注、batch32、lr1e-3、seed0；BCE 0.34945(ep1)→0.03300(ep30)。
| 评估 | M686 crop v4 | M685 crop v3 | M684 crop v2 |
|---|---:|---:|---:|
| **holdout SumatraPDF 裁剪（×3=333）** | **22/333 = 0.0661**（随机 0.019662，3.36×） | 23/333=0.0691 | 17/342=0.0497 |
| 命中词 | 修改日期 9、打开 5、帮助 3、名称 3、图库 1、大小 1（多样非捷径） | 打开10/修改日期6/帮助3/名称2/类型1/大小1 | 打印/帮助/打开/修改日期 |
| **train sanity（1200）** | **711/1200 = 0.5925**（随机 0.011486，51.6×；Calc 257/411、Writer 402/663、VLC 51/120、NPP 1/6） | 693/1200=0.5775 | 491/1200=0.409 |
- 结论：新增 822 标注（尤其 Writer/Calc 菜单/对话框）使 train sanity 继续提升（0.578→0.593），但 **holdout 跨应用 plateau**（0.0691→0.0661，差异在 111 标注×3 裁剪噪声范围）；命中词仍多样非捷径。数据量本身延续收益减弱，跨应用瓶颈在应用多样性/域差（仅 SumatraPDF 一个 holdout 应用，新应用 Obsidian/FreeCAD/Explorer UIA 0 无法标注）。
- 诚实边界：crop 评估非全屏定位；holdout 仍 <7% 绝对命中；55k 参数小模型；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 3. 下一步（M687）
- 换杠杆（1 次训练 ≤90min，0 采集）：模型容量 + 数据增强——在合并 77 截图/1987 匹配标注上训练 crop v5：更宽 CNN（如 32/48/80/96 通道，~0.2M 参数级）+ 在线亮度/对比度/噪声/轻微模糊/尺度抖动（±10%，对应缩放图像与框）增强 + 30-40 epochs，评估 holdout SumatraPDF 与 train sanity；若仍无提升，记录数据/域差负边界，下一步考虑真实域随机化合成（render at 2560 scale matching real fonts）或预训练视觉骨干。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-28 | v1.0 | M686：真实数据扩容第三轮 + crop v4 **686-ok（holdout 持平）**（12 截图/822 标注；Writer/Calc 菜单+对话框、NPP Replace、Sumatra zoom/single page；77 截图/1987 匹配 55,552 参数 30ep 111.9s；holdout SumatraPDF 22/333=0.0661 vs 随机 0.0197，train 711/1200=0.593；1 训练 0 采集 194.2s） |
