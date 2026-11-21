# 核心菜单标签实验

从原版槽 154 的第 22 段与独立槽 4788 提取菜单表，两份表的 649 条消息逐条相同（表末填充可以不同）。已为 `f2:0000`–`f2:0038` 的 39 个常用标签制作初稿，见 `translation/menu_draft.json`。这只是菜单的一部分；「かえる」「かえす」「うつ」等短词的具体场景含义尚需逐界面校对，不能视为已确认的系列官方术语。

`tools/build_core_menu.py` 从指定原版 ISO 提取槽 154、4748、4788，核对两份菜单表一致，然后将菜单初稿分别写入两份表，并在写入后逐条再次比较；同时合入开场 75 条初稿。脚本检查原文、保留片段外的不透明字节、检查扩展字体覆盖、独立解码压缩结果，按原分配空间替换各槽，生成实验 ELF 和 ISO。其使用与 `build_opening.py` 相同的外部 LHa 工具及字体；输出目录必须不存在。参考运行：

```sh
python3 tools/build_core_menu.py /path/to/original.iso build/core-menu-test \
  --lha build/lha-repro/lha-8192 --tracer build/lha-repro/lha-tracer
```

本地实验 ISO SHA-256 `5fdb1837c898d434187df88bcdb3b6d8ff1efd9b79f9bd174b69b8904f80d02a`，含 228 个新增字形。原版槽 154、4748、4788 的其他条目分别由现有替换工具比对；从最终 ISO 再提取 IMAGE.BIN 并解压三槽后，与构建输入逐字节一致，两份菜单的 649 条记录仍完全一致。自动的片段外字节和原文匹配检查通过；宽度粗估没有警告，但不证明游戏实际布局。

PCSX2 2.8.2 中启动该 ISO，进入序章房间并打开菜单；画面实际出现中文「道具」「伙伴」，同菜单「いどう」「さくせん」仍为日文（不在本轮 39 项内）。本地截图 `build/core-menu-experiment/menu-observed.png` 的 SHA-256 见下方。尝试选择其他菜单项后会话收到 CTRL+C 并结束，未取得子菜单截图，原因未确认。39 项中只有上述两项有画面证据，其余未逐项测试；菜单上下文、特殊控制、动态内存与实机仍需验证。镜像、截图和提取资源仅保存在本地忽略目录，不能视为可发布的完整汉化。

截图 SHA-256：`4292d818522c518d44ae47b10ad1ea3c775648204964a63a44c943a74bc567b1`。

## 扩展菜单草稿（独立构建）

`translation/menu_expanded_draft.json` 在原先 39 条基础上增加 91 条，共 130 条，涵盖伙伴、战术、存档、商店和设施菜单；原来的 39 条草稿仍保留。多选项共同行、暂未确认的咒文名及其他不适合直接替换的记录保留原文。「安眠所」「配合」「旅途石板」等为待核实译名，不宣称官方用法。

以该草稿构建的 `build/core-menu-expanded/core-menu-research.iso` SHA-256 为 `cf30b101dc040af6f7dd000e2b84d0d2560a3cbc32373177dffc760753e79c91`；构建日志为同目录的 `build-log.json`。两份菜单表均应用 130 条修改，包含开场文本，字库新增 272 个字形；构建和压缩校验成功，32 项现有单元测试通过。宽度检查仅为字符数估计，本次扩展构建尚未进行模拟器界面测试，不能据此认定排版、运行稳定性或硬件兼容性通过。

从扩展实验 ISO 重新提取 IMAGE.BIN，并分别提取、解压槽 154、4748、4788；三个解压结果与构建时对应的译文资源逐字节一致。再次尝试用 PCSX2 运行扩展镜像：进程启动但观察约 52 秒只出现 Qt 隐藏窗口，没有出现可观察的游戏窗口；随后手动中断。此次没有得到画面证据，启动问题原因尚未查明，不能据此判断镜像是否能正常运行。

