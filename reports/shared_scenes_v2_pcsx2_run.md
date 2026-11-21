# shared-scenes-v2 镜像 PCSX2 冷启动运行验证（2026-11-21）

## 对象与证据

- 镜像：`build/shared-scenes-v2/core-menu-research.iso`
- SHA-256：`bf220b315ede54d4eec59b747f68594fd86fac26da967916dd1ab44d2cab3513`
- 模拟器日志识别：SLPM-66363，v1.02，ELF CRC `D964B2C8`（修改后 ELF 已执行）
- 模拟器：PCSX2 2.8.2（本机解包 AppImage），软件渲染（窗口状态栏 Software，639x447 1x），输出静音
- 方法：按 `pcsx2_local_testing.md`——独立 `Xvfb :97`（1024x768x24）、`XDG_CONFIG_HOME` 指向 `build/pcsx2` 隔离配置、xdotool 按键（按住约 0.3 秒）、`xwd -root -silent` 截图后按 XWD 头手工解析转 PNG
- 自动化脚本：`tools/run_opening_verify.py`（冷启动，不使用即时存档）
- 截图目录：`build/shared-scenes-v2/verify/`（43 张 PNG + verify_log.json；build/ 不入库）
- 模拟器日志：`build/pcsx2/PCSX2/logs/emulog.txt`

## 输入序列

脚本分三阶段（详见 verify_log.json）：

1. 电影阶段：28 次 Cross（K），每次间隔约 3 秒，跳过开场影片；
2. 标题阶段：一次 Start（Enter）。注意标题画面只响应 Start，且闲置约 20 秒会回到演示循环（首轮 40 次全 K 的失败运行确认了这一点）；
3. 对白阶段：30 次 Cross 推进开场事件，每次截图。

## 验证结果

- 冷启动成功：BIOS 快启、开场影片、标题画面「PUSH START BUTTON」（movie_28 及失败轮的 dialog_30）均正常，无黑屏死机。
- 新游戏可进入：标题按 Start 后进入开场事件。
- **中文开场事件在游戏内实际显示**：
  - dialog_26：「＊「喂，杨格斯，听好。／我累了，要睡一会儿。／绝对别碰这个壶，听见没？」」（对应 `translation/opening_events_draft.json` 83:0000 前三段）
  - dialog_27：「＊「要是敢违背你老爸／杨帕大人的话，／就再罚你一次！」」
  - dialog_29：「杨帕「呼噜——呼噜」
- 上述画面中的新增字形（喂、杨、帕、噜等）均正常渲染，未见缺字方块、乱码或文本框截断；三行排版与原文一致。
- 截图链路存在已知竖纹和颜色异常（XWD 转换限制），不能据此判断细微字形边缘质量。

## 新发现：绘本旁白未翻译

开场绘本旁白（「パルミド地方と呼ばれるところの…」「『ヤングライオン団』と呼ばれる盗賊団が…」等，dialog_03–dialog_20）**仍显示日文**。该段不在 `opening_events_draft.json`（仅覆盖 83: 组 483 条）内，所属消息槽尚未定位。这不是回归——此前验证过的「开场中文」一直指 83: 组的老爹场景。绘本旁白是新的待提取、待翻译目标。

## 限制

- 仅验证开场事件前段（约 30 次按键进度）；犍陀多等官方术语名所在的后续对白、菜单、道具、战斗提示、42 个共享场景槽与牢房槽的游戏内显示均未在本轮走到。
- 未验证存档/读档、声音、全通关流程。
- 截图仅供人工核读，未做像素级自动比对。

## 关键截图 SHA-256

- dialog_26.png（老爹首段中文）：`3df236c2aff7f52dbbbc0067852dcf909f9cc6ad7a3b3936c82fab7d6c8d962b`
- dialog_27.png（杨帕大人）：`e8dae238bb7cdd600e6a541d8bb264c62e186135c654682babf28fb65f9a9e06`
- dialog_29.png（杨帕睡觉）：`a91bc6b33330221db9cf5c33cb2363d4ea7f1bcd833dd3d4cd7bebbc5ce86b56`
- movie_28.png（标题画面）：`1c7b06ccbf076656c290a80747f2ae63c45582ee3ad03900335e22fc90e27993`

全部 43 张截图的哈希可在验证环境用 `sha256sum build/shared-scenes-v2/verify/*.png` 重算核对。
