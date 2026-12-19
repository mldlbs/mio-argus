# M344 预注册（blocking-instrument 现场标定）：VS Code 隔离 Electron——像素点击/输入 → Ctrl+S → 临时文件终局验证

> 日期：2026-12-19（今日训练预算 4.0/600 分钟；采集 0/2；本步 **0 训练、0 采集**）；live ≤10 分钟
> 背景：`M343` 判定 M5-V 候选 VS Code 隔离 Electron（1456×908、std 34.54/1,154 色、临时 profile+scratch 目录）最易形成文件型机械终局验证。本步标定：像素点击编辑区→键盘输入固定 token→Ctrl+S 保存→直接读临时文件确认内容改变（验证器独立于 UIA/磁盘文件；策略侧只看像素，不读取 UIA/可访问名）。
> `moves:` M5-V 主线（不依赖 UIA 的应用，像素为主）：标定 Electron（VS Code 隔离）像素动作 → 磁盘文件机械终局验证链路。
> `expected_delta:` 在 `artifacts/computer_use/m5v/vscode_scratch/m344_note.txt` 写入种子内容；用临时 `--user-data-dir`/`--extensions-dir` 启动 Code.exe 打开该文件；等窗口/渲染 std≥5；像素点击编辑区中心→输入 `M5V_OK`→Ctrl+S 等 1s；读文件验证包含 `M5V_OK` 且内容与基线不同；**calibration-ok = 渲染成功且文件含 token；partial = 窗口渲染但文件未变更/无 token；fail = 无窗口/错误**；关闭/终止仅本次启动 pid；0 训练/0 采集。
> `stop_rule:` 一次现场标定 ≤10 分钟；0 训练/0 采集；仅临时 user-data-dir/extensions-dir + 项目 artifacts 内 scratch 文件；不碰个人 profile/vault/网络/登录/用户文件；仅终止本次启动 pid；失败一次记录停止不循环；QGIS pid 10408 不触碰；不重训 Florence。

## 1. 协议
1. 重置 `m344_note.txt` 为 `seed: M5V_BASE\n`；临时 profile 目录置于 `%TEMP%\m344_vscode_profile` / `m344_vscode_ext`（每轮清理/重建）；
2. `Popen(Code.exe, --user-data-dir TMP --extensions-dir TMPEXT --new-window m344_note.txt)`；win32gui 新 pid 窗口 ≤20s；focus；等 3.0s；
3. 截窗统计渲染（std≥5 判定）；像素点击窗口内编辑区中心（约宽 50%、高 55% 处）；`pyautogui.write("M5V_OK", interval=0.05)`；`Ctrl+S`；等 1.2s；
4. 读 `m344_note.txt` 判断是否包含 `M5V_OK` 且 != baseline；记录文件前后摘要（长度/是否含 token，不保存无关内容）；
5. 关闭窗口（WM_CLOSE）→ 终止仅本次启动 VS Code 进程树；核对无残留；清理临时 profile 目录（仅 `%TEMP%\m344_vscode_*`）。

## 2. 判定（锁定）
- **calibration-ok**：窗口渲染 std≥5 且保存后文件包含 `M5V_OK`（内容改变）；
- **partial**：窗口渲染成功但文件未含 token/未改变；
- **fail**：无窗口/启动失败/文件缺失。

## 3. 边界
- 仅隔离 VS Code 单文件 scratch 标定；策略不使用 UIA；验证器仅读磁盘文件；不主张任务/策略成功；0 训练/0 采集。
