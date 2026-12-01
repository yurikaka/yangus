"""Compare historical generator literals using the recorded pre-token source."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ROWS=json.loads((ROOT/'reports/术语标记首次转换记录.json').read_text(encoding='utf-8'))['entries']
BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ROWS}
CROSS=json.loads((ROOT/'reports/术语标记跨片段转换记录.json').read_text(encoding='utf-8'))['entries']
CROSS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in CROSS}
REPEATED=json.loads((ROOT/'reports/术语标记重复出现转换记录.json').read_text(encoding='utf-8'))['entries']
REPEATED_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in REPEATED}
REVIEWED=json.loads((ROOT/'reports/术语标记剩余案例逐项处理.json').read_text(encoding='utf-8'))['changes']
REVIEWED_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in REVIEWED}
SINGLE=json.loads((ROOT/'reports/术语标记单字源词转换记录.json').read_text(encoding='utf-8'))['entries']
SINGLE_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in SINGLE}
MULTI=json.loads((ROOT/'reports/术语标记多次出现转换记录.json').read_text(encoding='utf-8'))['entries']
MULTI_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in MULTI}
CONTEXT=json.loads((ROOT/'reports/术语标记语境称谓逐项绑定.json').read_text(encoding='utf-8'))['changes']
CONTEXT_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in CONTEXT}
ALIASES=json.loads((ROOT/'reports/术语标记原文异体写法绑定.json').read_text(encoding='utf-8'))['changes']
ALIASES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ALIASES}
EXTRA=json.loads((ROOT/'reports/术语标记上下文专名补充绑定.json').read_text(encoding='utf-8'))['changes']
EXTRA_BEFORE={}
for e in EXTRA:EXTRA_BEFORE.setdefault((e['path'],e['entry']),[]).append((e['before'],e['after']))
LITERAL=json.loads((ROOT/'reports/术语标记同形候选逐项绑定.json').read_text(encoding='utf-8'))['changes']
LITERAL_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in LITERAL}
EXTERNAL=json.loads((ROOT/'reports/已有外部术语补充绑定记录.json').read_text(encoding='utf-8'))['entries']
EXTERNAL_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in EXTERNAL}
PENDING=json.loads((ROOT/'reports/外部术语剩余候选逐项绑定.json').read_text(encoding='utf-8'))['changes']
PENDING_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PENDING}
ANTIDOTE=json.loads((ROOT/'reports/解毒草原文异体绑定记录.json').read_text(encoding='utf-8'))['entries']
ANTIDOTE_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ANTIDOTE}
ITEM_NAMES=json.loads((ROOT/'reports/道具名称表完整术语绑定.json').read_text(encoding='utf-8'))['changes']
ITEM_NAMES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ITEM_NAMES}
ITEM_CROSS=json.loads((ROOT/'reports/道具术语跨文本绑定记录.json').read_text(encoding='utf-8'))['entries']
ITEM_CROSS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ITEM_CROSS}
ITEM_REMAIN=json.loads((ROOT/'reports/道具复合名称剩余绑定.json').read_text(encoding='utf-8'))['changes']
ITEM_REMAIN_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ITEM_REMAIN}
CHAR_NAMES=json.loads((ROOT/'reports/角色怪物名称表完整术语绑定.json').read_text(encoding='utf-8'))['changes']
CHAR_NAMES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in CHAR_NAMES}
CHAR_CROSS=json.loads((ROOT/'reports/角色怪物术语跨文本绑定记录.json').read_text(encoding='utf-8'))['entries']
CHAR_CROSS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in CHAR_CROSS}
CHAR_REMAIN=json.loads((ROOT/'reports/角色怪物剩余候选绑定.json').read_text(encoding='utf-8'))['changes']
CHAR_REMAIN_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in CHAR_REMAIN}
MANDRA=json.loads((ROOT/'reports/曼德拉不同日文名独立管理.json').read_text(encoding='utf-8'))['changes']
MANDRA_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in MANDRA}
PIORIM=json.loads((ROOT/'reports/皮欧利姆并列省略名称绑定.json').read_text(encoding='utf-8'))['changes']
PIORIM_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PIORIM}
ABILITY_NAMES=json.loads((ROOT/'reports/能力名称表完整术语绑定.json').read_text(encoding='utf-8'))['changes']
ABILITY_NAMES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ABILITY_NAMES}
ABILITY_CROSS=json.loads((ROOT/'reports/能力术语跨文本绑定记录.json').read_text(encoding='utf-8'))['entries']
ABILITY_CROSS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ABILITY_CROSS}
ABILITY_CONTEXT=json.loads((ROOT/'reports/能力名称上下文与嵌套修正.json').read_text(encoding='utf-8'))['changes']
ABILITY_CONTEXT_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ABILITY_CONTEXT}
SYSTEM_NAMES=json.loads((ROOT/'reports/系统名称表完整术语绑定.json').read_text(encoding='utf-8'))['changes']
SYSTEM_NAMES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in SYSTEM_NAMES}
SYSTEM_CROSS=json.loads((ROOT/'reports/系统名称跨文本绑定记录.json').read_text(encoding='utf-8'))['entries']
SYSTEM_CROSS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in SYSTEM_CROSS}
SYSTEM_REMAIN=json.loads((ROOT/'reports/系统复合名称剩余绑定.json').read_text(encoding='utf-8'))['changes']
SYSTEM_REMAIN_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in SYSTEM_REMAIN}
FOODS=json.loads((ROOT/'reports/波塔菜与波塔贝术语绑定.json').read_text(encoding='utf-8'))['entries']
FOODS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in FOODS}
CONTEXT_VARIANTS=json.loads((ROOT/'reports/异体及省略名称上下文绑定.json').read_text(encoding='utf-8'))['changes']
CONTEXT_VARIANTS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in CONTEXT_VARIANTS}
MORRIE_FLASH=json.loads((ROOT/'reports/莫力闪光招式术语绑定.json').read_text(encoding='utf-8'))['changes']
MORRIE_FLASH_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in MORRIE_FLASH}
GAME_TITLE=json.loads((ROOT/'reports/少年杨格斯作品名称术语绑定.json').read_text(encoding='utf-8'))['changes']
GAME_TITLE_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in GAME_TITLE}
DEFAULT_NICKNAMES=json.loads((ROOT/'reports/怪物预设昵称术语绑定.json').read_text(encoding='utf-8'))['changes']
DEFAULT_NICKNAMES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in DEFAULT_NICKNAMES}
ROLE_NAMES=json.loads((ROOT/'reports/角色完整称谓术语绑定.json').read_text(encoding='utf-8'))['changes']
ROLE_NAMES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ROLE_NAMES}
ROLE_DIALOGUE=json.loads((ROOT/'reports/角色完整称谓对白字幕补充绑定.json').read_text(encoding='utf-8'))['changes']
ROLE_DIALOGUE_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ROLE_DIALOGUE}
MYSTERY_OBJECTS=json.loads((ROOT/'reports/不可思议物件名称术语绑定.json').read_text(encoding='utf-8'))['changes']
MYSTERY_OBJECTS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in MYSTERY_OBJECTS}
FAMILY_ROLES=json.loads((ROOT/'reports/角色亲属称谓术语绑定.json').read_text(encoding='utf-8'))['changes']
FAMILY_ROLES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in FAMILY_ROLES}
NAME_LABELS=json.loads((ROOT/'reports/名称表固定角色标签术语绑定.json').read_text(encoding='utf-8'))['changes']
NAME_LABELS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in NAME_LABELS}
PRISON_GUARD=json.loads((ROOT/'reports/牢番对白术语绑定.json').read_text(encoding='utf-8'))['changes']
PRISON_GUARD_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PRISON_GUARD}
ROLE_FOLLOWUP=json.loads((ROOT/'reports/角色称谓漏绑补充.json').read_text(encoding='utf-8'))['changes']
ROLE_FOLLOWUP_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ROLE_FOLLOWUP}
GIFT_BREEDING=json.loads((ROOT/'reports/完整赠礼配合与重复类别术语绑定.json').read_text(encoding='utf-8'))['changes']
GIFT_BREEDING_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in GIFT_BREEDING}
LOCATION_TERMS=json.loads((ROOT/'reports/遗迹与试炼之门等完整地名绑定.json').read_text(encoding='utf-8'))['changes']
LOCATION_TERMS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in LOCATION_TERMS}
REGISTRATION_BADGE=json.loads((ROOT/'reports/登记徽章系统术语绑定.json').read_text(encoding='utf-8'))['changes']
REGISTRATION_BADGE_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in REGISTRATION_BADGE}
KID_ADDRESS=json.loads((ROOT/'reports/莫力称呼キッド术语绑定.json').read_text(encoding='utf-8'))['changes']
KID_ADDRESS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in KID_ADDRESS}
STONE_BABY=json.loads((ROOT/'reports/里雷米特石与宝贝称呼术语绑定.json').read_text(encoding='utf-8'))['changes']
STONE_BABY_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in STONE_BABY}
COMPOUND_NAMES=json.loads((ROOT/'reports/杨格斯之家等完整称谓术语绑定.json').read_text(encoding='utf-8'))['changes']
COMPOUND_NAMES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in COMPOUND_NAMES}
TENSION_STATES=json.loads((ROOT/'reports/斗志状态完整术语绑定.json').read_text(encoding='utf-8'))['changes']
TENSION_STATES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in TENSION_STATES}
GAME_STATES=json.loads((ROOT/'reports/游戏状态完整名称术语绑定.json').read_text(encoding='utf-8'))['changes']
GAME_STATES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in GAME_STATES}
STATUS_FORMS=json.loads((ROOT/'reports/状态译法及异体术语绑定.json').read_text(encoding='utf-8'))['changes']
STATUS_FORMS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in STATUS_FORMS}
GREAT_CONFUSION=json.loads((ROOT/'reports/大混乱状态简称术语绑定.json').read_text(encoding='utf-8'))['changes']
GREAT_CONFUSION_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in GREAT_CONFUSION}
PARALYSIS_EFFECT=json.loads((ROOT/'reports/麻痹种子效果术语绑定.json').read_text(encoding='utf-8'))['changes']
PARALYSIS_EFFECT_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PARALYSIS_EFFECT}
STATE_LABELS=json.loads((ROOT/'reports/条件名称表状态术语绑定.json').read_text(encoding='utf-8'))['changes']
STATE_LABELS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in STATE_LABELS}
STATE_CONTEXT=json.loads((ROOT/'reports/条件短名称上下文术语绑定.json').read_text(encoding='utf-8'))['changes']
STATE_CONTEXT_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in STATE_CONTEXT}
FACILITY_TERMS=json.loads((ROOT/'reports/设施与重要物品名称术语绑定.json').read_text(encoding='utf-8'))['changes']
FACILITY_TERMS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in FACILITY_TERMS}
MAP_SYSTEM=json.loads((ROOT/'reports/心得场景机制与地点术语绑定.json').read_text(encoding='utf-8'))['changes']
MAP_SYSTEM_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in MAP_SYSTEM}
DUNGEON_TERMS=json.loads((ROOT/'reports/迷宫地形及操作术语绑定.json').read_text(encoding='utf-8'))['changes']
DUNGEON_TERMS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in DUNGEON_TERMS}
POISON_TRAP=json.loads((ROOT/'reports/毒陷阱描述术语绑定.json').read_text(encoding='utf-8'))['changes']
POISON_TRAP_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in POISON_TRAP}
ITEM_STATES=json.loads((ROOT/'reports/道具状态与力尽术语绑定.json').read_text(encoding='utf-8'))['changes']
ITEM_STATES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ITEM_STATES}
TOPIC_TITLES=json.loads((ROOT/'reports/心得曲目完整标题术语绑定.json').read_text(encoding='utf-8'))['changes']
TOPIC_TITLES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in TOPIC_TITLES}
UNIDENTIFIED_NAMES=json.loads((ROOT/'reports/未鉴定名称表完整术语绑定.json').read_text(encoding='utf-8'))['changes']
UNIDENTIFIED_NAMES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in UNIDENTIFIED_NAMES}
MONSTER_FAMILIES=json.loads((ROOT/'reports/怪物系别名称术语绑定.json').read_text(encoding='utf-8'))['changes']
MONSTER_FAMILIES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in MONSTER_FAMILIES}
MERGE_FAMILIES=json.loads((ROOT/'reports/合体方式分组术语绑定.json').read_text(encoding='utf-8'))['changes']
MERGE_FAMILIES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in MERGE_FAMILIES}
ITEM_CONTEXT=json.loads((ROOT/'reports/道具类别及字幕异体补充绑定.json').read_text(encoding='utf-8'))['changes']
ITEM_CONTEXT_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ITEM_CONTEXT}
DOTTED=json.loads((ROOT/'reports/姓名逐字间隔术语绑定.json').read_text(encoding='utf-8'))['changes']
DOTTED_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in DOTTED}
DUNGEON_VARIANTS=json.loads((ROOT/'reports/恐怖大水道语境变体绑定.json').read_text(encoding='utf-8'))['changes']
DUNGEON_VARIANTS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in DUNGEON_VARIANTS}
WATER_BREATH=json.loads((ROOT/'reports/魔法水与寒冰气息语境绑定.json').read_text(encoding='utf-8'))['changes']
WATER_BREATH_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in WATER_BREATH}
ABILITY_DESCRIPTION=json.loads((ROOT/'reports/技能说明语境变体绑定.json').read_text(encoding='utf-8'))['changes']
ABILITY_DESCRIPTION_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ABILITY_DESCRIPTION}
WEAPON_DAUGHTER=json.loads((ROOT/'reports/武器店女儿自称语境绑定.json').read_text(encoding='utf-8'))['changes']
WEAPON_DAUGHTER_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in WEAPON_DAUGHTER}
MAGGIE_RITUAL=json.loads((ROOT/'reports/麦基之子与复活仪式语境绑定.json').read_text(encoding='utf-8'))['changes']
MAGGIE_RITUAL_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in MAGGIE_RITUAL}
MERCHANT_TITLES=json.loads((ROOT/'reports/三名商人完整称谓语境绑定.json').read_text(encoding='utf-8'))['changes']
MERCHANT_TITLES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in MERCHANT_TITLES}
SCORCHING_DESCRIPTION=json.loads((ROOT/'reports/灼热之焰说明语境绑定.json').read_text(encoding='utf-8'))['changes']
SCORCHING_DESCRIPTION_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in SCORCHING_DESCRIPTION}
STATUS_VERBS=json.loads((ROOT/'reports/疲劳恐惧状态动词语境绑定.json').read_text(encoding='utf-8'))['changes']
STATUS_VERBS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in STATUS_VERBS}
FAVORITE_CONTEXT=json.loads((ROOT/'reports/大好物语境完整绑定.json').read_text(encoding='utf-8'))['changes']
FAVORITE_CONTEXT_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in FAVORITE_CONTEXT}
TENSION_TUTORIAL=json.loads((ROOT/'reports/斗志教程蓄力语境绑定.json').read_text(encoding='utf-8'))['changes']
TENSION_TUTORIAL_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in TENSION_TUTORIAL}
BREED_VERBS=json.loads((ROOT/'reports/怪物配方配合动词语境绑定.json').read_text(encoding='utf-8'))['changes']
BREED_VERBS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in BREED_VERBS}
MYSTERY_PITCHER=json.loads((ROOT/'reports/不可思议水壶名称绑定.json').read_text(encoding='utf-8'))['changes']
MYSTERY_PITCHER_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in MYSTERY_PITCHER}
FAVORITE_NOUN=json.loads((ROOT/'reports/好物名词语境绑定.json').read_text(encoding='utf-8'))['changes']
FAVORITE_NOUN_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in FAVORITE_NOUN}
MERGE_DESCRIPTION=json.loads((ROOT/'reports/合体方式说明名称绑定.json').read_text(encoding='utf-8'))['changes']
MERGE_DESCRIPTION_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in MERGE_DESCRIPTION}
RIDE_DESCRIPTION=json.loads((ROOT/'reports/骑乘说明动词语境绑定.json').read_text(encoding='utf-8'))['changes']
RIDE_DESCRIPTION_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in RIDE_DESCRIPTION}
ABILITY_RECOVERY=json.loads((ROOT/'reports/技能说明与疲劳恢复术语补绑.json').read_text(encoding='utf-8'))['changes']
ABILITY_RECOVERY_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ABILITY_RECOVERY}
WHIP_DESCRIPTION=json.loads((ROOT/'reports/麻痹之鞭技能说明绑定.json').read_text(encoding='utf-8'))['changes']
WHIP_DESCRIPTION_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in WHIP_DESCRIPTION}
POISON_FEEDBACK=json.loads((ROOT/'reports/中毒状态说明与反馈绑定.json').read_text(encoding='utf-8'))['changes']
POISON_FEEDBACK_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in POISON_FEEDBACK}
PARTNER_POISON=json.loads((ROOT/'reports/伙伴中毒麻痹教学绑定.json').read_text(encoding='utf-8'))['changes']
PARTNER_POISON_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PARTNER_POISON}
ABILITY_DESCRIPTIONS=json.loads((ROOT/'reports/技能名称对应说明批量绑定.json').read_text(encoding='utf-8'))['changes']
ABILITY_DESCRIPTIONS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ABILITY_DESCRIPTIONS}
LOCKED_DIARY=json.loads((ROOT/'reports/上锁日记名称绑定.json').read_text(encoding='utf-8'))['changes']
LOCKED_DIARY_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in LOCKED_DIARY}
BASIC_BREEDING=json.loads((ROOT/'reports/基本配合栏目名称绑定.json').read_text(encoding='utf-8'))['changes']
BASIC_BREEDING_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in BASIC_BREEDING}
ABILITY_CATEGORIES=json.loads((ROOT/'reports/特技特性能力分类绑定.json').read_text(encoding='utf-8'))['changes']
ABILITY_CATEGORIES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ABILITY_CATEGORIES}
SHOP_GUIDE=json.loads((ROOT/'reports/冒险心得与畅销商品名称绑定.json').read_text(encoding='utf-8'))['changes']
SHOP_GUIDE_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in SHOP_GUIDE}
WAREHOUSE_COMMANDS=json.loads((ROOT/'reports/仓库指令名称绑定.json').read_text(encoding='utf-8'))['changes']
WAREHOUSE_COMMANDS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in WAREHOUSE_COMMANDS}
SHOP_COMMANDS=json.loads((ROOT/'reports/店铺与伙伴菜单指令绑定.json').read_text(encoding='utf-8'))['changes']
SHOP_COMMANDS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in SHOP_COMMANDS}
PARTNER_TACTICS=json.loads((ROOT/'reports/伙伴战术指令名称绑定.json').read_text(encoding='utf-8'))['changes']
PARTNER_TACTICS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PARTNER_TACTICS}
EXPLANATION_COMMAND=json.loads((ROOT/'reports/说明菜单与帮助名称绑定.json').read_text(encoding='utf-8'))['changes']
EXPLANATION_COMMAND_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in EXPLANATION_COMMAND}
FAVORITE_FOOD=json.loads((ROOT/'reports/好物语境与水路简称判断.json').read_text(encoding='utf-8'))['changes']
FAVORITE_FOOD_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in FAVORITE_FOOD}
DRAGON_CATEGORY=json.loads((ROOT/'reports/龙族单字译名引用绑定.json').read_text(encoding='utf-8'))['changes']
DRAGON_CATEGORY_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in DRAGON_CATEGORY}
LOCATION_VARIANTS=json.loads((ROOT/'reports/敬称及复数地名异写绑定.json').read_text(encoding='utf-8'))['changes']
LOCATION_VARIANTS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in LOCATION_VARIANTS}
PLAIN_WORDS=json.loads((ROOT/'reports/普通称呼描述操作退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_WORDS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_WORDS}
PLAIN_STATES=json.loads((ROOT/'reports/普通战斗状态退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_STATES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_STATES}
PLAIN_POISON=json.loads((ROOT/'reports/普通毒字退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_POISON_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_POISON}
PLAIN_CATEGORIES=json.loads((ROOT/'reports/通用类别菜单及匿名标签退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_CATEGORIES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_CATEGORIES}
PLAIN_ROLES=json.loads((ROOT/'reports/普通称谓职业及参数退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_ROLES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_ROLES}
PLAIN_SYSTEMS=json.loads((ROOT/'reports/普通系统机制与物体退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_SYSTEMS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_SYSTEMS}
PLAIN_HEADINGS=json.loads((ROOT/'reports/普通说明标题与人名称谓退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_HEADINGS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_HEADINGS}
PLAIN_FAMILY_ROOTS=json.loads((ROOT/'reports/怪物系别普通词根退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_FAMILY_ROOTS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_FAMILY_ROOTS}
PLAIN_MATERIALS=json.loads((ROOT/'reports/普通材料与部件名称退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_MATERIALS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_MATERIALS}
PLAIN_HONORIFICS=json.loads((ROOT/'reports/普通敬称群体称呼与复活描述退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_HONORIFICS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_HONORIFICS}
PLAIN_GROUPS=json.loads((ROOT/'reports/普通群体与剧情描述退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_GROUPS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_GROUPS}
PLAIN_FUNCTIONS=json.loads((ROOT/'reports/普通功能类别与操作退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_FUNCTIONS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_FUNCTIONS}
PLAIN_MECHANICS=json.loads((ROOT/'reports/普通机制状态及身份退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_MECHANICS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_MECHANICS}
PLAIN_TENSION=json.loads((ROOT/'reports/普通斗志状态及描述称号退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_TENSION_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_TENSION}
PLAIN_OBJECTS=json.loads((ROOT/'reports/名称表中普通食品及器具退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_OBJECTS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_OBJECTS}
PLAIN_EQUIPMENT=json.loads((ROOT/'reports/名称表中普通装备及器具退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_EQUIPMENT_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_EQUIPMENT}
PLAIN_TRAPS=json.loads((ROOT/'reports/名称表中普通材料及陷阱退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_TRAPS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_TRAPS}
PLAIN_SEALS=json.loads((ROOT/'reports/名称表中普通印记描述退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_SEALS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_SEALS}
PLAIN_HERBS=json.loads((ROOT/'reports/名称表中普通药草及容器退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_HERBS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_HERBS}
PLAIN_ACCESSORIES=json.loads((ROOT/'reports/名称表中普通饰品效果退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_ACCESSORIES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_ACCESSORIES}
PLAIN_EFFECTS=json.loads((ROOT/'reports/名称表中普通道具效果退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_EFFECTS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_EFFECTS}
PLAIN_STORY_ITEMS=json.loads((ROOT/'reports/名称表中普通剧情物品与类别退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_STORY_ITEMS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_STORY_ITEMS}
RESTORED_SPELL_SEAL=json.loads((ROOT/'reports/恢复既有福巴哈印记专名.json').read_text(encoding='utf-8'))['changes']
RESTORED_SPELL_SEAL_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in RESTORED_SPELL_SEAL}
PLAIN_ITEM_STATES=json.loads((ROOT/'reports/名称表中普通道具状态描述退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_ITEM_STATES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_ITEM_STATES}
PLAIN_SCROLLS=json.loads((ROOT/'reports/名称表中普通卷轴法杖退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_SCROLLS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_SCROLLS}
PLAIN_SPELL_ITEMS=json.loads((ROOT/'reports/咒文技能与普通道具组合退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_SPELL_ITEMS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_SPELL_ITEMS}
PLAIN_WEAPONS=json.loads((ROOT/'reports/名称表中普通武器与器具退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_WEAPONS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_WEAPONS}
PLAIN_MINIONS=json.loads((ROOT/'reports/犍陀多普通手下称呼退出术语管理.json').read_text(encoding='utf-8'))['changes']
PLAIN_MINIONS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PLAIN_MINIONS}
def historic(path,index,row):
 key=(str(Path(path).resolve().relative_to(ROOT)),index)
 value=row['translation']
 if key in PLAIN_MINIONS_BEFORE:
  before,after=PLAIN_MINIONS_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_WEAPONS_BEFORE:
  before,after=PLAIN_WEAPONS_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_SPELL_ITEMS_BEFORE:
  before,after=PLAIN_SPELL_ITEMS_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_SCROLLS_BEFORE:
  before,after=PLAIN_SCROLLS_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_ITEM_STATES_BEFORE:
  before,after=PLAIN_ITEM_STATES_BEFORE[key]
  if value==after:value=before
 if key in RESTORED_SPELL_SEAL_BEFORE:
  before,after=RESTORED_SPELL_SEAL_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_STORY_ITEMS_BEFORE:
  before,after=PLAIN_STORY_ITEMS_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_EFFECTS_BEFORE:
  before,after=PLAIN_EFFECTS_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_ACCESSORIES_BEFORE:
  before,after=PLAIN_ACCESSORIES_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_HERBS_BEFORE:
  before,after=PLAIN_HERBS_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_SEALS_BEFORE:
  before,after=PLAIN_SEALS_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_TRAPS_BEFORE:
  before,after=PLAIN_TRAPS_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_EQUIPMENT_BEFORE:
  before,after=PLAIN_EQUIPMENT_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_OBJECTS_BEFORE:
  before,after=PLAIN_OBJECTS_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_TENSION_BEFORE:
  before,after=PLAIN_TENSION_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_MECHANICS_BEFORE:
  before,after=PLAIN_MECHANICS_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_FUNCTIONS_BEFORE:
  before,after=PLAIN_FUNCTIONS_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_GROUPS_BEFORE:
  before,after=PLAIN_GROUPS_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_HONORIFICS_BEFORE:
  before,after=PLAIN_HONORIFICS_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_MATERIALS_BEFORE:
  before,after=PLAIN_MATERIALS_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_FAMILY_ROOTS_BEFORE:
  before,after=PLAIN_FAMILY_ROOTS_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_HEADINGS_BEFORE:
  before,after=PLAIN_HEADINGS_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_SYSTEMS_BEFORE:
  before,after=PLAIN_SYSTEMS_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_ROLES_BEFORE:
  before,after=PLAIN_ROLES_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_CATEGORIES_BEFORE:
  before,after=PLAIN_CATEGORIES_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_POISON_BEFORE:
  before,after=PLAIN_POISON_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_STATES_BEFORE:
  before,after=PLAIN_STATES_BEFORE[key]
  if value==after:value=before
 if key in PLAIN_WORDS_BEFORE:
  before,after=PLAIN_WORDS_BEFORE[key]
  if value==after:value=before
 if key in LOCATION_VARIANTS_BEFORE:
  before,after=LOCATION_VARIANTS_BEFORE[key]
  if value==after:value=before
 if key in DRAGON_CATEGORY_BEFORE:
  before,after=DRAGON_CATEGORY_BEFORE[key]
  if value==after:value=before
 if key in FAVORITE_FOOD_BEFORE:
  before,after=FAVORITE_FOOD_BEFORE[key]
  if value==after:value=before
 if key in EXPLANATION_COMMAND_BEFORE:
  before,after=EXPLANATION_COMMAND_BEFORE[key]
  if value==after:value=before
 if key in PARTNER_TACTICS_BEFORE:
  before,after=PARTNER_TACTICS_BEFORE[key]
  if value==after:value=before
 if key in SHOP_COMMANDS_BEFORE:
  before,after=SHOP_COMMANDS_BEFORE[key]
  if value==after:value=before
 if key in WAREHOUSE_COMMANDS_BEFORE:
  before,after=WAREHOUSE_COMMANDS_BEFORE[key]
  if value==after:value=before
 if key in SHOP_GUIDE_BEFORE:
  before,after=SHOP_GUIDE_BEFORE[key]
  if value==after:value=before
 if key in ABILITY_CATEGORIES_BEFORE:
  before,after=ABILITY_CATEGORIES_BEFORE[key]
  if value==after:value=before
 if key in BASIC_BREEDING_BEFORE:
  before,after=BASIC_BREEDING_BEFORE[key]
  if value==after:value=before
 if key in LOCKED_DIARY_BEFORE:
  before,after=LOCKED_DIARY_BEFORE[key]
  if value==after:value=before
 if key in ABILITY_DESCRIPTIONS_BEFORE:
  before,after=ABILITY_DESCRIPTIONS_BEFORE[key]
  if value==after:value=before
 if key in PARTNER_POISON_BEFORE:
  before,after=PARTNER_POISON_BEFORE[key]
  if value==after:value=before
 if key in POISON_FEEDBACK_BEFORE:
  before,after=POISON_FEEDBACK_BEFORE[key]
  if value==after:value=before
 if key in WHIP_DESCRIPTION_BEFORE:
  before,after=WHIP_DESCRIPTION_BEFORE[key]
  if value==after:value=before
 if key in ABILITY_RECOVERY_BEFORE:
  before,after=ABILITY_RECOVERY_BEFORE[key]
  if value==after:value=before
 if key in RIDE_DESCRIPTION_BEFORE:
  before,after=RIDE_DESCRIPTION_BEFORE[key]
  if value==after:value=before
 if key in MERGE_DESCRIPTION_BEFORE:
  before,after=MERGE_DESCRIPTION_BEFORE[key]
  if value==after:value=before
 if key in FAVORITE_NOUN_BEFORE:
  before,after=FAVORITE_NOUN_BEFORE[key]
  if value==after:value=before
 if key in MYSTERY_PITCHER_BEFORE:
  before,after=MYSTERY_PITCHER_BEFORE[key]
  if value==after:value=before
 if key in BREED_VERBS_BEFORE:
  before,after=BREED_VERBS_BEFORE[key]
  if value==after:value=before
 if key in TENSION_TUTORIAL_BEFORE:
  before,after=TENSION_TUTORIAL_BEFORE[key]
  if value==after:value=before
 if key in FAVORITE_CONTEXT_BEFORE:
  before,after=FAVORITE_CONTEXT_BEFORE[key]
  if value==after:value=before
 if key in STATUS_VERBS_BEFORE:
  before,after=STATUS_VERBS_BEFORE[key]
  if value==after:value=before
 if key in SCORCHING_DESCRIPTION_BEFORE:
  before,after=SCORCHING_DESCRIPTION_BEFORE[key]
  if value==after:value=before
 if key in MERCHANT_TITLES_BEFORE:
  before,after=MERCHANT_TITLES_BEFORE[key]
  if value==after:value=before
 if key in MAGGIE_RITUAL_BEFORE:
  before,after=MAGGIE_RITUAL_BEFORE[key]
  if value==after:value=before
 if key in WEAPON_DAUGHTER_BEFORE:
  before,after=WEAPON_DAUGHTER_BEFORE[key]
  if value==after:value=before
 if key in ABILITY_DESCRIPTION_BEFORE:
  before,after=ABILITY_DESCRIPTION_BEFORE[key]
  if value==after:value=before
 if key in WATER_BREATH_BEFORE:
  before,after=WATER_BREATH_BEFORE[key]
  if value==after:value=before
 if key in DUNGEON_VARIANTS_BEFORE:
  before,after=DUNGEON_VARIANTS_BEFORE[key]
  if value==after:value=before
 if key in DOTTED_BEFORE:
  before,after=DOTTED_BEFORE[key]
  if value==after:value=before
 if key in MERGE_FAMILIES_BEFORE:
  before,after=MERGE_FAMILIES_BEFORE[key]
  if value==after:value=before
 if key in MONSTER_FAMILIES_BEFORE:
  before,after=MONSTER_FAMILIES_BEFORE[key]
  if value==after:value=before
 if key in UNIDENTIFIED_NAMES_BEFORE:
  before,after=UNIDENTIFIED_NAMES_BEFORE[key]
  if value==after:value=before
 if key in TOPIC_TITLES_BEFORE:
  before,after=TOPIC_TITLES_BEFORE[key]
  if value==after:value=before
 if key in ITEM_STATES_BEFORE:
  before,after=ITEM_STATES_BEFORE[key]
  if value==after:value=before
 if key in POISON_TRAP_BEFORE:
  before,after=POISON_TRAP_BEFORE[key]
  if value==after:value=before
 if key in DUNGEON_TERMS_BEFORE:
  before,after=DUNGEON_TERMS_BEFORE[key]
  if value==after:value=before
 if key in MAP_SYSTEM_BEFORE:
  before,after=MAP_SYSTEM_BEFORE[key]
  if value==after:value=before
 if key in FACILITY_TERMS_BEFORE:
  before,after=FACILITY_TERMS_BEFORE[key]
  if value==after:value=before
 if key in STATE_CONTEXT_BEFORE:
  before,after=STATE_CONTEXT_BEFORE[key]
  if value==after:value=before
 if key in STATE_LABELS_BEFORE:
  before,after=STATE_LABELS_BEFORE[key]
  if value==after:value=before
 if key in PARALYSIS_EFFECT_BEFORE:
  before,after=PARALYSIS_EFFECT_BEFORE[key]
  if value==after:value=before
 if key in GREAT_CONFUSION_BEFORE:
  before,after=GREAT_CONFUSION_BEFORE[key]
  if value==after:value=before
 if key in STATUS_FORMS_BEFORE:
  before,after=STATUS_FORMS_BEFORE[key]
  if value==after:value=before
 if key in GAME_STATES_BEFORE:
  before,after=GAME_STATES_BEFORE[key]
  if value==after:value=before
 if key in TENSION_STATES_BEFORE:
  before,after=TENSION_STATES_BEFORE[key]
  if value==after:value=before
 if key in COMPOUND_NAMES_BEFORE:
  before,after=COMPOUND_NAMES_BEFORE[key]
  if value==after:value=before
 if key in STONE_BABY_BEFORE:
  before,after=STONE_BABY_BEFORE[key]
  if value==after:value=before
 if key in KID_ADDRESS_BEFORE:
  before,after=KID_ADDRESS_BEFORE[key]
  if value==after:value=before
 if key in REGISTRATION_BADGE_BEFORE:
  before,after=REGISTRATION_BADGE_BEFORE[key]
  if value==after:value=before
 if key in LOCATION_TERMS_BEFORE:
  before,after=LOCATION_TERMS_BEFORE[key]
  if value==after:value=before
 if key in GIFT_BREEDING_BEFORE:
  before,after=GIFT_BREEDING_BEFORE[key]
  if value==after:value=before
 if key in ROLE_FOLLOWUP_BEFORE:
  before,after=ROLE_FOLLOWUP_BEFORE[key]
  if value==after:value=before
 if key in PRISON_GUARD_BEFORE:
  before,after=PRISON_GUARD_BEFORE[key]
  if value==after:value=before
 if key in NAME_LABELS_BEFORE:
  before,after=NAME_LABELS_BEFORE[key]
  if value==after:value=before
 if key in FAMILY_ROLES_BEFORE:
  before,after=FAMILY_ROLES_BEFORE[key]
  if value==after:value=before
 if key in MYSTERY_OBJECTS_BEFORE:
  before,after=MYSTERY_OBJECTS_BEFORE[key]
  if value==after:value=before
 if key in ITEM_CONTEXT_BEFORE:
  before,after=ITEM_CONTEXT_BEFORE[key]
  if value==after:value=before
 if key in ROLE_DIALOGUE_BEFORE:
  before,after=ROLE_DIALOGUE_BEFORE[key]
  if value==after:value=before
 if key in ROLE_NAMES_BEFORE:
  before,after=ROLE_NAMES_BEFORE[key]
  if value==after:value=before
 if key in DEFAULT_NICKNAMES_BEFORE:
  before,after=DEFAULT_NICKNAMES_BEFORE[key]
  if value==after:value=before
 if key in GAME_TITLE_BEFORE:
  before,after=GAME_TITLE_BEFORE[key]
  if value==after:value=before
 if key in MORRIE_FLASH_BEFORE:
  before,after=MORRIE_FLASH_BEFORE[key]
  if value==after:value=before
 if key in CONTEXT_VARIANTS_BEFORE:
  before,after=CONTEXT_VARIANTS_BEFORE[key]
  if value==after:value=before
 if key in FOODS_BEFORE:
  before,after=FOODS_BEFORE[key]
  if value==after:value=before
 if key in SYSTEM_REMAIN_BEFORE:
  before,after=SYSTEM_REMAIN_BEFORE[key]
  if value==after:value=before
 if key in SYSTEM_CROSS_BEFORE:
  before,after=SYSTEM_CROSS_BEFORE[key]
  if value==after:value=before
 if key in SYSTEM_NAMES_BEFORE:
  before,after=SYSTEM_NAMES_BEFORE[key]
  if value==after:value=before
 if key in ABILITY_CONTEXT_BEFORE:
  before,after=ABILITY_CONTEXT_BEFORE[key]
  if value==after:value=before
 if key in ABILITY_CROSS_BEFORE:
  before,after=ABILITY_CROSS_BEFORE[key]
  if value==after:value=before
 if key in ABILITY_NAMES_BEFORE:
  before,after=ABILITY_NAMES_BEFORE[key]
  if value==after:value=before
 if key in PIORIM_BEFORE:
  before,after=PIORIM_BEFORE[key]
  if value==after:value=before
 if key in MANDRA_BEFORE:
  before,after=MANDRA_BEFORE[key]
  if value==after:value=before
 if key in CHAR_REMAIN_BEFORE:
  before,after=CHAR_REMAIN_BEFORE[key]
  if value==after:value=before
 if key in CHAR_CROSS_BEFORE:
  before,after=CHAR_CROSS_BEFORE[key]
  if value==after:value=before
 if key in CHAR_NAMES_BEFORE:
  before,after=CHAR_NAMES_BEFORE[key]
  if value==after:value=before
 if key in ITEM_REMAIN_BEFORE:
  before,after=ITEM_REMAIN_BEFORE[key]
  if value==after:value=before
 if key in ITEM_CROSS_BEFORE:
  before,after=ITEM_CROSS_BEFORE[key]
  if value==after:value=before
 if key in ITEM_NAMES_BEFORE:
  before,after=ITEM_NAMES_BEFORE[key]
  if value==after:value=before
 if key in ANTIDOTE_BEFORE:
  before,after=ANTIDOTE_BEFORE[key]
  if value==after:value=before
 if key in PENDING_BEFORE:
  before,after=PENDING_BEFORE[key]
  if value==after:value=before
 if key in EXTERNAL_BEFORE:
  before,after=EXTERNAL_BEFORE[key]
  if value==after:value=before
 if key in LITERAL_BEFORE:
  before,after=LITERAL_BEFORE[key]
  if value==after:value=before
 for before,after in reversed(EXTRA_BEFORE.get(key,[])):
  if value==after:value=before
 if key in ALIASES_BEFORE:
  before,after=ALIASES_BEFORE[key]
  if value==after:value=before
 if key in CONTEXT_BEFORE:
  before,after=CONTEXT_BEFORE[key]
  if value==after:value=before
 if key in MULTI_BEFORE:
  before,after=MULTI_BEFORE[key]
  if value==after:value=before
 if key in SINGLE_BEFORE:
  before,after=SINGLE_BEFORE[key]
  if value==after:value=before
 if key in REVIEWED_BEFORE:
  before,after=REVIEWED_BEFORE[key]
  if value==after:value=before
 if key in REPEATED_BEFORE:
  before,after=REPEATED_BEFORE[key]
  if value==after:value=before
 if key in CROSS_BEFORE:
  before,after=CROSS_BEFORE[key]
  if value==after:value=before
 if key in BEFORE:
  before,after=BEFORE[key]
  if value==after:value=before
 # The reviewed 0871 sentence changed after its original term-token
 # conversion, so its historic literal is no longer an exact whole-row match.
 if (key[0]=='translation/shared_scenes/slot-4742.json'
     and row.get('id')=='83:0871' and row.get('span')==0
     and value=='{{term:internal:ポッピ}}「之后我会去叫你'):
  value='波比「之后我会去叫你'
 if (key[0]=='translation/shared_scenes/slot-4742.json'
     and row.get('id')=='83:0899' and row.get('span')==0
     and value=='{{term:atlas:ゲルダ}}「我要去那边转转。'):
  value='歌尔达「我要去那边转转。'
 if (key[0]=='translation/shared_scenes/slot-4742.json'
     and row.get('id')=='83:0942' and row.get('span')==1
     and value=='　　{{term:atlas:ヤンガス}}肯定也'):
  value='　　杨格斯肯定也'
 if (key[0]=='translation/shared_scenes/slot-4742.json'
     and row.get('id')=='83:1148' and row.get('span')==1
     and value=='麻痹种子已经在{{term:internal:道具屋|0}}开卖了波？！'):
  value='麻痹种子已经在道具店开卖了波？！'
 if (key[0]=='translation/shared_scenes/slot-4742.json'
     and row.get('id') in ('83:1413','83:1416') and row.get('span')==0
     and value=='{{term:internal:ポッピ}}「啊，对了，{{term:atlas:ヤンガス}}。'):
  value='波比「啊，对了，杨格斯。'
 return value
