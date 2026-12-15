# M109 结果：`torch.compile` 本机不可用；`cudnn.benchmark` 仅 +5.4%（未达 10%）——但发现 **image_processor 占 ~50 ms/步**

> 日期：2026-12-15　预注册：`M109_PREREG.md`（判据：≥10% 且输出一致 ⇒ 在线复核；<5% 或不可用 ⇒ 闭格）
> 成本：**0 训练 / 0 采集**；离线基准墙钟 ~1 分钟（读现有 `eval_distinct2` 12 帧）

---

## 1. 离线基准（`experiments/computer_use/bench_runtime.py`）

设置：`florence_tk_distinct2/student.pth` fp16、1072×508 裁剪、`beams=3`、`max_new_tokens=8`（与线上 `--policy fast --max-new-tokens 8` 一致）；12 个未见布局帧 × 2 次重复；每臂 3 次 warm-up 后取中位。

| 臂 | generate 中位 | 相对 eager | 输出一致 | 备注 |
|---|---|---|---|---|
| **eager（基线）** | **159.35 ms** | 1.00× | — | 另有 `processor` 中位 **52.2 ms**（不计入 generate 中位） |
| `torch.compile`（vision_tower + language_model） | — | — | — | **不可用**：`InductorError: Failed to find C compiler`（本机无 cl/gcc/clang） |
| `cudnn.benchmark=True` | 151.13 ms | **1.054×（省 8.2 ms）** | ✅ 12/12（框差 0） | 未达 ≥10% |

**投影在线步时**：`189 − 8.2 = 180.8 ms`，仍 >169 ms（1/100 门槛）。
按预注册：编译臂不可用；可用臂仅 +5.4%（<10%）⇒ **不进入在线复核**。

注：两次基准的绝对时间有噪声（eager 137.8 与 159.4 ms；`cudnn.benchmark` 与 eager 同会话内比较才可比）；GPU 当时利用率约 26%、显存 1.1 GB 被其它进程占用。

## 2. 测量中发现的新事实：**预处理占 ~1/4 步时**

单独 profile 同一个 `AutoProcessor` 调用：

| 组件 | 中位耗时 |
|---|---|
| **`image_processor`（1072×508 → 768×768 BICUBIC + normalize）** | **42.2 ms** |
| `tokenizer` | 0.1 ms |
| 整个 processor（含 merge） | 40.9 ms |

⇒ `189 ms` 步时中，**图像预处理约 42–52 ms（22–27%）**，比 `cudnn.benchmark` 能省的 8 ms 大 **5–6 倍**。
且它与模型生成分属不同阶段：若用 GPU/更快的等价路径做 resize+normalize，理论上可省 **~35–45 ms**，投影步时 **~145–155 ms**（1/110–1/120 量级）——**这是 M109 设计里没有覆盖的运行时路径**（M41 的“模型 169 ms”把 processor 算进去了）。

## 3. 判定与下一步

- **M109 的两个臂都不达 ≥10%**；`torch.compile` 受本机缺 C 编译器阻塞。
- 但预注册说“没有任何运行时路径 ≥10%” ⇒ 目前**还不能**说已穷尽，因为预处理路径本轮未测、且已定位到 ~42 ms 大头。
- 下一步 `M110`：单独预注册**预处理优化**（GPU torch BICUBIC resize + normalize，或等价快速路径），判据：同 12 帧上 `image_processor` 从 ~42 ms 降到 ≤10 ms，且模型输出框与 eager 差 ≤2px；通过则做在线 6-trial 复核，有望把 cost 推到 **~1/100**。

## 4. 记分板（未变）

apps **5/5 ✅** · steps **20/20 ✅** · vs_big_model **✅** · cost **~1/90 ❌** · offline **✅** = **4/5**

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-15 | v1.0 | torch.compile 不可用（无 C 编译器）；cudnn.benchmark +5.4%（180.8 ms 投影，未达 1/100）；发现 image_processor ~42–52 ms 为最大可动运行时项；提议 M110 预处理优化 |
