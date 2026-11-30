#!/usr/bin/env python3
"""Bind reviewed literal proper names while preserving ambiguous common words."""
import json
from pathlib import Path
import term_tokens
ROOT=Path(__file__).resolve().parent.parent
B='translation/battle_messages_draft.json';P='translation/part21_full_draft.json';S='translation/shared_scenes/slot-4768.json';R='translation/shared_scenes/slot-4744.json';V='translation/mov_scripts/mov01_13.json'
CASES=[
 (P,423,'大铁锤','{{term:internal:おおかなづち}}','武器名，不能关联同名怪物。'),(P,2889,'铁蚁','{{term:internal:アンアン}}','怪物默认昵称独立于物种名称。'),(P,3317,'海狮的卷轴','{{term:internal:アシカの巻物}}','未鉴定卷轴名，不能关联同名怪物。'),
 (B,9137,'烈火蛙','{{term:internal:ファイヤーケロッグ}}','配方的炎のカエル为现译中的烈火蛙。'),(B,9170,'大师人鱼怪','{{term:internal:グレイトマーマン}}','同一配方中的グレイトなマーマン。'),(B,10948,'人鱼王','{{term:atlas:キングマーマン}}','マーマンの王様为该角色的描述性称呼。'),
 (R,435,'牧舍','{{term:internal:ぼくじょう}}','原文ぼくじょう单独管理，不自动等同牧舎。'),(R,441,'牧舍','{{term:internal:ぼくじょう}}','原文ぼくじょう单独管理，不自动等同牧舎。'),
 (S,2363,'被诅咒的地下庭园','{{term:internal:呪われたの地下庭園}}','保留特殊原文独立条目；语义待复核。'),
 (S,2412,'灼热洞穴','{{term:internal:しゃくねつの洞穴}}','原文写法单独管理。'),(S,2448,'灼热洞穴','{{term:internal:しゃくねつの洞穴}}','原文写法单独管理。'),
 (S,2414,'幻雪迷宫','{{term:internal:まばろし雪の迷宮}}','原文写法单独管理。'),(S,2450,'幻雪迷宫','{{term:internal:まばろし雪の迷宮}}','原文写法单独管理。'),
 (S,2422,'被诅咒的地下庭园','{{term:internal:のろわれた地下闘技場}}','原文是地下斗技场，与庭园不同，保留独立待复核条目。'),(S,2458,'被诅咒的地下庭园','{{term:internal:のろわれた地下闘技場}}','原文是地下斗技场，与庭园不同，保留独立待复核条目。'),
 (V,34,'不可思议的壶','{{term:internal:不思議の壷}}','字幕语境指同一不可思议之壶，原文为形容词短语。')]
def main():
 reg=term_tokens.load_registry();files={};changes=[]
 for path,i,old,new,reason in CASES:
  if path not in files:files[path]=json.loads((ROOT/path).read_text(encoding='utf-8'))
  e=files[path][i];before=e['translation'];assert before.count(old)==1,(path,i,old,before)
  after=before.replace(old,new);assert term_tokens.expand(before,reg)==term_tokens.expand(after,reg),(path,i)
  e['translation']=after;changes.append({'path':path,'entry':i,'id':e.get('id'),'before':before,'after':after,'reason':reason})
 for path,rows in files.items():(ROOT/path).write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (ROOT/'reports/术语标记同形候选逐项绑定.json').write_text(json.dumps({'scope':'人工区分同形普通词和名称后，仅绑定已明确对象；不同日文的名称保持独立。','changes':changes},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('changes',len(changes))
if __name__=='__main__':main()
