# M3-s 执行手册：两臂都用 `--crop-follow`

> 日期：2026-12-10　预注册：`M3R_PREREG.md` v1.2　仪器审计：`M3S_CROP_AUDIT.md`
> 目的：把"裁剪仪器"从 **41% 训练行可用** 修到 **100%**，再看 30 标签的成绩有没有变。
> 预算：2 次训练（各约 75 分钟，均 <90），0 采集。
> **抖动是 24 不是 120**：follow 的框只有约 24.5px 余量，±120 会把边缘目标推出框（17% 标签误差、最大 55px > 按钮半高）。见 M3S_CROP_AUDIT.md §2.6。

---

## 0. 跑之前（30 秒）

```powershell
cd D:\work\code\nanoGPT
$env:PYTHONIOENCODING='utf-8'
python experiments/computer_use/check_crop_fit.py `
  --data artifacts/computer_use_inloop/tk_wide/demo_merged.json `
  --data artifacts/computer_use_inloop/tk_distinct/demo.json `
  --per-shot --crop 161,227,1072,508
```

必须输出 `FIT: OK`（框外 0、归一化越界 0）。不是 OK 就不要开训。

---

## 0.5 开跑前已验证过的东西（2026-12-10）

| 项 | 状态 |
|---|---|
| 训练侧 `--crop-follow` 构建/前向 | ✅ `--mode build` 打印 `crop=per-shot(38 shots, 1072x508)`；`--mode dry` 前向 loss 15.275 / 16.044 |
| 12 标签固定框路径（回归） | ✅ `--mode dry` loss 14.166 / 13.489，未被改动影响 |
| 评测侧 `--crop-follow` | ✅ 用旧 checkpoint 跑 2 trial：正常出图、正常点击、`[summary] 1/2`；结果 json 每个 run 记录 `crop_follow: true`、每个 trial 记录自己的框（154,209 / 173,238） |
| 资源 | ✅ D: 剩 1853 GB；RTX 3060 12 GB（空闲 11.2 GB）；两个目标 work 目录尚不存在（干净）；无残留 python 进程 |

评测冒烟用的是**旧（坏框）checkpoint**，所以 1/2 这个数字没有意义——它只证明**管线通**，不代表修复后的水平。

## 1. 臂 A：有前缀的 30 标签（tk_wide，1080 对）

```powershell
$env:PYTHONPATH='experiments\computer_use\timm_stub'; $env:TRANSFORMERS_OFFLINE='1'
& artifacts\audit_env\Scripts\python.exe experiments/computer_use/finetune_florence_tk.py `
  --dataset tk_wide --mode train --epochs 15 --seed 1 `
  --crop "161,227,1072,508" --crop-follow --crop-jitter 24 `
  --work artifacts/computer_use_inloop/florence_tk_wide_s `
  --out results/computer_use/m3s_a_florence.json
```

评测（**必须同一个 `--crop-follow`**，否则几何对不上）：

```powershell
foreach ($h in 1,2,4) {
  & artifacts\audit_env\Scripts\python.exe experiments/computer_use/m3e_online.py `
    --arm florence --ckpt artifacts/computer_use_inloop/florence_tk_wide_s/final.pth `
    --crop "161,227,1072,508" --crop-follow `
    --horizon $h --trials 12 --seed 600 --labelset wide `
    --out results/computer_use/m3s_a_online.json
}
```

## 2. 臂 B：无前缀的 30 标签（tk_distinct，270 对）

```powershell
& artifacts\audit_env\Scripts\python.exe experiments/computer_use/finetune_florence_tk.py `
  --dataset tk_distinct --mode train --epochs 15 --seed 1 `
  --crop "161,227,1072,508" --crop-follow --crop-jitter 24 `
  --work artifacts/computer_use_inloop/florence_tk_distinct_s `
  --out results/computer_use/m3s_b_florence.json
```

```powershell
foreach ($h in 1,2,4) {
  & artifacts\audit_env\Scripts\python.exe experiments/computer_use/m3e_online.py `
    --arm florence --ckpt artifacts/computer_use_inloop/florence_tk_distinct_s/final.pth `
    --crop "161,227,1072,508" --crop-follow `
    --horizon $h --trials 12 --seed 600 --labelset distinct30 `
    --out results/computer_use/m3s_b_online.json
}
```

---

## 3. 跑完先核这三件事

1. 两次训练日志里都有 `[cfg] per-shot crop: N screenshots, size {(1072, 508)}`；
2. 在线结果 json 里 `"crop_follow": true`、每个 trial 有 `"crop"` 字段（**旧结果没有这个字段**，这是本次新加的）；
3. 臂 A 的 H=1 与旧下界 **64%（三种子，极差 8pt）** 对比。

## 4. 判定（预注册锁定）

| 臂 A 的 H=1 | 判定 | 后续 |
|---|---|---|
| **≥78%** | **仪器是主因**：旧 64% 被错标严重压低 | 30 标签结论整体重写；C13 的能力带段落换数 |
| 64–78% | 部分 | 报"修复后 X%"，并说明旧值为何偏低 |
| **≤64%** | 仪器不是主因 | 旧数字可当能力值；臂 B 按原判据解释前缀假设 |

臂 B 判据不变：**≥80% ⇒ 前缀混淆是主因**；64–80% 部分；≤64% 不是。

## 5. 已知注意点

- **训练日志里的 `held-out hit` 在 `--crop-follow` 下曾经是错的（2026-12-10 已修）**：
  `evaluate()` 解码时用的是 `CROP`/`TASK_CROP`，没有走 `crop_box_for()`，而 follow 模式下两者都为空，
  于是它把裁剪坐标当成整屏坐标解码——臂 A 的 ep4 打印 `median=846px` 就是这个 bug，不是模型差。
  同一 bug 也让 `student.pth` 的挑选（按 held-out 最优）失效。
  ⇒ **臂 A 一律用 `final.pth`**，训练结束后用修好的代码重算一次留出：
  ```powershell
  & artifacts\audit_env\Scripts\python.exe experiments/computer_use/finetune_florence_tk.py `
    --dataset tk_wide --mode eval --crop "161,227,1072,508" --crop-follow `
    --eval-ckpt artifacts/computer_use_inloop/florence_tk_wide_s/final.pth `
    --out results/computer_use/m3s_a_heldout.json
  ```

- 臂 A 的 36 个布局仍来自 11 张截图 × 4 个窗口位置，**每标签 36 对**；臂 B 是 9 布局 × 30 = 270 对（每标签 9 对）——臂 B 欠训是设计内的，所以它的判据阈值才设在 80%；
- `--crop-follow` 只决定"窗口在哪"，不改变框的尺寸（1072×508），所以放大倍率与 C13 的几何条件一致；
- 评测侧用该 trial 的按钮并集中心来定框（只确定窗口位置，不参与预测），属"能看到整个应用窗口"的合理假设。
