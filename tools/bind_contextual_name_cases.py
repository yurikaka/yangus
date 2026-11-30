#!/usr/bin/env python3
"""Bind reviewed names whose Japanese is inflected, implicit or abbreviated."""
import json
from pathlib import Path
import term_tokens
ROOT=Path(__file__).resolve().parent.parent

def main():
 registry=term_tokens.load_registry();paths={};changes=[]
 def replace(path,index,old,new,reason):
  if path not in paths:paths[path]=json.loads((ROOT/path).read_text(encoding='utf-8'))
  e=paths[path][index];before=e['translation'];assert old in before,(path,index,old)
  after=before.replace(old,new)
  if term_tokens.expand(before,registry)!=term_tokens.expand(after,registry):raise ValueError((path,index))
  e['translation']=after;changes.append({'path':path,'entry':index,'id':e.get('id'),'before':before,'after':after,'reason':reason})
 for path in ('translation/battle_messages_draft.json','translation/shared_scenes/slot-4752.json'):
  rows=json.loads((ROOT/path).read_text(encoding='utf-8'))
  for i,e in enumerate(rows):
   if path.endswith('battle_messages_draft.json') and 'やんがす' in e.get('source','') and '杨格斯' in e.get('translation',''):
    replace(path,i,'杨格斯','{{term:internal:やんがす}}','やんがす为ヤンガス的平假名写法，指同一角色。')
   if path.endswith('slot-4752.json') and e.get('id') in ('83:0071','83:0074') and '莫力' in e.get('translation',''):
    replace(path,i,'莫力','{{term:atlas:モリー}}','中文明确指莫力，原文由上下文省略主语。')
 cases=[
 ('translation/battle_messages_draft.json',13518,'杨格斯','{{term:atlas:ヤンガス}}','中文明确指杨格斯，日文由上下文省略对象。'),
 ('translation/battle_messages_draft.json',1674,'歌尔达','{{term:atlas:ゲルダ}}','中文明确写出告知对象歌尔达；不改变现译判断。'),
 ('translation/shared_scenes/slot-4746.json',1362,'歌尔达','{{term:atlas:ゲルダ}}','中文明确写出歌尔达；保留动态道具标记。'),
 ('translation/battle_messages_draft.json',1855,'犍陀多','{{term:atlas:カンダタ}}','中文明确写出授予者犍陀多；保留原有动态名称。'),
 ('translation/shared_scenes/slot-4742.json',4335,'犍陀多','{{term:atlas:カンダタ}}','地名中包含犍陀多，后部昼之间保持独立术语。'),
 ('translation/battle_messages_draft.json',7014,'史莱姆王','{{term:atlas:キングスライム}}','キング为史莱姆王的简称，配方对白指该怪物。'),
 ('translation/battle_messages_draft.json',7015,'史莱姆帝王','{{term:atlas:スライムエンペラー}}','エンペラー为史莱姆帝王的简称。'),
 ('translation/battle_messages_draft.json',7016,'贝霍伊米史莱姆','{{term:atlas:ベホイミスライム}}','べホイミ为贝霍伊米史莱姆的简称。'),
 ('translation/battle_messages_draft.json',7152,'霍伊米史莱姆','{{term:atlas:ホイミスライム}}','ホイミ为配方中的霍伊米史莱姆简称。'),
 ('translation/battle_messages_draft.json',8259,'金属史莱姆女王','{{term:internal:メタルクィーン}}','原文メタルクィーン，现译为项目暂定名称。'),
 ('translation/battle_messages_draft.json',8326,'金属史莱姆王','{{term:atlas:メタルキング}}','メタルなキング为金属史莱姆王的描述性简称。'),
 ('translation/battle_messages_draft.json',14302,'史莱姆','{{term:atlas:スライム}}','原文明确スライム；其他同句魔物独立绑定。'),
 ('translation/battle_messages_draft.json',14340,'史莱姆','{{term:atlas:スライム}}','原文明确スライム；其他同句魔物独立绑定。'),
 ]
 for case in cases:replace(*case)
 for path,rows in paths.items():(ROOT/path).write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (ROOT/'reports/术语标记语境称谓逐项绑定.json').write_text(json.dumps({'scope':'原文假名变体、省略主语和配方简称的人工绑定；不改变现有译文。','changes':changes},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('changes',len(changes))
if __name__=='__main__':main()
