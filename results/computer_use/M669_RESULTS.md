# M669 结果：冻结学习视觉 five_12345 TTA + M660 通用在线 LS 系统辨识闭环 **669-live-ok（C1 达成）**——GIMP seed60 fresh-XCF 20 任务 live **≤1 键 20/20 = 1.00**、≤0.5 键 14/20 = 0.70、审计误差 median 1.0/max 1.0 px（≤1px 20/20）、总键 272、454.9 秒；学习视觉 68,497,925 参数（<10⁸）+ 通用环境反馈闭环；0 训练/0 采集；GIMP 零训练/零调参

> 日期：2026-12-28（用户指示：只有达成目标才停；工作日训练预算 1/600 分钟；本步 **0 训练、0 采集**，live eval-only）　预注册：`M669_PREREG.md`（669-live-ok = 20 任务 live 完成 + JSON/MD + check_status_numbers；C1 判据 = success_le1key_n ≥18/20 且 audit median ≤1.0px）
> 成本：**0 训练、0 采集**；live 454.9 秒（7.58 分钟）；5 模型合计 68,497,925 参数（每成员 13,699,585；seed1–5 five_12345 翻转等变 TTA）；GPU CUDA。

## 1. 结果（`experiments/computer_use/m669_learned_vision_m660_online_live.py` → `results/computer_use/m669_learned_vision_m660_online_live.json`）

- 系统组成：
  - **冻结学习视觉预测器**：five_12345 flip-TTA 集成（seed1–5，`policy_phase1_pixelshift_flip_m609_seed1/2.pt`、`..._m615_seed3/4.pt`、`..._m621_seed5.pt`；仅用非 GIMP 训练域数据训练；GIMP 零训练/零调参）；输入 `(current screenshot, target_template)` RGB 392×248；每成员 `0.5*(m(x)−m(flip x))/100` → d_norm，5 成员均值 ×392 → d_px；
  - **冻结通用反馈控制器**（完全复用 M660 非学习协议）：探测 k=5（|delta1|<0.6px 再加 k=5 → k=10）；LS 在线增益 `g_hat=Σk·delta/Σk²`；最多 3 轮闭环：|d_cur|≤g_hat 停，否则 `keys=clamp(round(d_cur/g_hat),±30)`，截图重测并 LS 更新；无任何 app 特定手工规则。
  - 任务：GIMP seed60 20 任务规格，fresh XCF（`generate_all_xcfs`），eval-only live，headless XCF 审计仅在结束读取。

| 指标 | 结果 | 对照 |
|---|---:|---|
| success_le1key（\|d_cur\|≤g_hat） | **20/20 = 1.00** | M565 手工 18/20=0.90；M660 非学习 19/20=0.95；five_12345 纯学习两轮 seed60 12/20=0.60 |
| success_halfkey（≤0.5 g_hat） | 14/20 = 0.70 | M660 19/20=0.95（同检测器定义） |
| 独立 XCF 审计误差 median / max / ≤1 | **1.0 / 1.0 px / 20/20** | M660 1.0 / 7.0 px / 18/20 |
| total keys | 272 | M660 304 |
| px_per_key median / range | 0.18223 / 0.15197–0.20693 | — |
| 残留进程 / QGIS canonical | 0 / **ok** | — |
| 耗时 | 454.9 秒 | M660 484.8 秒 |

- 逐任务：20/20 均 `error=None`、`success_le1key=True`；task5/6/18 探测后已在容差内（moves=[]，仍 keys 5/5/5）；其余 1–2 轮闭环收敛；audit_error 0.0 或 1.0 px（20/20 ≤1px）。
- **C1 判定（预注册锁定）**：`success_le1key_n ≥18/20`（20≥18）且 `audit_error_px_median ≤1.0`（1.0≤1.0）→ **C1 met = true**。即：**10⁸ 内冻结学习视觉策略（68.5M）+ 通用环境反馈闭环**在 GIMP 留出 20 任务 live 达到 20/20=1.00，超过 M565 手工 18/20=0.90 与 M660 非学习 19/20=0.95。
- **诚实边界**：本步仅 seed60 单套 20 任务规格（未在 seed61/62 规格 live 复验；下一步 M670 预注册 40 任务跨规格验证）；学习成分为视觉预测器，控制器为解析在线 LS（非学习控制器）；**10¹⁰ 通用模型未测/本地无权重**，因此只声明 C1（可测试的 10⁸ 学习策略+反馈任务目标）达成，不宣称开放 GUI 打平 10¹⁰ 或 H' 全部已解；GIMP 留出零训练/零调参；0 训练/0 采集。

## 2. 下一步（M670）
- 预注册并在 GIMP **seed61/62 两套独立任务规格**（m623/m632 collections 的 20+20 任务，fresh XCF）live 复验同一冻结系统（five_12345 TTA + M660 在线 LS 闭环），检验 60 任务合计（seed60 20/20 + seed61/62 40 任务）是否稳定 ≥0.90；0 训练/0 采集；GIMP 仅评估；若跨规格稳定 → 巩固 C1；若显著下降 → 如实记录单规格局限。

## 3. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-28 | v1.0 | M669：冻结学习视觉 five_12345 TTA（68.5M<10⁸）+ M660 在线 LS 闭环 GIMP seed60 live **669-live-ok / C1 met**（≤1 键 20/20=1.00、≤0.5 键 14/20=0.70、审计 20/20 ≤1px、总键 272、454.9s、无残留/QGIS ok；0 训练/0 采集；超 M565 0.90 与 M660 0.95；下一步 M670 seed61/62 跨规格 live 复验） |
