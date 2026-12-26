# M635 结果：M634 三套独立 live 泛化收口 + 路线决策 **635-ok**——报告 §6.3.26 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 2 cap null）　预注册：`M635_PREREG.md`（635-ok = 文档更新 + check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.26：M634 第三套独立 seed62 任务规格 fresh XCF five_12345 两轮纯学习 live 表（≤1 键 14/20=0.70 任务 2/4/5/7/8/9/10/11/12/16/17/18/19/20、≤0.5 键 9/20=0.45、审计中位 1.0/max 2.0 px、≤1 px 12/20、Pass2 8/20、总键 307、470.0s）；三套独立 live 任务规格汇总（seed60 12/20、seed61 11/20、seed62 14/20 → 合计 37/60=0.617，排除检测不可判 37/59=0.627；≤0.5 键 30/60=0.50；审计中位均 1 px、max 2–3 px；失败均 1–2 键边界饱和；仍低 M565 18/20=0.90）。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M634–M635 结论/下一步：M636 预注册离线推理时平移等变 TTA 研究（6 checkpoint × seed60/61/62 三套离线集；水平翻转 TTA + 同步小整数平移 TTA (0,0)/(±1,0)/(0,±1)/(±2,0)/(0,±2) px，归一化位移标签不变；0 训练/0 采集 ~3 分钟；不调参，若有益再 M637 live 验证）；次日训练额度再考虑 seed6/7 集成或记录边界。
- `GOAL_MILESTONES.md` v3.53；报告 changelog v3.80；判定 **635-ok**：`check_status_numbers` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理；不宣称 H' 或任意界面已解。

## 3. 下一步（`M636`：推理时平移等变 TTA 离线研究——6 checkpoint × seed60/61/62 离线集；0 训练/0 采集；~3 分钟）

- 预注册草案：`experiments/computer_use/m636_translation_tta_study.py`：加载 6 checkpoint（seed0..5）；对 seed60/61/62 三套 GIMP 离线集（20 任务/套，d_true 由 pre+target_template frozen M550 generic_center 得，px_per_key 沿用 M565/M623/M632 集估计/收集）；基线 = 水平翻转 TTA（five_12345 TTA）；实验 = 翻转 TTA + 同步平移 TTA：对每个平移 (dx,dy) ∈ {(0,0),(1,0),(-1,0),(0,1),(0,-1),(2,0),(-2,0),(0,2),(0,-2)} 将 current 与 target 图像同一平移（用 torch.roll 或 border replicate pad+crop 保持一致；由于两图同步平移归一化位移 d_true 不变），pred = 平均各平移的 0.5*(f(x_shift) − f(flip(x_shift)))，另报只 4 邻域/9 平移及加权；在 seed60/61/62 三套上平行报告 five_12345 的视觉 px MAE/max、键当量、≤1 键率、clamp ±15 exact/hit±1/MAE 与基线差；**判定 636-ok = 三套评估完成 + JSON/MD + check_status_numbers 通过**；0 训练/0 采集；不调参/不选模型（若平移 TTA 在三套上一致改善则 M637 预注册 live 验证；若无改善记录并停止该方向）。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M635：M634 收口 + 路线决策 **635-ok**（报告 §6.3.26 + M486 §8 + GOAL v3.53 + changelog v3.80；只读；0 训练/0 采集） |