后续复测修正上述窗口观察：通过 X 窗口树找到标题为日文游戏名的游戏窗口，PCSX2 日志也表明前次已执行 ELF；因此前次“未出现窗口”只表示当时的搜索未找到窗口，不能作为启动失败的证据。此次用同一扩展 ISO 运行至序章房间，画面观察到开场中文，并打开主菜单：显示「道具」「伙伴」「移动」「战术」，其中后两项来自扩展草稿。截图 `build/core-menu-expanded/menu-check.png` SHA-256 `c9a3ac8a357fd0585f5062d9a7756a7db4bb5fa5abce9ce9cdb2ad1757b012d7`。尝试打开子菜单未得到子菜单画面，原因未确认；其余扩展条目、完整功能和实机仍未验证。模拟器随后手动正常退出。

## 状态说明草稿

在 130 条菜单草稿上增加 `f1` 组的 58 条状态说明，合计 188 条，见 `translation/menu_status_draft.json`。含动态值或复合片段的 `f1:0038`、`f1:0045`、`f1:0055` 暂留原文；「玛霍托恩」仅为临时音译，系列官方译名待核实。构建同时更新槽 154 内嵌表和槽 4788 独立表，并检查两份记录一致、译文原文匹配、未编辑控制字节及压缩解码。新增字形合计 332 个，现有 32 项单元测试通过。实验镜像 `build/core-menu-status-v2/core-menu-research.iso` 的 SHA-256 为 `00ffc1c8de0b4e6dda329d959174ce7c4a46c311d658b3bb51a776e65635229d`。这些状态说明及其实际文字框宽度尚未在游戏中验证；字符宽度粗估无警告不等于实际界面不会溢出。

