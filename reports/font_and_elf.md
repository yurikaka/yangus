# ELF 字体和韩化代码差异

本报告针对经 PPF SHA-256 验证的韩化 v1.2.4；原版 ELF SHA-256 `9e3fb22cf3fc67a36f565d9295331473a5b1a94710daec286bd470da649d0829`，韩化 ELF `2f47ced75d8e4115b7e69d1331764a126ad73e84721cccb3cf01ec4147df2738`。`tools/compare_elf.py` 验证 ELF32 小端 MIPS 段结构相同并统计每节修改；机器可读输出为 `korean_elf_diff.json`。`.text` 有 17 个不同字节（6 个指令字），`.data` 有 280,514 个不同字节，`.rodata` 有 2 个不同字节。反汇编使用 Capstone MIPS32，EE/R5900 专有指令可能无法识别。

## 字体指针与结构

| ELF 文件偏移 | 虚拟地址 | 原版 4 字节及指令 | 韩化 4 字节及指令 |
| --- | --- | --- | --- |
| `0x75fd8` | `0x174fd8` | `3f 00 05 3c`: `lui a1,0x3f` | `3e 00 05 3c`: `lui a1,0x3e` |
| `0x75fe4` | `0x174fe4` | `40 ee a5 24`: `addiu a1,a1,-0x11c0` | `80 09 a5 24`: `addiu a1,a1,0x980` |

两条指令分别形成地址 `0x3eee40` 和 `0x3e0980`；按 ELF LOAD 映射转换为文件偏移 `0x2efe40` 与 `0x2e1980`，两个位置均以 `font` 开头。原版字体总长 `0x58e68`，韩化字体总长 `0x66ea0`。两者均包含 `fimg` 子块、随后 `fref` 子块；`fimg` 内开头 16 字节一致，包含两个值为 16 的字段，但尚不能因此确定纹理像素排列或字形尺寸。`fref` 均为严格递增、键唯一的两个小端 u32 一组：第一个字段与 Unicode 字符值对应的证据很强，第二字段的坐标或标志含义未知。字段统计和原值见 `font_original_inventory.json`、`font_korean_inventory.json`。

原版 `fref` 1,405 项，韩化 1,896 项；共有 666 个键，韩化新增 1,230 个键，全部落在 Unicode 韩文音节范围，原版有而韩化没有的键为 739 个。这与作者所说的 1,230 个韩文字形数量一致，但纹理和索引对应关系仍未在游戏中独立验证。原版表中试译「捡起来了。」的「捡」不在 `fref`，其余「起」「来」「了」「。」在表中；因此不能假定原版字库能够显示整句，即使文本资源被读取。其他字体、fallback 和最终绘制行为仍需确认。

## 文字处理跳转

| ELF 文件偏移 | 虚拟地址 | 原版 | 韩化 |
| --- | --- | --- | --- |
| `0x19c0e8` | `0x29b0e8` | `01 00 0a 92`: `lbu t2,1(s0)` | `2a 1e 11 08`: `j 0x4478a8` |
| `0x19c0ec` | `0x29b0ec` | `3a 00 42 2d`: `sltiu v0,t2,0x3a` | `01 00 0a 92`: `lbu t2,1(s0)`（跳转延迟槽） |
| `0x19c0f0` | `0x29b0f0` | `54 00 11 3c`: `lui s1,0x54` | `00 00 00 00`: `nop` |
| `0x19c0f4` | `0x29b0f4` | `21 88 2a 02`: `addu s1,s1,t2` | `00 00 00 00`: `nop` |

新跳转落在 `.data` 文件偏移 `0x3488a8`，即韩化字体末尾 `0x348820` 之后；该位置原先处在原版字体范围内。新代码检查 `t2 == 0x3a`、读取后续值并限定小于 5；随后包含从 UTF-8 字节重组码点及以 `0xac00` 为基准检查韩文音节的指令。结合作者对韩语助词处理的说明以及消息中观察到的 `40 3a` 模式，可以推测该代码与助词选择有关；函数完整约定、每种值和所有边界仍未验证。尚未采用此闭源补丁代码，也未声称它适合中文。

运行 `python3 tools/inspect_font.py extracted/SLPM_663.63 0x2efe40` 可复现原版统计，韩化文件及偏移为 `extracted/SLPM_663.63-korean 0x2e1980`。两份 ELF 和字体内容属于游戏或韩化补丁，只能在本地持有，不提交。

## 字形记录的静态解码

`fimg` 后续内容可顺序切成 `_f` 记录：2 字节签名、2 字节小端记录长、三个 u32 字段（前两个分别为成对字形的宽度或排版参数候选，第三个是像素宽度），之后是像素数据。常见宽度为 16、24、32，像素数据长度为宽度 × 16 字节；按 32 行和每字节两个横向像素解释。

