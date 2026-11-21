# 原版 ISO 结构

用户 ZIP 中的 ISO：3,813,998,592 字节；SHA-256 `e2d02ccd0ea70c8ed91cd6ea05f142139e51b7f70db06cd15d0fbd4f8fa9464d`；SHA-1 `be47f3b273d78871523bb9ff09a80d9a1be3afac`。两者与[韩化作者的 v1.2.4 原版要求](https://lebung.kun1.cloud/resources/yangus-ps2/)一致。`SYSTEM.CNF` 指向 `SLPM_663.63;1`，VER 1.02、NTSC。

ISO9660 全部目录项、字节偏移、长度、原始日期字段和标志见 `file_inventory.json`。根目录含 IMAGE.BIN、MOV00JP.BIN、MOV01JP.BIN、MOV02JP.BIN、TBGM2.BIN、SYSTEM.CNF、SLPM_663.63 及 MODULES 目录。MOV 文件名和 TBGM2 名称暗示视频及音乐用途，但容器格式和各自内部布局尚未解析。模块目录有 16 个 IRX/IMG 文件。主程序是 32 位小端 MIPS ELF，入口 `0x100008`；ELF 的其他段信息可用 `readelf -h -l extracted/SLPM_663.63` 查看。

ISO 工具根据 PVD 和目录记录定位文件，不使用特定文件固定扇区。它仅支持常规单 extent、2048 字节逻辑块的 ISO9660；不支持 multi-extent 或 Joliet 名称，也不负责重建。提取后回读 SHA-256 校验。原 ISO 未修改。
