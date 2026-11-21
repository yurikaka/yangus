# 少年杨格斯简体中文项目（研究阶段）

目标为日版 SLPM-66363 的独立简体中文汉化。已有仅含一段开场试译的实验镜像；完整中文补丁和可发布的中文 ISO 尚未完成。请使用自行持有的原版镜像，不提交镜像、BIOS 或解出的游戏资源。

需要 Python 3.11 或更高版本。所有命令从项目根目录执行，将 `原版.iso` 替换为自己的路径：

```sh
python3 tools/iso9660.py 原版.iso inventory > reports/file_inventory.json
python3 tools/iso9660.py 原版.iso extract '/IMAGE.BIN;1' extracted/IMAGE.BIN
python3 tools/fpk.py extracted/IMAGE.BIN inventory > reports/fpk_inventory.json
python3 tools/fpk.py extracted/IMAGE.BIN extract 1 extracted/0001.v3a
python3 tools/v3a.py extracted/0001.v3a extracted/0001.bin
python3 tools/fpk.py extracted/IMAGE.BIN extract 154 extracted/0154.v3a
python3 tools/v3a.py extracted/0154.v3a extracted/0154.bin
python3 tools/message_table.py extracted/0154.bin extracted/0154-messages.json
python3 tools/message_table.py extracted/0154.bin extracted/0154-part21.json --part 21
python3 tools/message_table.py extracted/0154.bin extracted/0154-part22.json --part 22
python3 tools/apply_reference_ppf.py 原版.iso references/Yangus-PS2-Korean-v1.2.4.ppf local/korean-v1.2.4.iso
python3 tools/compare_reference.py 原版.iso references/Yangus-PS2-Korean-v1.2.4.ppf reports/file_inventory.json reports/fpk_inventory.json > reports/korean_difference.json
```

提取命令不会覆盖已有目标并会回读校验。FPK 提取结果是 V3a 数据；`v3a.py` 使用系统 libarchive 的 LH5 解码器，已对部分条目检验，尚未支持重建。PPF 工具仅接受已知原版和作者公布的 v1.2.4 补丁哈希，输出新文件并校验目标哈希；这只是研究用韩文副本，不是中文构建器。详见 `reports/` 和 `PROGRESS.md`。韩化补丁由原作者发布，遵守其非商业用途、保留署名和禁止篡改的说明。

实验性写回示例及其局限见 `reports/message_format.md`。`translation/sample.json` 仅含一条测试译文；生成的独立资源不能直接用于游戏。

实验性 V3a 压缩、归档替换和等长 ISO 替换见 `reports/v3a_recompression.md`；这些步骤仍需要外部 LHa 编码器及块跟踪器，实验镜像不是可发布的中文版本。

独立消息表及其重复副本见 `reports/standalone_messages.md`。实际汉化需要同步处理所有游戏使用的副本。

字体静态解析及实验性 Noto 字形生成见 `reports/font_and_elf.md`。样例使用临时字形槽，会移除一个原版字符，不能作为正式汉化。上游字体许可证位于 `fonts/Noto-CJK-LICENSE.txt`；栅格化需要 Pillow 和 fontTools。

扩展字体的 ELF 加载段、ISO 重定位及 PCSX2 内存对照实验见 `reports/font_relocation_runtime.md`。该实验尚未证明中文字形显示或实机兼容。

PCSX2 已实际显示一段开场中文试译，证据与测试范围见 `reports/opening_chinese_runtime.md`。

开场实验镜像现可从原版重建，命令和 LHa 外部依赖见 `reports/opening_draft.md`。输出只包含少量开场初稿，不能作为完整汉化发布。

已生成只供本地实验的开场 xdelta 并完成往返验证；版本及完整哈希核验方法见 `reports/experimental_delta.md`。它不是完整汉化补丁。

部分核心菜单标签的双副本实验构建与测试见 `reports/core_menu_experiment.md`；尚非完整界面汉化。

官方简体术语核对：`python3 tools/fetch_dqwiki_terms.py` 依据 `translation/terms_seed.tsv` 在 dragon-quest.org 与 Fandom 核对官方中文名，输出 `translation/glossary_official.tsv` 与核对证据；方法、来源分级与未核实条目见 `reports/terminology_sources.md`。DQ8 韩化参考项目（仅思路参考，许可证不允许复制代码）在 `references/external/dq8-korean-patch/`。