对绝大多数字形，`fref` 值右移 4 位再加 `fimg` 起点，恰好定位到 `_f` 记录；值的低 4 位分别为 0 或 2，选择记录中一对字形之一。一个像素字节低、高四位分别表示相邻两个横向像素，每个四位组的低两位与高两位分别保存两个字形的 2 位强度。按该规则静态解码原版字符对 `@/A`、`あ/ぃ`、`ア/ィ`，可得到形状与字符相符的图像；并对两版字体全部映射进行了结构遍历：原版 1,404 项可解析、1 项未解析；韩化 1,896 项均可解析。韩化 `fimg` 有一个额外记录不符合普通字形形状，尚未判定用途。静态图像外观及布局是一项重要证据，但游戏实际上传纹理、字距、边框和屏幕显示仍未验证。

`tools/font_glyph.py extract extracted/SLPM_663.63 0x2efe40 0x3042 extracted/a.pgm` 可导出 `あ` 的 0–3 级 PGM。`replace` 子命令接受宽 × 32 字节的原始 0–3 像素数组，输出新的 ELF 副本，并保留同记录内另一字形的位。自动测试验证提取、无修改位级往返、替换后同伴字形保持不变及非法像素拒绝。该工具还不能新增 `fref` 键、扩容或保证游戏运行，当前不能用它直接生成完整中文字体。

## 中文字形实验与风险

