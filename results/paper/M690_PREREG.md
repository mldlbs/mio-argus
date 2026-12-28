# M690 预注册（Chrome headless 离线渲染真实字体 Web GUI 数据 + 合并训练 crop v7；1 训练 ≤90min；0 采集）

> 日期：2026-12-29（M689 集成/TTA 未提升 holdout；真实应用数据仅 77 截图、1 个 holdout 应用且新应用 UIA 0；本步用本地 Chrome headless 渲染真实浏览器字体的程序化本地 HTML Web GUI 页面，带精确 CSS 框标注，扩充真实渲染域数据）
> - `experiments/computer_use/m690_chrome_headless_webgui_crop_v7.py`：
>   1. **Web GUI 数据生成**（离线本地 HTML + Chrome headless `--headless=new --disable-gpu --window-size=2560,1440 --hide-scrollbars --screenshot`，临时 user-data-dir，离网）：2560×1440 页面（主题随机、微软雅黑/Segoe UI 字体 16–30px、应用栏/菜单栏/工具栏/侧栏列表/三列主面板 按钮/输入框/复选/列表/标签 + 可选模态对话框）；控件标签来自 **M687 词表 80 词**（保持 vocab 顺序一致），CSS 绝对布局给出精确框坐标（与截图像素 1:1）；**60 train 页 + 15 holdout 页**（独立随机种子/布局）；截图存 `artifacts/computer_use/m5v/noncanvas_ground/m690_web/`，标注清单 `results/computer_use/m690_web_dataset.json`。
>   2. **Crop v7 训练**：合并 M679+M683+M685+M686 真实数据（77 截图 / 1876 train_apps / 111 holdout SumatraPDF 匹配标注）+ M690 web train 页标注；词表固定 M687 80 词（过滤捷径，训练集仅 train_apps 真实 + web train；真实 holdout SumatraPDF 与 web holdout 仅评估）；`GuiGroundV5` 197,360 参数（M687 最优配置），温和增强（scale 0.9–1.1 + 亮度/对比 0.8–1.2 + 噪声 0.02 + 模糊 p=0.2），35 epochs、每 epoch 最多 1400 标注、batch32、Adam lr1e-3、seed0；1 次训练 ≤90min。
>   3. **评估**（固定协议同 M687）：① 真实 holdout SumatraPDF 333 裁剪（与 M687 完全相同评估裁剪：RandomState(29)）；② 真实 train sanity 1200 裁剪；③ web holdout 页标注抽样 250×3 裁剪 top1-in-box（随机下界/命中词）；对比 M687 seed0 真实 holdout 42/333=12.61%。
> - **判定**：`690-ok` = web 数据集 + crop v7 训练评估 + JSON/MD + check_status_numbers；0 采集；若真实/web holdout 提升记录，否则记录负边界；不触碰 GIMP/QGIS；不宣称 10¹⁰。

## 1. 边界
- 0 采集（仅本地离线 HTML render）；1 次训练 seed0 ≤90min；holdout 仅评估不调参；Chrome 临时 profile 清理、只杀自启 pid；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **690-ok**：web dataset + 训练 + 评估 + JSON/MD + check_status_numbers；**partial**：缺项。
