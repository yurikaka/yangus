# 开场中文显示实验

2026-11-21，PCSX2 2.8.2，快速启动用户提供的日版 BIOS，软件渲染，实验 ISO SHA-256 `b29cf3df64c8bea2c7c70a06ec32799f1e5a7832faa9e2110e7a2b8e050643b5`。实验镜像来自原版 ISO，修改独立资源槽 4748 的消息 `83:0000` 三个 UTF-16BE 片段，并通过新增 ELF PT_LOAD 加载含 16 个新增字符的扩展字体；原版字形没有被移除。文字、字形清单分别见 `translation/opening_sample.json` 和 `translation/opening_glyphs.json`，构建哈希及验证结果见 `opening_fpk_build.json`、`opening_font_build.json`、`opening_elf_build.json`、`opening_iso_stage.json`、`opening_iso_build.json`。字体源及许可见 `font_and_elf.md`。

实际从开场动画进入标题，按开始进入序章，在父亲的第一段对话观察到以下试译完整显示：

> ＊「喂，杨格斯，听好。  
> 　　我累了，要睡一会儿。  
> 　　绝对别碰这个壶，听见没？

三行处于对话框内，视觉检查未见明显缺字或截断。本地截图 `build/opening-chinese-observed.png` 的 SHA-256 为 `a66489046f3a75a0bd3c3312330008082513be2e8e0951eff2673205d6262551`。按确认后进入下一段仍为日文的对白，截图 `build/opening-after-confirm.png` SHA-256 `60aeee08726cbae39ca5fce3fcb942d7a0319e744a9fa45b342153bf7ceb7555`。模拟器正常关闭。

此结果满足首次显示一段开场中文的目标，**不代表完整字库或里程碑 D 的全部界面已完成**。译文仅为实验样例；未验证全部游戏场景、长期内存、行宽极限、字形风格、存档、音视频同步或 PS2 实机兼容。新增字体段使用的 `0x01800000` 仅在开场受观察，可能与其他游戏阶段动态内存冲突；ISO 内 ELF 已重定位，实机和其他读盘方式尚未验证。镜像和截图含游戏资源，只保存在本地，不提交。
