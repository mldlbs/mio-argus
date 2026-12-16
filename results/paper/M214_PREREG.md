# M214 预注册：**扩充真实训练分布（+835 条未用 demo click 行/含通用 combobox/button 指令）→ 重训 → 同一 fresh55 复测**

> 日期：2026-12-16（今日训练预算 32.7/600 分钟；0 采集；本轮防抖动窗口内先写预注册/脚本，训练待窗口打开执行）
> 背景：`M213` 在真正独立 55 行/55 图（20 条未用 chain；指令只有 `Click the combobox` 43 + `Click the button` 12，旧 `m1d_train` 出现 0 次）上：
> 学生所有臂 **0/55**，而同集 Qwen3-VL-8B 4-bit 零样本 **9/55 = 16.4%**（`M212` 62 行已撤回）。
> 归因：旧训练 1318 行没有这两种通用指令模板/这些 chain，coarse 先验塌到 (270,700)。
> 本步用 `qgis/*/demo.json` 的 890 条带 `target_rect` 的 click 行中、**resolve 后不属于 fresh55 的 55 张图的 835 行**扩充训练（内含 28 条通用 combobox/button 行 + 多链），保持 fresh55 完全留出。
> `expected_delta:` 同一 fresh55 上学生 D-blend cascade 从 **0%** 提到 **≥20%（partial）**；**≥40% 且高于同集 8B 16.4%** 为强通过；`<20%` 判失败并停止当前架构调参（转更强 UI 预训练模型/新采集）。
> `stop_rule:` 一次预注册试点（≤90 分钟）；**不改 fresh55 的权重/超参/选择规则、不用 fresh55 标签训练**；若 fresh55 仍 <20%，记录边界并换方向；若 ≥40% 再考虑同集比较的更新/泛化。
> 成本：0 采集；新 demo 835 行 × 3 视图 Florence 特征（约 3–4 分钟）+ 2153 行 3 个 pointer 头训练（~1 分钟）+ fresh55 推理；今日预算约 38/600 分钟。

## 1. 训练集（全部真实 QGIS；fresh55 排除）

| 来源 | 行数 | 说明 |
|---|---|---|
| audit 216 | 216 | coarse 目标 = 教师 A1 点；refiner 目标 = rect_img 中心 + 确定性 offset（U[-100,100]² / U[-200,200]²） |
| m1d_train | 1102 | coarse/refiner 目标 = `params` GT 点击（映射图像坐标）+ 同分布 offset |
| **demo 新增** | **835** | `qgis/*/demo.json` 中 `action=click`、`target_rect` 非空、screenshot resolve 后**不在 fresh55 的 55 张图**中的行；coarse/refiner 目标 = `target_rect` 中心（xyxy 屏幕→图像）+ 同分布 offset |

- 三源按各自顺序拼接，总训练行 **2153**；特征：Florence-2-base 冻结 `_encode_image` 24×24×768 → 固定随机投影 128（同 M208–M213 seed 20261216）：
  - full 全图：旧 1318 行缓存 `m208_full_feats.npy` + 新 demo 835 行 `m214_demo_full.npy`；
  - 256/512 裁剪：旧 1318 行缓存 `m209_crop256_train.npy` / `m210_crop512_train.npy` + 新 demo 835 行 `m214_demo_crop256.npy` / `m214_demo_crop512.npy`（crop 以 GT 中心 + 确定性 offset，offset 同 U[-100,100]² / U[-200,200]²）；
- 文本：GPT2 wte 均值 768；pointer 头/损失/seed/超参与 M208–M211 完全相同（coarse 无权重，refiner 256/512 用 M211 中心加权 `w=1+3*exp(-0.5*(d/0.15)^2)`）；
- 训练：全部 2153 行一次全量拟合（不是 LOOCV；fresh55 留出）3 个头；测试融合 D=`0.75*S256+0.25*S512`（同 M211 主臂，不在 fresh55 调权重）；
- 特别核对：fresh55 的 55 张图/行与新增 835 行 resolve 交集 = **0**；m1d_train 与 audit 的旧训练行照常保留（无 fresh55 行）。

## 2. 评估（同一 fresh55，M213 定义不变）

- 同一 55 行/55 图（20 未用 chain；`Click the combobox` 43 + `Click the button` 12）；`target_rect` xyxy→图像坐标命中判据不变；
- 报 coarse / hit256 / hit512 / D-blend / hit_any、目标落进 256/512 crop 覆盖率、按指令模板拆分（43 combobox vs 12 button）、逐行预测；
- 同集 8B 参照沿用 `M213` 的 **9/55=16.4%**（同 55 行无变化，不重跑）；同时报 M213 学生 0/55 对照；
- 与 M213 一样 0 新采集；不声称跨软件。

## 3. 判据（锁定）

| fresh55 学生 D-blend cascade | 判定 |
|---|---|
| **≥40% 且 > 8B 16.4%** | 强通过：补数据显著改善，同集超过 8B |
| **20–40%**（或 ≥40 未超 8B） | partial：记录按模板/链的改善与剩余差距 |
| **<20%** | fail：停当前 10⁸ 深度 pointer 架构调参；记录并转更强 UI 预训练模型或新采集/任务重定义 |

## 4. 边界

- fresh55 仅 2 种通用指令、55 图、combobox 多在上方工具栏（含重复布局/大矩形）；新增 demo 训练分布与之接近（同软件、部分同链不同图），**跨链/跨软件泛化仍未被证明**；
- 训练新增 835 行来自 demo（890 行中除 fresh55 外）；m1d_train/audit 与该 835 行有图像重叠（同图不同任务/重复），只影响训练权重冗余，不影响 fresh55 留出；
- 8B 4-bit 零样本结果来自 M213 同 55 行；学生与 8B 均单 QGIS；非闭环、非对外主张；参数同 ~130M；
- 若 <20%，不再在同一新鲜集上换随机种子/调权重（防过拟合）。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | 预注册：旧 1318 + demo 835（排除 fresh55 图）扩到 2153 行重训 3 头；同一 fresh55 复测；强通过 ≥40% 且 >8B 16.4%，20–40% partial，<20% fail 转架构/采集 |
