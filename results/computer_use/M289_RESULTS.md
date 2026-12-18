# M289 结果：fresh QGIS 上 **两步动作顺序可逆序列 A,A,B,B** **6/6 strong**（24/24 步成功，最终 checked/symdiff 全恢复）

> 日期：2026-12-18　预注册：`M289_PREREG.md`（3 pairs ×2=6 trials，每 trial 4 步；6/6 strong、5/6 partial、≤4 fail；restored<6/6 中止）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **34.6 秒**（计 0.6 训练分钟）；live 脚本 **1.58 分钟（95.0s）**；今日训练预算 **9.1/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408，base_pool 238/dd0；UIA-only 候选池 + M220 策略 + bridge checked 每步验证；每 trial 顺序 `[A,A,B,B]`）

| Trial | 序列 | 步 checked 轨迹 | 4 步全过 | 最终恢复 | recovery | final pd / symdiff | 完整成功 |
|---|---|---|---|---:|---:|---:|---:|
| 1 | MapTips→MapTips→Unplaced→Unplaced | True→False→True→False | ✅ 4/4 | True | False | 0.0547 / 0 | **True** |
| 2 | 同上 | 同上 | ✅ 4/4 | True | False | 0.0012 / 0 | **True** |
| 3 | Unplaced→Unplaced→Filter→Filter | False→True→False→True | ✅ 4/4 | True | False | 0.0068 / 0 | **True** |
| 4 | 同上 | 同上 | ✅ 4/4 | True | False | 0.0017 / 0 | **True** |
| 5 | MapTips→MapTips→Filter→Filter | True→False→True→False | ✅ 4/4 | True | False | 0.0005 / 0 | **True** |
| 6 | 同上 | 同上 | ✅ 4/4 | True | False | 0.0000 / 0 | **True** |

- **预注册判定 strong**：6/6 完整成功、24/24 步 selected/safe/clicked/checked 预期命中、最终 restored 6/6、未用 recovery（0）、final symdiff 全 0、ping ok 6/6；按 seq：2/2、2/2、2/2。
- 每步 top1 精确命中对应 action（MapTips `[1189,49,32,31]`、Unplaced `[835,88,32,31]`、Filter `[54,146,24,23]`，QToolButton/CheckBox）；bridge checked 每步按预期翻转/恢复（Unplaced/Filter 首击 False→True、次击 True→False；MapTips 首击 True→False、次击 False→True）。
- 像素/结构：final pixel diff 0.0000–0.0547（trial1 0.0547 为小残差），final symdiff 全 0；trial_seconds 8.22–8.34s（含固定 1.0s waits 等）；total 95.0s。
- 0 采集、未重训 Florence；无输入/保存/写文件；fresh QGIS 状态全部恢复基线。

## 2. 边界

- fresh QGIS pid 10408/base_pool238/dd0；仅 3 个 checkable actions 的 3 pairs `[A,A,B,B]` ×2，非任意状态序列；以 bridge checked 为主验证（trial1 final 像素残差 0.0547 已记录，不主张像素严格归零）；每步 1.0s 固定等待未做事件优化；UIA-only 候选池 + M220 策略；单软件单机/精确可访问名 caveat 仍在；0 采集、未重训 Florence；中断路线仍停止。

## 3. 下一步（`M290`：更新 M5 报告 v1.18 纳入 M289 顺序可逆序列 strong 结果）

- 将 M289（fresh QGIS 6/6 strong、24/24 步 checked 轨迹全命中、restored 6/6、recovery 0、final symdiff 0、final pd 0–0.0547、trial_seconds 8.22–8.34s）追加进 `M5_REAL_GUI_REPORT.md`（v1.18；更新 M5-5/状态序列与复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M289：fresh QGIS 两步动作顺序可逆序列 A,A,B,B 3 pairs×2=6/6 strong（24/24 步 checked 轨迹正确；restored 6/6、recovery 0、final symdiff 0、final pd 0–0.0547）；下一步 M290 更新 M5 报告 |
