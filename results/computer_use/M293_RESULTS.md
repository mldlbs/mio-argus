# M293 结果：fresh QGIS 三动作有序序列（正向/反向）**fail 4/6**（反向 3/3；正向 trial2/3 首步 Show Map Tips 点击后 checked 未翻转）

> 日期：2026-12-18　预注册：`M293_PREREG.md`（2 序列×3=6 trials/36 步；6/6 strong、5/6 partial、≤4 fail；restored<6 中止）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **35.5 秒**（计 0.6 训练分钟）；live 脚本 **1.64 分钟（98.6s）**；今日训练预算 **10.2/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408，base_pool 238/dd0；UIA-only M244 池 + M220 策略 + bridge checked 每步验证）

| Trial | 序列 | 步结果（checked 轨迹） | restored | 完整成功 |
|---|---|---|---|---:|
| 1 | 正向 MapTips→MapTips→Unplaced→Unplaced→Filter→Filter | 6/6 步成功：True→False→True→False→True→False（final 回基线） | True | **True** |
| 2 | 正向 | Step1 Show Map Tips top1 精确/安全/clicked，但 1.0s 后 checked 仍 True（未翻转）→ break（1/6 步） | True | **False** |
| 3 | 正向 | Step1 同样 clicked 但 checked 仍 True（未翻转）→ break（1/6 步） | True | **False** |
| 4 | 反向 Filter→Filter→Unplaced→Unplaced→MapTips→MapTips | 6/6 步成功：False→True→False→True→False→True | True | **True** |
| 5 | 反向 | 6/6 步成功（同轨迹） | True | **True** |
| 6 | 反向 | 6/6 步成功（同轨迹） | True | **True** |

- **预注册判定 fail 4/6**：未达 strong/partial；正向 1/3、反向 3/3；总步数 26；restored 6/6、recovery_used 全 False、ping 6/6；final symdiff 集合 {0,1}（trial4/5 symdiff=1，其余 0）；final pd 0.0030/0.1769/0.1682/0.0404/0.0418/0.0004。
- 失败点：正向 trial2/3 Step1 `Show Map Tips` 策略 top1 精确、安全闸通过、clicked=True，但 1.0s 后 bridge checked 仍为 True（预期 False）；本轮未触发 recovery（该步 break 后无恢复流程，最终 state==baseline 因未改变）；trial4–6 反向序列中 `Show Map Tips` 作为第 5/6 步时翻转/恢复全部成功（3/3）；属**首步点击未生效/时序或焦点瞬态**（非选择错误/非越权点击），原因未定；按预注册记 fail，未重复同配置。
- trial_seconds：11.52 / 3.54 / 3.52 / 11.56 / 11.38 / 11.14s（失败 trial 因 1 步即 break 较短）；0 采集、未重训 Florence；无输入/保存/写文件。

## 2. 边界

- fresh QGIS pid 10408/base_pool238/dd0；3 动作正向/反向 6 步序列 ×3；以 bridge checked 为主验证；正向 2 次首步 Show Map Tips 点击后 checked 不变（transient/focus），反向 3/3 全过；整体 4/6 fail；M289/M291 两动作序列 6/6、18/18 strong 仍成立，但**三动作正向序列未成立**；不主张任意长序列/像素严格归零（final pd 最大 0.1769、symdiff 1 已记录）；0 采集、未重训 Florence；中断路线仍停止。

## 3. 下一步（`M294`：更新 M5 报告 v1.20 纳入 M293 三动作序列 fail 4/6 边界）

- 将 M293（正向 1/3、反向 3/3；trial2/3 首步 Show Map Tips clicked 但 checked 不变；restored 6/6、recovery 0、覆盖逐 step；final pd/symdiff 记录）作为三动作序列负结果/边界追加进 `M5_REAL_GUI_REPORT.md`（v1.20；更新 M5-5/复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；不宣称三动作序列成立；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M293：fresh QGIS 三动作正/反向序列 fail 4/6（正向 1/3，trial2/3 首步 Show Map Tips clicked 但 checked 未变；反向 3/3；restored 6/6、recovery 0、final symdiff 0/1、final pd 0.0004–0.1769）；不宣称三动作序列成立；下一步 M294 更新 M5 报告 |
