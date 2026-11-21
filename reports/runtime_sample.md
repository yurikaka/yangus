# PCSX2 实验镜像测试

2026-11-21，PCSX2 v2.8.2；用户提供的日本 BIOS；独立配置及新建未格式化存储卡；软件渲染（Mesa llvmpipe）。实验 ISO 的 SHA-256 `2375e9ee8b24045a52488bdfbe3be5d582e6353cfd15ad80ddbbc5af254c226b`，其 ISO 大小、目录、文件位置不变；IMAGE.BIN 第 154 槽含一条尚未在运行中触发的中文试译，其他 4,790 非空条目内容及索引均经过校验。

日志显示识别 SLPM-66363 / 1.02，原版 ELF `cdrom0:\\SLPM_663.63;1` 开始执行并切换至 NTSC。观察到开场动画实际播放，以及动画中的日文标题画面；截图保存在本地 `build/pcsx2-opening.png` 和 `build/pcsx2-opening-title.png`，模拟器日志位于 `build/pcsx2/PCSX2/logs/emulog.txt`。实验后正常停止模拟器。

这并不能证明修改的第 154 槽已被游戏读取、LH5 格式完全兼容、试译文本或中文字形显示正确；尚未测试新游戏剧情、菜单、战斗、存档、通关、实机或完整字幕。这不是开场中文显示里程碑。
