# M345 预注册（blocking-instrument 现场标定重试一次）：VS Code 隔离 Electron——修正聚焦/点击区域（4s 等待、35%/45% 点击、Ctrl+1、Ctrl+End）

> 日期：2026-12-19（今日训练预算 4.0/600 分钟；采集 0/2；本步 **0 训练、0 采集**）；live ≤10 分钟
> 背景：`M344` VS Code 隔离标定 partial——窗口渲染正常（std 22.12/1,214 色）但点击 [1280,764] 输入 `M5V_OK`+Ctrl+S 后 scratch 文件未变（疑焦点/点击区域或首启提示遮挡）。本步按 §5 做第 2 次尝试（改参数：更长等待、编辑区点击、Ctrl+1 聚焦编辑组、Ctrl+End、换行+token），不放宽判定。
> `moves:` M5-V 主线（不依赖 UIA 的应用，像素为主）：重试 Electron（VS Code 隔离）像素动作 → 独立 scratch 文件终局验证，验证聚焦修正是否打通文件写入链路。
> `expected_delta:` scratch `m345_note.txt` 种子 `seed: M5V_BASE\n`；临时 profile/extensions 启动打开；窗口出现后等 **4.0s**（若 render std<5 再等 2.0s）；点击窗口 **35% 宽 / 45% 高**；`Ctrl+1` → `Ctrl+End` → 输入 `\nM5V_OK`（间隔 0.06）；等 0.6s → Ctrl+S → 等 1.5s；读文件验证包含 `M5V_OK` 且与基线不同；**calibration-ok = render std≥5 且文件含 token；partial = 渲染成功但文件未变；fail = 无窗口/异常**；关闭/终止仅本次启动 pid；0 训练/0 采集。
> `stop_rule:` 一次重试 ≤10 分钟；0 训练/0 采集；仅临时 `%TEMP%\m345_vscode_*` + `artifacts/computer_use/m5v/vscode_scratch/m345_note.txt`；不碰个人 profile/vault/网络/登录/用户文件；仅终止本次启动 pid；若再次 partial/fail（第 2 次非 ok）则不再重复同配置，下一轮改测 Scribus 等其他非地图候选；QGIS pid 10408 不触碰；不重训 Florence。

## 1. 协议（同 M344，聚焦/时序修改）
1. 重置 `m345_note.txt` = `seed: M5V_BASE\n`；删除/重建 `%TEMP%\m345_vscode_profile`、`%TEMP%\m345_vscode_ext`；
2. 启动 `Code.exe --user-data-dir TMP --extensions-dir TMPEXT --new-window NOTE`；win32gui 找窗 ≤20s；SetForegroundWindow；等 4.0s；截图统计 render，若 std<5 再等 2.0s 复测；
3. 点击窗口 35% 宽 / 45% 高（编辑文本区，避开侧栏/欢迎）；`Ctrl+1`（聚焦编辑组）；`Ctrl+End`；`pyautogui.write("\nM5V_OK", interval=0.06)`；等 0.6s；`Ctrl+S`；等 1.5s；
4. 读文件（是否含 token/内容变化）；关闭/终止仅本次 pid；清理核对；记录 JSON。

## 2. 判定（锁定，同 M344）
- **calibration-ok**：窗口渲染 std≥5 且保存后文件包含 `M5V_OK`（内容改变）；
- **partial**：窗口渲染成功但文件未含 token/未改变；
- **fail**：无窗口/启动失败/文件缺失。

## 3. 边界
- 仅隔离 VS Code 单文件 scratch 重试标定；策略不使用 UIA；验证器仅读磁盘文件；不主张任务/策略；0 训练/0 采集。
