# M693 结果：正则化 crop v8（Spatial Dropout p=0.2 + weight_decay 1e-4 + 50 epochs） **693-ok（负结果：holdout 3.60%，train 65.92%）**——正则化过强/训练不足导致两者均降；M687 仍最佳（holdout 12.61%、train 75.58%）；1 训练 368.1s、0 采集

> 日期：2026-12-29（M687 train 75.6% vs holdout 12.61% 过拟合；M692 排除聚合校准；本步测试 dropout+weight decay 正则化）　预注册：`M693_PREREG.md`（693-ok = 训练+评估+JSON/MD+check_status_numbers）
> 成本：**1 次训练**（train 368.1s=6.14min；总 375.2s）；0 采集；197,360 参数（<10⁸）；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m693_crop_v8.pt`（gitignored）。

## 1. 设置（`experiments/computer_use/m693_regularized_crop_v8.py` → `results/computer_use/m693_regularized_crop_v8.json`）
- 数据/评估同 M687：合并 77 截图/1876 train_apps/111 holdout SumatraPDF 匹配标注（vocab80 过滤捷径）；评估裁剪按 M687 协议（RandomState(29)：holdout 333、train 1200）。
- 模型：M687 `GuiGroundV5` 同架构 197,360 参数 + encoder 特征通道 **Spatial Dropout p=0.2**（整通道置零并 1/(1-p) 缩放，推理关闭）；Adam **weight_decay=1e-4**；50 epochs、每 epoch 最多 1400 标注、batch32、lr1e-3、seed0；温和增强同 M687；BCE 0.03582(ep50)（比 M687 0.02906 高，未充分拟合）。

## 2. 结果
| 评估 | M693 crop v8 | M687 crop v5 |
|---|---:|---:|
| **holdout SumatraPDF 裁剪（333）** | **12/333 = 0.0360**（随机 0.019662，1.83×；**下降 −71% 相对**） | 42/333=0.1261（6.41×） |
| 命中词 | 修改日期4/打开3/名称3/帮助1/类型1 | 打开16/修改日期13/名称7/帮助3/类型2/大小1 |
| **train sanity 裁剪（1200）** | **791/1200 = 0.6592**（Calc 276/426=0.648、Writer 488/663=0.736、VLC 27/111=0.243） | 907/1200=0.7558 |
- 结论：Spatial Dropout p0.2 + weight_decay 1e-4 + 50 epochs **使 holdout 从 12.61% 暴跌至 3.60%、train 从 75.6% 降至 65.9%**（尤其 VLC 27/111=0.243）；正则化过强/无效（dropout 只在特征通道，但 197k 小模型容量有限，丢 20% 通道信息 + wd 抑制学习）；M687 不加正则的配置仍最佳。
- 诚实边界：holdout 仅 SumatraPDF 111 标注（333 裁剪）；小样本/单应用；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 3. 下一步（M694）
- 换杠杆：**预训练 Florence-2-base DaViT 视觉塔（90.4M，冻结）+ 轻量上采样 per-word 热图头**（≤10⁸ 总参数）做 crop 定位：输入 512×288 crop，DaViT `forward_features_unpool` 输出 16×9×1024 tokens（stride32）→ reshape 1024×9×16 → 1×1 conv 1024→128 + 上采样 ×8 到 72×128（4px cell）+ per-word 80 通道头（~0.2M 可训练参数），DaViT 冻结仅缓存/在线提取特征；训练 35 epochs（M687 数据/vocab/aug/seed0），评估真实 holdout SumatraPDF 与 train sanity；检验预训练语义表征能否突破 M687 12.61%。1 训练 ≤90min；0 采集。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M693：正则化 crop v8 **693-ok（负结果）**（Spatial Dropout p0.2 + wd1e-4 + 50ep 368.1s；holdout SumatraPDF 12/333=3.60% vs M687 12.61%；train 791/1200=0.659 vs 0.756；1 训练 0 采集） |
