# 本项目 PCSX2 本地自动测试方式

本文记录 2026-11-21 在当前 Linux 工作区实际使用的方式；路径是本机路径，不保证其他机器相同。它适用于复现实验，不代表已验证游戏完整流程。

## 模拟器、BIOS 与配置

- 模拟器：工作区已有 `build/emu_debs/pcsx2-v2.8.2.AppImage`，先解包到 `build/field_acquisition_probe/app/squashfs-root/`，实际执行 `usr/bin/pcsx2-qt`。来源文件属于本地工具，不提交仓库。
- BIOS：`pcsx2_local/bios/`，由用户本机已有文件提供；不提供、不打包 BIOS。
- 配置：从 `build/wild_config/PCSX2/inis/PCSX2.ini` 复制到 `build/field_acquisition_probe/config/PCSX2/inis/PCSX2.ini`，通过 `XDG_CONFIG_HOME` 指向隔离目录。单独的隔离目录包括临时记忆卡、截图与即时存档，不指向用户的 PCSX2 记忆卡。
- 图形：配置核对 `Renderer = 13`；实际游戏窗口状态栏显示 `Software`。由于 Qt 窗口仍需要合成，日志可能提到 OpenGL / Mesa llvmpipe；这不等于将游戏 GS 选为了硬件渲染。
- 声音：配置中有 `OutputMuted = true`；本次模拟器日志实际显示 `Creating Null audio stream`。测试没有验证声音。
- 分辨率：虚拟屏幕 1024×768×24；游戏显示内部状态栏为 512×448 (1x)。

解包 AppImage（若工作区已解包则无需重复）：

```bash
mkdir -p build/field_acquisition_probe/app
cd build/field_acquisition_probe/app
../../emu_debs/pcsx2-v2.8.2.AppImage --appimage-extract > ../extract.log
cd ../../..
```

GUI 程序及虚拟显示器的启动遵守当前执行环境权限规则；本次通过工具的提权审批执行脚本。不要试图通过其他手段绕过权限审批。

## 虚拟显示器及启动

本次使用工作区已有的 `build/emu/usr/bin/Xvfb-local` 创建独立的 X11 虚拟桌面 `:97`：

```bash
build/emu/usr/bin/Xvfb-local :97 -screen 0 1024x768x24 -nolisten tcp -ac
```

脚本通过设置 `DISPLAY=:97`、`QT_QPA_PLATFORM=xcb`、`XDG_CONFIG_HOME` 和库路径，启动模拟器。概念上等价于：

```bash
export ROOT="$PWD"
export DISPLAY=:97
export QT_QPA_PLATFORM=xcb
export XDG_CONFIG_HOME="$ROOT/build/field_acquisition_probe/config"
export LD_LIBRARY_PATH="$ROOT/build/field_acquisition_probe/app/squashfs-root/usr/lib:$ROOT/build/emu/usr/lib/x86_64-linux-gnu:$ROOT/build/emu/usr/lib/x86_64-linux-gnu/libproxy"
"$ROOT/build/field_acquisition_probe/app/squashfs-root/usr/bin/pcsx2-qt" \
  -batch \
  -statefile "$ROOT/build/field_acquisition_probe/barrel_candidate.p2s" \
  -- "$ROOT/build/out/dq8us_pickup_all_experimental.iso"
```

`-statefile` 读取指定的**即时存档副本**，并不是冷启动验证。即时存档会保留已加载的程序、资源和内存：不能仅凭更换 ISO 就认为资源已经从新盘重读。跨版本或跨 ELF 使用即时存档还可能产生不一致。真正的冷读取需关闭虚拟机，用目标 ISO 启动，读取兼容普通存档并重新进入场景；按照用户要求，冷启动前需先告知用户，不自行走远距离流程。

本次实际自动脚本：

```bash
python3 research/field_message_patch/prepare_barrel_states.py
python3 research/field_message_patch/run_barrel.py barrel_candidate
python3 research/field_message_patch/run_barrel.py barrel_us_table
```

`prepare_barrel_states.py` 校验原 slot 3 的 SHA-256，再在 `build/field_acquisition_probe/` 制作两个副本。`barrel_candidate` 沿用实验盘的内存表；`barrel_us_table` 仅把驻留的通用拾取表换成美版英文表，程序本身仍是汉化版，**不是干净美版的完整对照**。脚本按现有路径和 SHA 值设计，用户另存 slot 3 后会拒绝运行，需先重新检查，不应绕开校验。