已从 [Noto CJK 上游](https://github.com/notofonts/noto-cjk/blob/main/Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Regular.otf)取得简体字形源，随附 [SIL Open Font License 1.1](../fonts/Noto-CJK-LICENSE.txt)；字体 SHA-256 `2c76254f6fc379fddfce0a7e84fb5385bb135d3e399294f6eeb6680d0365b74b`。`tools/rasterize_glyph.py` 使用 Pillow/FontTools 检查字符覆盖、居中栅格化到 32×32 并量化为 0–3。生成的「捡」像素 SHA-256 为 `40d015f0b96816c45a9f919d16fa473d7a64fb22e6652519c996dc41b7a129e3`，本地预览为 `build/jian-preview.png`。

`tools/remap_font_glyph.py` 在不改变字库长度的前提下，将原 `錬`（U+932C）条目暂时改映射到「捡」（U+6361），覆盖其 2 位字形并重新排序 `fref`；配对字符的全部像素通过验证不变。原版全部已提取候选文本中未发现「錬」，但这不能证明其他资源或界面不使用它；**实验会使原版「錬」不可用，不能用于正式版本**。需要继续设计保留所需字符的扩容方案。

实验 ELF 的 SHA-256 `6e83f110bfedb7488522a00fe14806fb3d007e3c716888bea13b68b36ac5568f`，已从第三个实验 ISO 中提取并回读：映射包含「捡」，回读的 1,024 个像素与输入完全一致，原 `錬` 键已移除。该 ISO SHA-256 `0ba6d42805a34f91044465c7aed1737fe84f9920b45d31bc3e0661af7375fbcf`，包含两处同步的样例消息和实验 ELF；其并非完整汉化。

PCSX2 2.8.2 对该 ISO 的日志显示执行修改后的 ELF（CRC `2EE259ED`），截图观察到启动时的 Square Enix 标志。尚未到达样例消息或验证屏幕上的「捡」，无法据此认定中文显示成功；开场剧情、字距、缺字、音视频及存档等均未验证。

## 修正的尾记录及独立扩容实验

此前将 `fref` 最后八字节 `5f 69 08 00 00 02 20 00` 当作一条映射，现已纠正：`fref` 长度包含其 8 字节头，随后还有一个独立 `_i` 八字节尾记录。原版与韩化均如此；上文数量已更正。该尾记录的用途仍未知，扩容时原样保留。

`tools/expand_font.py` 在独立字体资源的 `fimg` 末尾加入一个 528 字节的双字形 `_f` 记录，将「捡」和「这」两个新键插入排序后的 `fref`，调整各块长度，并保留 `_i` 尾记录。构造的字体由 364,136 字节增长到 364,680 字节；原 1,404 个可解析字形逐个解码比对均相同，两字形的像素逐字节回读一致，原有映射均保留。原版的 U+FFE2 条目指向旧 `fimg` 末尾；实验将该值调整到新末尾以维持这种位置关系，但其语义未知，游戏兼容性尚未验证。

独立字体尚未写入 ELF。原版 `.data` 中未发现足够容纳完整扩展字体的单段全零空间；简单向前扩展会覆盖原字体之前的非零字节。零值本身也不证明空间在运行时可用，必须继续分析数据引用、内存布局和安全的字体重定位，不能将韩化版的覆盖方式直接当作无风险方案。

重现样例（需自行准备生成的 0–3 像素文件）：

```sh
python3 tools/rasterize_glyph.py fonts/NotoSansCJKsc-Regular.otf 捡 extracted/jian-32.raw
python3 tools/rasterize_glyph.py fonts/NotoSansCJKsc-Regular.otf 这 extracted/zhe-32.raw
python3 tools/expand_font.py extracted/SLPM_663.63 0x2efe40 translation/sample_glyphs.json extracted/expanded-font.bin --source-sha256 9e3fb22cf3fc67a36f565d9295331473a5b1a94710daec286bd470da649d0829
```

## 新增字形度量（2026-11-25 更新）

游戏只有一套字体（ELF 0x2efe40；全部数据槽扫描无其他 `font` 资源）。译文混排两类字形：常用汉字多为日文同形字（我/的/了/不/有/要等），直接沿用原版 fref 映射；简体独有字由扩容追加。实测原版汉字油墨高 28–31px、底边 y≈29–30、顶边 y≈1–3、advance 33；此前新增字形按 28 号渲染并以油墨包围盒居中（高 24–27px、底边参差），实显为明显的「大小字」混排（用户报告，例：字幕行 我(原版) 大于 也(新增)）。

修复：tools/rasterize_glyph.py 现以 30 号、anchor='ms'、基线 y=26 渲染。全部 1926 个新增字形复核：高集中 28–30、底边 29–30、顶边 0–2，无 32×32 溢出。build/font-metrics-v1 经 PCSX2 菜单实显确认新旧字形大小一致（道具/伙伴/移动/战术）。

## 全汉字统一思源黑体 600 字重（2026-11-25 更新）

用户决定全部中文汉字统一字体。实现：

- 字体源：Google Fonts 官方仓库 ofl/notosanssc/NotoSansSC[wght].ttf 可变字体（wght 轴 100–900，SIL OFL 1.1，SHA-256 a3041811a78c361b…，本地持有未入库）；fontTools varLib.instancer 按 {'wght':600} 实例化并写回 usWeightClass=600，存 fonts/NotoSansSC-wght600.ttf（SHA-256 4e1b7f7ad7a4c609249e3639c4fada3d71531467ad906f2d2a9aceba9e24593f，构建输入，已入库）。
- build_core_menu.py：译文中 2,479 个 CJK 汉字分两类处理——原 fref 已有的 560 键（日文同形字）用 font_glyph.replace 原位替换像素（fref 映射、advance、配对字形不变；替换集外全部原版字形逐键像素复核一致），新出现的 1,926 字照旧追加 528 字节双字形记录。
- add_font_load_segment.py：新增 --allow-glyph-changes（默认保持原有「原版字形像素不变」检查并拒绝）。
- 度量沿用 30 号、anchor='ms'、基线 y=26；600 字重全字符离线复核无溢出。
- 数字、英文、标点保留原版字形；横幅图形（wzim_banner.py）随构建同步改用该字体。

## 字重与圆度对比定稿：思源黑体 500（2026-11-25 更新）

对比候选：Noto Sans SC wght500 / wght600（可变字体实例化）；资源圆体（Resource Han Rounded）0.990 静态 Medium（usWeightClass 500）及其 1.910 CFF2 可变字体（wght 200–900 轴 + ROND 0–100 圆度轴）实例化的 ROND=20/60/100 三档（wght=500）。各候选均构建完整镜像（font-w500-allnoto-v1、font-w600-allnoto-v1、font-rhr500-v1、font-rond{20,60,100}-v1）并经 PCSX2 冷启动同场景截图验证（开场字幕「总有一天 我也要成为了不起的盗贼！」与游戏内菜单），无缺字、无 32×32 溢出、度量一致；对比图存 verify/font-compare/（all_offline.png 离线渲染对照最清晰）。

技术备注：RHR 1.910 实例化用 fontTools varLib.instancer（optimize=False 并剥离 GPOS/GDEF——其 PairPos 合并触发 fontTools 现有 InconsistentGlyphOrder 缺陷；游戏用 fref 固定步进不走字体 kerning，无影响）。RHR 0.990 静态 Medium 与 ROND=100 实显观感一致。ROND 各档实例 SHA-256：20=d4f55440…f1264、60=c7bcbb9a…5e940、100=ea919d16…4ff88；0.990 静态 Medium=b2ec1727…20143f。

决定：用户选定思源黑体 500 为正式字体——fonts/NotoSansSC-wght500.ttf（SHA-256 56121560131141c9975e0ff54aa600732367e411667342222bf6bf37a21bf2be，usWeightClass=500），由 fonts/NotoSansSC-variable.ttf（Google Fonts ofl/notosanssc/NotoSansSC[wght].ttf，SHA-256 a3041811a78c361b1de50f953c805e0244951c21c5bd412f7232ef0d899af0da，OFL 1.1）以 varLib.instancer {'wght':500} 实例化。tools/build_opening.py 的 FONT_HASH 与 tools/build_core_menu.py 默认 --font 均已固定到该文件。当前定稿镜像 build/font-w500-allnoto-v1。未选中的对比镜像（font-rhr500-v1、font-rond{20,60,100}-v1）已删除，可用同一构建命令加 --font 复现；fonts/ResourceHanRoundedCN-Medium.ttf 未入库。
