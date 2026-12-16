# M208 结果：Florence-2 空间 token + 跨模态 pointer 头 **partial 通过**——cascade **33.8%**（coarse 40.3%，refiner 16.7%）

> 日期：2026-12-16　预注册：`M208_PREREG.md`（cascade ≥50% 且 oracle refiner ≥55% 强通过；30–50% partial；<30% fail）
> 成本：**0 采集**；Florence 特征提取+缓存 198s + 4 折 pointer 训练 1.1 分钟；今日训练预算 **21.9/600 分钟**

---

## 1. 结果（216 行真实 QGIS 冻结集，4 个 task 组 LOOCV）

| 指标（held-out） | M206 | M207 | **M208（Florence 24×24 + pointer）** | 教师参考 |
|---|---|---|---|---|
| coarse-only hit | 1.9% | 1.4% | **40.3%** | A1 43.1% |
| oracle-crop refiner hit | 8.3% | 3.7% | **16.7%** | — |
| **cascade hit** | 5.1% | 3.2% | **33.8%** | A3u **62.5%** |

**逐 task 组**：

| task 组 | n_test | coarse hit | oracle refiner | **cascade** | 教师 A1 | 教师 A3u |
|---|---|---|---|---|---|---|
| w26_v2_r00 | 34 | 50.0% | 14.7% | **47.1%** | 50.0% | 64.7% |
| w26_v2_r01 | 34 | 58.8% | 14.7% | **38.2%** | 50.0% | 64.7% |
| w27_r00 | 74 | 40.5% | 18.9% | **33.8%** | 39.2% | 62.2% |
| w27_r01 | 74 | 27.0% | 16.2% | **25.7%** | 40.5% | 60.8% |

- 预注册判定：cascade 33.8% 落在 **30–50% partial**（强通过需 ≥50% + oracle ≥55%）；**首次显著高于 M206/M207**（+30.6/+28.7pt）。
- 部署参数量：Florence vision_tower+image_proj **91.2M** + GPT2 wte **38.6M** + 两个 pointer 头 **0.54M** ≈ **130.3M（~1.3×10⁸，略高于 1e8，如实记）**；
  训练用 Florence 完整模型仅用于冻结 `_encode_image` 空间特征提取（24×24×768，随机投影到 128 维）；未微调大模型。

## 2. 拆解：进步来自 coarse，瓶颈转到 refiner

1. **coarse 头成功**：Florence 768 空间特征 + 指令 query attention/pointer 让整图定位从 1.9%/1.4% 跃升到 **40.3%**，
   已接近教师 A1 的 43.1%（四组中两组 ≥/接近教师）；说明空间 token + 跨模态 pointer 是有效架构方向，不是数据/标签问题。
2. **refiner 头拖后腿**：oracle-crop refiner 仅 **16.7%**（教师 A3u 62.5%），导致 cascade 33.8% 反而低于 coarse 40.3%
   （部分原本 coarse 命中的样本被 refiner 推走）。
3. 原因假设（下一轮验证，不再对同配置调参）：
   - 512 crop→768 放大仅 1.5×，24×24 网格每 cell 对应 21.3 截图 px；目标框高约 12px（小于一个 cell），输出分辨率不足；
   - refiner 训练目标混合教师 A3u 与 1102 GT jitter（879 个合成 jitter vs 182 教师行），GT jitter 可能主导/引入偏移分布不匹配；
   - 教师 A3u 从 512 crop 再放大到 1024 得 62.5%，学生 768 + 24×24 grid 需要更小 crop（更高倍数）或更细网格。

## 3. 边界

216 行 / 4 task 组 / 单 QGIS；冻结 Florence/ImageNet-类特征 + GPT2 词嵌入；教师仅缓存点（无 logits）；离线，非闭环；
partial 只说明方向有效，远未达到替代 2B/8B 或 10^10 目标；参数略超 1e8（130M）；教师 A3u 62.5% 仍为当前上限参照。

## 4. 下一步（`M209`，按 partial 分支数据/分辨率升级）

- **修 refiner（不动 coarse 已成功的部分）**：用 **256×256 crop 放大到 768（3×）** 细化，24×24 grid 每 cell ≈10.7 截图 px，
  可解析 12px 高按钮；用 GT 中心/点击点作 refiner 监督（audit 训练折 rect 中心 + m1d GT，裁剪中心=coarse/GT + ±≤90px 的确定性抖动），
  不再混入 512-crop 的教师 A3u 偏移；test 时用 M208 保存的 coarse 预测点裁 256 → 新 refiner → cascade；
- 判据（锁定在 M209 预注册）：4 组 LOOCV，oracle refiner ≥55%、cascade ≥50% 强通过；30–50% partial；<30% 则停 256-refiner 路线并考虑多尺度/反馈；
- 不允许再调 M208 同配置；0 新采集；今日剩余预算 ~578 分钟。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | M208 Florence 24×24 spatial tokens + 跨模态 pointer 头：coarse 40.3%（教师 A1 43.1%）、oracle refiner 16.7%、cascade 33.8% vs M206/207 5.1/3.2%；partial 通过；瓶颈转 refiner；下一步 M209 256 crop 3× 精修 |
