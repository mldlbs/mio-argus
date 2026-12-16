# M206 预注册：**2B GUI-Actor A3u active-zoom 教师 → 10⁸ ViT 学生蒸馏试点**（真实 QGIS 216 条冻结集）

> 日期：2026-12-16（今日训练预算 14.7/600 分钟；0 采集）
> 背景：`M205` 改写指令失败说明手工排序器无语义泛化；`M204` 只验证易任务闭环。按 `M205` 规则转向教师蒸馏：
> 用已有 **GUI-Actor-2B A3u** 教师输出（`layered_A1.json` / `layered_A3u1024.json`，216 条真实 QGIS 冻结集，A1 43.5%、A3u 62.5%）
> 训练 **10⁸ 级学生**（frozen ViT-base-224 86M + 轻量指令编码 + 小 MLP 头），测试两级 active-zoom 行为能否被蒸馏进 10⁸。
> `expected_delta:` 任务按 52 个 task 分组的 5-fold（无同 task 泄漏）；
> 若学生 cascade top-1 @target-rect 达到 **≥50%**（≥80% 教师 62.5%）且 oracle-crop refiner ≥55% ⇒ 强通过，可替代 2B active-zoom 行为；
> 30–50% ⇒ partial（记录瓶颈在 coarse 还是 refiner）；<30% ⇒ fail，记录并升级学生输入分辨率/数据（加 1102 GT、tile/512 输入），不再调同一特征。
> `stop_rule:` 一次 5-fold 蒸馏试点（≤90 分钟）；不新增采集；若 fail 不在同一配置加 epoch；教师资产仅用已缓存的 A3u/A1 输出（不依赖未安装的 `gui_actor` 包）。
> 成本：0 采集；216 全图 + 216 教师裁剪 + 216 推理裁剪的 frozen ViT 特征（约 2–4 分钟）+ 小头训练（秒级），今日预算约 19/600 分钟。

## 1. 数据与教师

- `artifacts/computer_use_inloop/audit_manifest.json`：216 行真实 QGIS 冻结集（52 条 task/chain：w26_v2 + w27，含 image、instruction、rect_full（xyxy screen）、rect_img（xyxy image 1536×864））；
- 教师 `layered_A1.json`（教师粗定位 A1，px 为图像坐标）与 `layered_A3u1024.json`（A3u 最终点，px 图像坐标）；缓存命中率参考 43.5% / 62.5%；
- 学生输入只允许 **截图 + instruction**（不读 affordance/UIA 候选标签；评测用 rect_img 判命中）；
- 分组 5 折：按 `row["task"]`（52 个 task 字符串）SHA-256 哈希分折，同一 task 的截图不跨折；seed 20261216。

## 2. 学生（10⁸ 级）与蒸馏目标

1. **特征**：frozen ViT-base-patch16-224（86M，`~/.cache`/artifacts 缓存，CLS 768 维）：
   - 全图：原图直接 resize 224×224（保持学生输入统一）；
   - 裁剪：512×512 裁剪（`layered_eval.crop` 同款：中心 ±256，clamp 到图像），resize 224×224；
   - 指令编码：小写 token（字母数字/汉字）hashed bag-of-words 256 维 + 长度/含引号 2 维（确定性 hash，无外部文本模型）。
2. **粗定位头**（`coarse_mlp`）：输入 [全图 CLS 768 + instr 258] → 128 → 2，输出归一化 (x/W,y/H)；监督 = **教师 A1 点**（不是 GT；蒸馏教师输出/行为），L1 损失，Adam lr 1e-3 wd 1e-3，200 epoch，dropout0.2（5 折在训练折拟合）。
3. **精修头**（`refine_mlp`）：输入 [512 裁剪 CLS 768 + instr 258] → 128 → 2，输出裁剪内相对归一化坐标；
   监督 = 教师 A3u 最终点在**以教师 A1 点为中心的 512 裁剪**中的相对坐标（同 `layered_eval` A3u 管线）；
   同超参、5 折训练；
   - 另评 **oracle-crop refiner**：用教师 A1 裁剪（相同输入）喂学生精修头，映射回全图，测命中（衡量精修头能否模仿教师 A3u 的增益）；
4. **学生 cascade**：学生粗定位点 → 以该点为中心裁 512 → 学生精修头 → 映射回全图；
5. 指标：命中 @target-rect（与 `layered_eval` 相同：最终点落 `rect_img` 内），命中率 / 中位图像像素误差；
   参考：教师 A1 43.5% / A3u 62.5%（216 条）；另报 A3u 在测试折上的 per-fold 参照。
6. 记录每行预测/真值/教师点/学生 cascade 点、误差与分组折；输出 `results/computer_use/m206_teacher_distillation.json`。

## 3. 判据（锁定）

| 5 折 held-out（52 task 分组） | 判定 |
|---|---|
| cascade 命中 **≥50%** 且 oracle-crop refiner **≥55%** | 强通过：10⁸ 学生可蒸馏 2B active-zoom 行为（教师 62.5% 的 ≥80%） |
| cascade **30–50%** | partial：记录瓶颈（coarse vs refiner）；下一步换输入分辨率/数据/架构（不盲目加 epoch） |
| cascade **<30%** | fail：记录边界，不再调同一配置；下一步加 1102 条真值+教师混合训练或 512/tile 输入、更强文本编码器 |
| 过程异常 | 若某项无解/特征提取失败，写 blocker；不伪造缺失 |

**边界**：单 QGIS 冻结集 216 行、教师输出只有最终点（无 logits）、冻结 ImageNet ViT 224 输入（QGIS 文字仅几 px）、指令 hash 非语义模型；
判别命中与教师同口径；即使通过，也不直接等同于 8B 全任务 29.2% 或端到端闭环，仍受 224 输入/无候选/UIA 影响；只作蒸馏方法筛选。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | 预注册：用缓存 GUI-Actor-2B A1/A3u 教师输出蒸馏 10⁸ frozen ViT 学生（coarse+zoom refiner，52 task 分组 5-fold）；≥50% 且 oracle refiner ≥55% 强通过，30–50% partial，<30% fail |
