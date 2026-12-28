# M690 结果：Chrome headless 离线 Web GUI 数据（75 页/3650 控件）+ 合并训练 crop v7 **690-ok（负结果：稀释真实域）**——真实 holdout SumatraPDF **23/333=6.91%**（M687 12.61% 下降 45%）；真实 train sanity **724/1200=60.33%**（M687 75.58%）；web holdout **35/750=4.67%**（低于随机面积 6.32%）；1 训练 252.3s、0 采集

> 日期：2026-12-29（M689 集成/TTA 未提升 holdout；本步尝试离线 Chrome headless 真实浏览器字体 Web GUI 数据扩充 + crop v7）　预注册：`M690_PREREG.md`（690-ok = web 数据集 + crop v7 训练评估 + JSON/MD + check_status_numbers）
> 成本：**1 次训练**（train 252.3s=4.21min；web 渲染 51.0s；总 314.8s）；0 采集；197,360 参数（<10⁸）；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m690_crop_v7.pt`（gitignored）；无残留 Chrome/进程。

## 1. Web 数据集（`experiments/computer_use/m690_chrome_headless_webgui_crop_v7.py` → `results/computer_use/m690_web_dataset.json`）
- 用本地 Chrome headless（`--headless=new --window-size=2560,1440 --hide-scrollbars --screenshot`，临时 profile，离线）渲染程序化本地 HTML 页面：**75 页（60 train + 15 holdout）/ 3650 控件标注（train 2932 / holdout 718）**；2560×1440、真实浏览器字体（Microsoft YaHei/Segoe UI 16–24px）、5 类主题、菜单栏/工具栏/侧栏列表/三列主面板/模态对话框；标签全部来自 M687 词表 80 词，CSS 绝对布局精确框；截图存 `artifacts/computer_use/m5v/noncanvas_ground/m690_web/`。

## 2. Crop v7 训练与评估（`results/computer_use/m690_crop_v7.json`）
- 合并真实 M679-M686（77 截图/1876 train/111 holdout SumatraPDF 匹配）+ M690 web train 60 页（2932 标注）→ 总训练标注 4808；`GuiGroundV5` 197,360 参数、M687 温和增强、35 epochs、每 epoch 最多 1400 标注、batch32、lr1e-3、seed0；BCE 0.24032(ep1)→0.05852(ep35)（明显高于 M687 0.02906，混合域欠拟合）。
| 评估 | M690 crop v7 | M687 crop v5（真实 only） |
|---|---:|---:|
| **真实 holdout SumatraPDF 333 裁剪** | **23/333 = 0.0691**（随机 0.01966，3.51×；**下降 −45% 相对**） | 42/333=0.1261（6.41×） |
| 真实 holdout 命中词 | 打开8/修改日期8/类型4/名称2/帮助1 | 打开16/修改日期13/名称7/帮助3/类型2/大小1 |
| **真实 train sanity 1200** | **724/1200 = 0.6033**（M687 0.7558；Calc 245/426、Writer 441/663、VLC 38/111） | 907/1200=0.7558 |
| **web holdout 750 裁剪** | **35/750 = 0.0467**（随机面积 0.06319，**低于 chance**） | — |
- 结论：① 添加 60 页/2932 控件 Web GUI 数据后，**真实域性能大幅下降**（holdout 12.61%→6.91%，train 75.6%→60.3%），说明 197k 参数容量在混合真实+web 30% 比例下被 web 域大量异质布局/大控件/彩色样式稀释，且 web 字体/尺寸与真实桌面差异仍大；② web holdout 仅 4.67% < 随机 6.32%，模型未能从 60 页学会 web 词定位（可能只有 60 页/80 词、页面控件过密/重叠/大字框与模型 stride4 感受野不匹配）；③ **M687 真实-only 配置仍是当前最佳**（holdout 12.61%）。
- 诚实边界：web 数据为简化程序化 HTML（非真实 web 应用/非桌面原生控件），未提升反而伤害真实域；holdout 仍单应用小样本；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 3. 下一步（M691）
- 回到 M687 最佳模型（`policy_gui_ground_m687_crop_v5.pt`），做**全屏滑动窗口定位评估**（blocking-instrument，0 训练/0 采集）：对 M679+M683+M686 holdout SumatraPDF 3 张 2560×1440 截图（111 标注）与 train sanity 若干截图，用 512×288 滑窗（stride 128/96 或 64/48）对所有词通道热图聚合到全屏热图后取全局 argmax，计算全屏 top1-in-box 命中 vs 随机面积下界，并对比中心先验；量化 crop 模型到全屏定位的差距，为下一步全屏策略（候选窗/两阶段）提供基线。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M690：Chrome headless Web GUI 数据 + crop v7 **690-ok（负结果）**（75 页/3650 控件；真实 holdout 23/333=6.91% vs M687 12.61%；真实 train 0.603 vs 0.756；web holdout 4.67% < 随机 6.32%；1 训练 252.3s 0 采集 314.8s） |