术语核查： [DQX 社区资料](https://dqx.huijiwiki.com/wiki/%E5%BC%B1%E5%8C%96%E5%92%92%E6%96%87%E5%88%97%E8%A1%A8)和 [Dragon Quest Wiki](https://dragon-quest.org/wiki/Fizzle) 均将「マホトーン」对应为「玛霍托恩」。这是社区资料的交叉参考，并非官方简体译名的一手证据，因此暂继续保留待核实标记。

## 图鉴分类草稿

`translation/menu_catalog_draft.json` 在状态菜单草稿之上增加 14 条图鉴目录、怪物分类和相关标签，总计 202 条；骑乘等含位置对齐的分类暂不修改。构建已同步两份菜单表并完成原文、未修改字节、重复表及压缩解码检查，新增字形共 340 个。实验 ISO `build/core-menu-catalog/core-menu-research.iso` 的 SHA-256 为 `97b5816a52179e62f2c415f8da37fe0570623985d72a9f5418f4d6e08378c201`。图鉴分类译名及其界面布局尚未实测，也未逐一核实官方术语。

## 道具名称表同步构建

槽 154 第 21 段及槽 4787 为同一消息表的两份副本，共 3,461 条记录。已确认部分道具名称位于组 `00`–`15`，对应说明按相同序号位于组 `64`–`79`（十六进制组号，相差十进制 100）；例如 `04:0002`「会心の矢」对应 `68:0002` 的说明。该对应关系用于定位，尚未证明表中所有组都有相同语义。

`tools/build_core_menu.py` 新增可选 `--items` 参数，同时修改两份道具表并合入字库；`translation/items_draft.json` 包含与已有物品提示统一的 18 条名称初稿。写入槽 154 的两个分段后重新解析，确认第 21 段与 4787 的 3,461 条、第 22 段与 4788 的 649 条记录分别一致；原文、未改控制字节及压缩往返检查通过，32 项现有单元测试通过。研究镜像 `build/items-sync/core-menu-research.iso` SHA-256 `2aecc3b426e9bd5987b674355c203e747916fa784eee3ae2d52a2ccd18f421f7`。此版名称、说明对应和动态显示尚未在游戏内全面验证，译名仍待官方资料核对。

道具草稿 `translation/items_descriptions_draft.json` 新增上述 18 个名称对应的 18 条效果说明，共 36 条记录、73 个片段。说明保持原始分段和按键标记；此前一处宽度粗估警告调整后消失，但实际界面仍须测试。两份道具表及两份菜单表在组合替换后分别逐条一致，32 项现有单元测试通过。研究镜像 `build/items-descriptions-v2/core-menu-research.iso` SHA-256 `c7167e8167de27c9894202b793edff115ed9893f9f65cb3acdab81f00cdf77bb`；此版说明、道具术语及实机兼容性未实测。

草药和种子扩展草稿 `translation/items_herbs_v2_draft.json` 在既有道具基础上增加 17 个名称和 17 条效果说明，目前道具表草稿共 70 条记录、135 个片段。首次宽度粗估有一条警告，调整后重新构建无警告。两份道具表分别经过原文、未修改控制字节和压缩往返检查；这些道具的中文名称、效果、布局和游戏内运行仍须复核。研究镜像 `build/items-herbs-v2/core-menu-research.iso` SHA-256 `de7c4bc29fb1bed79afc73b563e181c71bd5372c62f7c6238f22b88c064c3d7e`。

食物及箭矢草稿 `translation/items_food_arrows_v3_draft.json` 新增 23 组名称和说明，其中包含六条分开存储的湿面包记录；道具表草稿共 116 条记录、232 个片段。宽度粗估警告经缩短后消失，构建时两份道具表通过原文、控制字节与压缩往返检查；效果描述、术语及实际排版尚未在游戏内全面验证。研究镜像 `build/items-food-arrows-v3/core-menu-research.iso` SHA-256 `1919c222c965d217c8e5e56c2738233d36fda880f862296bcd3e0fd8387e2056`。

`translation/items_spells_throw_draft.json` 新增六组草药和种子、两组石头、五组回旋镖名称及说明；道具表草稿共 142 条记录、286 片段。咒文暂采用「阿斯特隆」「扎美哈」「美达帕尼」「拉里霍」「鲁拉」，可见于 [DQ11 社区咒文表](https://www.gamersky.com/handbook/201708/937815.shtml)及 [DQ 怪兽篇 3 社区资料](https://wiki.biligame.com/dqm3/%E7%89%B9%E6%8A%80%E5%88%97%E8%A1%A8)；并非对全部名称的官方简体一手核验，仍需核实。原文、未改控制字节及压缩往返检查通过，宽度粗估无警告；实际显示和效果描述尚待游戏内校对。研究镜像 `build/items-spells-throw/core-menu-research.iso` SHA-256 `759683e439720ef5dce42a0bc5ec3b84f9d2a8f08b059b194474e53940ad8ccc`。

`translation/items_jars_draft.json` 新增 12 种壶的名称和效果说明，含鉴定、强化、合成、仓库、变化及镀层等用途；道具表草稿累计 166 条记录、326 个片段。「因帕斯」等译名仍需核验官方简体资料。两份道具表均通过原文、控制字节和压缩往返检查，宽度粗估无警告；实际排版、道具效果和实机兼容性尚未验证。研究镜像 `build/items-jars/core-menu-research.iso` SHA-256 `78abf1bc206c2b83df2bdd84bc70088b5cb9c561bb00ac280248bbf325a00a97`。

## 战斗提示构建

构建脚本新增可选 `--battle`，同步修改槽 154 第 20 段与槽 4767。加入 53 条静态战斗、陷阱和环境提示，并同时合入当前开场、道具及菜单草稿。依次替换第 20、21、22 段后重新解析，分别与独立槽 4767、4787、4788 的 5,254、3,461、649 条消息逐条一致；原文、不透明字节和压缩往返检查通过，32 项现有单元测试通过。研究镜像 `build/battle-static/core-menu-research.iso` SHA-256 `3e9827560bae6de7c54c62a7013c7108d51652756f463573b7d5480efbfbc246`。战斗提示本身尚未在游戏中触发或验证，动态助词问题见 `reports/message_format.md`。

盾牌草稿 `translation/items_shields_draft.json` 新增 20 组名称和说明，涵盖防御、元素抗性、诅咒及生锈等效果；道具消息草稿共 206 条记录、393 片段。盾牌专有名词仍须核实官方译名；描述与界面尚未进行完整人工及游戏内校验。原文、未修改控制字节和压缩往返检查通过，宽度粗估无警告。研究镜像 `build/items-shields-v2/core-menu-research.iso` SHA-256 `0277520c945e4a77bd06a041c51fcd25d3ec9981bf35fe596c294b5ec9e53eba`，同时包含 53 条静态战斗提示。

## 设置页面列宽与运行验证

PCSX2 实测进入「战术」→「设置」→「游戏设置」：前一版已显示「冒险心得」「重要物品」「设置」「游戏设置」「恢复设置」，原设置选项仍为日文。设置表的每条候选片段包含整行文字和选项；截图显示选项高亮位置固定。`translation/menu_settings_draft.json` 新增 9 条设置行，采用全角字符和空格保留原文本长度及选项起始列，避免改变原有字段位置。构建报告对其中 7 条整行给出宽度粗估警告：其长度包含多个并列选项，不能用单个对话行的阈值直接判断是否溢出。

研究镜像 `build/menu-settings/core-menu-research.iso` SHA-256 `0f17ff557dc9835cffc3799d59c160f0c485eb1efe75702aaee1be2a1b66db61`。PCSX2 画面确认「消息速度」「镜头（上下）」「镜头（左右）」「声音输出」和 BGM/SE 音量均显示中文，当前高亮分别覆盖对应选项；将消息速度从「普通」切换至「慢」，高亮移动到「慢」，随后恢复原值。截图 `build/menu-settings/settings-observed.png` SHA-256 `b248f92e3d4517ce4abc904447955c1191886852db5b9898f3faedb5f783701d`；`settings-changed.png` SHA-256 `c8475468c9192140df1c06ac51572fa454896372e7a626e46ca3fcb932545058`。只验证了此界面及一次切换，网格、镜头演出、地图等其他设置行、保存持久性和实机仍未验证。

## 怪物种族名称试译

第 21 段的 `7d`、`7e`、`80` 三组同为 322 条，但不是三份完全重复的种族名称：例如索引 71 分别为「スラリン」「スラミー」「スライム」，前两者是不同名称，第三者是怪物种族。因此本轮只修改 `80` 组中 8 个种族的 9 条索引记录（史莱姆出现两次），保留对应昵称。`translation/items_monsters_draft.json` 包含这些编辑及既有道具草稿。社区资料提供了 [泡沫史莱姆](https://dragon-quest.org/wiki/Bubble_slime)、[史莱姆贝斯](https://dragon-quest.org/wiki/She-slime)、[金属史莱姆](https://dragon-quest.org/wiki/Metal_slime)、[史莱姆王](https://dragon-quest.org/wiki/KingSlime)、[杀人豹](https://dragon-quest.org/wiki/Great_sabrecat)、[多拉奇](https://wiki.biligame.com/dqtact/Characters/number007) 和 [条纹猫](https://wiki.biligame.com/dqtact/Characters/number005) 的中日对应；这些是社区参考，不冒称全部经官方一手资料核实。

两份表的原文、未修改控制字节和压缩往返检查通过；研究镜像 `build/monster-names/core-menu-research.iso` SHA-256 `2592489843533de9e090e4e62e57e8cbf72191db4e11e4c0fe7bd06b8264753c`。含既有设置行的宽度粗估警告，原因和已测界面见前节。怪物名称实际显示、昵称、图鉴及其他种族仍未验证或翻译。

继续根据 [DQ TACT 社区中日对照列表](https://wiki.biligame.com/dqtact/Characters)和 [DQX 社区杀戮机器条目](https://dqx.huijiwiki.com/wiki/%E6%9D%80%E6%88%AE%E6%9C%BA%E5%99%A8)，为 `80` 组索引 69 及以后新增 15 条怪物种族名称草稿，见 `translation/items_monsters_more_draft.json`。例如「ゴーレム」暂用「巨像兵」、「ひとくいばこ」暂用「食人箱」；这些资料为社区资料，不宣称已核验本作官方译名。前段可能属于事件角色的同名条目没有批量替换，昵称也仍保留原文。

结构检查和压缩往返通过，研究镜像 `build/monster-names-more/core-menu-research.iso` SHA-256 `81ca7e879bb880674cc792faa5efdeb28ec622e93b6a5dd8fe4b56fa9f65d113`。含之前设置复合行的宽度粗估警告；新增怪物名称尚未在游戏内验证。