`run_barrel.py` 会检查软件渲染和静音配置，启动专属 Xvfb 与 PCSX2、执行输入和截图，结束时终止自己启动的两个进程；不会覆盖用户原始即时存档。它是面向本机的研究脚本，不是通用测试框架。

## 如何输入

该隔离配置中的 `[Pad1]` 把 PS2 按键映射为键盘按键，例如：

| PS2 按键 | 键盘映射 |
|---|---|
| Cross / × | `K` |
| Circle / ○ | `L` |
| Triangle / △ | `I` |
| Square / □ | `J` |
| 十字方向 | 方向键 |
| 左摇杆方向 | `W`、`A`、`S`、`D` |
| Start | Enter |

使用 `build/emu/usr/bin/xdotool` 找到**可见的**模拟器窗口，调用 `windowfocus`，再模拟键盘按下和释放。测试中按键持续约 0.3 秒；太短的一次 `key` 事件曾未可靠触发游戏输入。示例：

```bash
export DISPLAY=:97
build/emu/usr/bin/xdotool search --onlyvisible --name .
build/emu/usr/bin/xdotool windowfocus <上一步得到的窗口ID>
build/emu/usr/bin/xdotool keydown k
sleep 0.3
build/emu/usr/bin/xdotool keyup k
```

这次桶前存档先发一次 K 拿起，再等约 3 秒发一次 K，之后按不同时间截图。键盘事件、窗口焦点和游戏帧率都会影响时序，不能只根据脚本执行成功推断游戏已经接收到操作。

## 如何截图

自动测试不是通过识别游戏画面后由模拟器直接返回视频帧，而是在虚拟 X 桌面抓取当前窗口的画面：

```bash
export DISPLAY=:97
build/emu/usr/bin/xwd -root -silent > build/field_acquisition_probe/example.xwd
```

`run_barrel.py` 再用 Python Pillow 将当前环境的 XWD 像素数据保存为 PNG，输出如：

- `build/field_acquisition_probe/barrel_candidate_after2c.png`
- `build/field_acquisition_probe/barrel_us_table_after2c.png`
- `build/field_acquisition_probe/barrel_antidote_after2c.png`

**限制：**本次 XWD→PNG 转换带明显竖纹和颜色异常，文字仍可辨读，但不适合判断细微字形或画质。这是截图链路的已知问题，不能仅凭这些图判断字体边缘缺陷。用户在 Windows PCSX2 中使用模拟器自身截图可避免依赖这条转换路径。PCSX2 的截图快捷键需以本机设置为准；如使用默认键绑定，通常为 F8。

## 如何保存测试中的即时存档、检查内存

`research/field_message_patch/run_barrel_capture.py` 在隔离配置内向 PCSX2 发送 F1；本次日志显示保存至隔离目录 `build/field_acquisition_probe/config/PCSX2/sstates/` 的 slot 1，**不是用户的 slot 1**。PCSX2 即时存档是 ZIP，可读取其中的 `eeMemory.bin`、`Screenshot.png` 等：

```python
import zipfile
with zipfile.ZipFile('build/field_acquisition_probe/antidote_after.p2s') as z:
    ee = z.read('eeMemory.bin')
    screenshot = z.read('Screenshot.png')
```

本次只读比较了已定位的道具袋条目：药草 261 在 `0x409ea8`，解毒草 262 在 `0x409eac`，每条是小端 `[u16 物品ID][u16 数量]`；这些地址属于**本次状态**，其他版本、状态不应盲套。曾在隔离状态副本中改指定桶的解析后物品 ID 作对照，这不是修改用户存档，也不能证明正常从 ISO 加载的结果。

## 证据及限制

- 桶前用户存档：原始 slot 3 只读取；其 SHA-256 写在 `prepare_barrel_states.py` 中。
- 模拟器日志：`build/field_acquisition_probe/config/PCSX2/logs/emulog.txt`（每次运行可能被覆盖）。
- 文本表对照与桶测试的发现记在 `reports/field_message_audit/README.md`。
- 即时存档内存编辑、热替换文本表和从 ISO 冷加载是不同验证层次。实机截图不能单独证明未触发路径、声音、存档兼容或完整游戏通关。
