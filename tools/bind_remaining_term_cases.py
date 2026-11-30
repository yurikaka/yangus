#!/usr/bin/env python3
"""Apply reviewed bindings whose name is repeated or split across controls."""
import json
from pathlib import Path
import term_tokens
ROOT=Path(__file__).resolve().parent.parent
CASES=[
 ('translation/part21_full_draft.json',1378,'怪物','{{term:internal:モンスター}}','同一句重复指同一怪物，保留两次称谓。'),
 ('translation/part21_full_draft.json',3746,'头顶','{{term:internal:乗せる}}','合体类型名称。'),
 ('translation/part21_full_draft.json',3749,'头顶','{{term:internal:乗せる}}','同一合体类型的名称。'),
 ('translation/part21_full_draft.json',3751,'头顶','{{term:internal:乗せる}}','指头顶合体的魔物。'),
 ('translation/part21_full_draft.json',3754,'骑乘','{{term:internal:乗る}}','合体类型名称；后文骑在背上为动词，不强行绑定。'),
 ('translation/part21_full_draft.json',3763,'魔物','{{term:internal:魔物}}','原文同句泛指魔物。'),
 ('translation/part21_full_draft.json',3764,'魔物','{{term:internal:魔物}}','原文同句泛指魔物。'),
 ('translation/part21_full_draft.json',3765,'魔物','{{term:internal:魔物}}','译文复述同句魔物对象。'),
 ('translation/part21_full_draft.json',3858,'未鉴定','{{term:internal:未識別}}','对应该句未識別道具。'),
 ('translation/battle_messages_draft.json',5629,'食人魔','{{term:atlas:トロル}}','区分トロル与已绑定的大食人魔トロール。'),
 ('translation/shared_scenes/slot-4742.json',2782,'诡异','{{term:internal:あやしの地下水道#0:2}}','地名跨原有文本片段及控制符；保留前两字。'),
 ('translation/shared_scenes/slot-4742.json',2783,'地下水道','{{term:internal:あやしの地下水道#2:}}','地名跨原有文本片段及控制符；保留余下部分。'),
 ('translation/shared_scenes/slot-4744.json',468,'牧舍','{{term:internal:牧舎}}','该菜单三处指同一牧舍。'),
 ('translation/shared_scenes/slot-4744.json',469,'牧舍','{{term:internal:牧舎}}','该菜单三处指同一牧舍。'),
 ('translation/shared_scenes/slot-4744.json',470,'牧舍','{{term:internal:牧舎}}','该菜单三处指同一牧舍。'),
 ('translation/shared_scenes/slot-4744.json',726,'怪物','{{term:internal:モンスター}}','对应多くのモンスター；前文怪物之心是另一概念。'),
 ('translation/shared_scenes/slot-4753.json',1419,'伙伴{{term:internal:魔物}}','{{term:internal:仲間の魔物}}','完整伙伴魔物为独立术语，区分普通魔物。'),
 ('translation/shared_scenes/slot-4771.json',2340,'诡异','{{term:internal:あやしの地下水道#0:2}}','地名跨原有文本片段及控制符；保留前两字。'),
 ('translation/shared_scenes/slot-4771.json',2341,'地下水道','{{term:internal:あやしの地下水道#2:}}','地名跨原有文本片段及控制符；保留余下部分。'),
]
def main():
 registry=term_tokens.load_registry();files={};changes=[]
 for path,index,old,new,reason in CASES:
  if path not in files:files[path]=json.loads((ROOT/path).read_text(encoding='utf-8'))
  e=files[path][index];before=e['translation'];assert before.count(old)>=1,(path,index,old,before)
  after=before.replace(old,new)
  assert term_tokens.expand(before,registry)==term_tokens.expand(after,registry),(path,index)
  e['translation']=after;changes.append({'path':path,'entry':index,'id':e.get('id'),'before':before,'after':after,'reason':reason})
 for path,entries in files.items():(ROOT/path).write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (ROOT/'reports/术语标记剩余案例逐项处理.json').write_text(json.dumps({'scope':'对未自动绑定候选的逐项语境判断；拆分标记保留原有文本控制边界。','changes':changes},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('changed',len(changes))
if __name__=='__main__':main()
