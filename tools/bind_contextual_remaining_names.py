#!/usr/bin/env python3
"""Bind reviewed proper names expressed via context or shortened forms."""
import json
from pathlib import Path
import term_tokens
ROOT=Path(__file__).resolve().parent.parent
B='translation/battle_messages_draft.json';S='translation/shared_scenes/slot-4742.json';M='translation/menu_settings_draft.json';P='translation/shared_scenes/slot-4754.json'
CASES=[
 (B,2352,'圣宝','{{term:internal:聖なる宝}}','同一记录后句明确三件聖なる宝。'),(B,2356,'圣宝','{{term:internal:聖なる宝}}','同一记录后句明确三件聖なる宝。'),
 (B,4898,'机械鸟','{{term:atlas:メタッピー}}','同一配方的キカイノトリ按现有中文怪物名称绑定。'),
 (B,6913,'蓝龙','{{term:atlas:キースドラゴン}}','キース为该配方中蓝龙的简称。'),(B,6915,'红龙','{{term:atlas:ダースドラゴン}}','ダース为该配方中红龙的简称。'),
 (B,7954,'魔王之影','{{term:atlas:まおうのかげ}}','魔王のカゲ为该怪物名的汉字与片假名写法。'),
 (B,9168,'人鱼王','{{term:atlas:キングマーマン}}','マーマンの王様为人鱼王的描述性简称。'),(B,10212,'妖怪蘑菇','{{term:atlas:おばけキノコ}}','同一记录以おばけ称呼该蘑菇，现译使用妖怪蘑菇。'),
 (B,10108,'水晶楼梯','{{term:internal:クリスタルの階段}}','同一提示说明水晶楼梯。'),(B,11431,'木楼梯','{{term:internal:木の階段}}','木でできた階段为木楼梯。'),(B,12327,'木楼梯','{{term:internal:木の階段}}','前一片段的木でできた階段。'),
 (B,12473,'木楼梯','{{term:internal:木の階段}}','木と鉄とクリスタルの階段中的木楼梯。'),(B,12473,'铁楼梯','{{term:internal:鉄の階段}}','木と鉄とクリスタルの階段中的铁楼梯。'),
 (B,12567,'潘多拉盒','{{term:atlas:パンドラボックス}}','同一记录的パンドラの箱。'),(B,12693,'水晶楼梯','{{term:internal:クリスタルの階段}}','クリスタルでできた階段。'),
 (B,12969,'条纹猫','{{term:atlas:しましまキャット}}','同一伙伴对白描述条纹猫。'),
 (B,12971,'喵格斯','{{term:internal:ニャンガス}}','原文ニャンガス为独立昵称。'),(B,12980,'喵格斯','{{term:internal:ニャンガス}}','原文ニャンガス为独立昵称。'),
 (B,13238,'恶魔领主','{{term:atlas:デビルロード}}','でびるろーど为デビルロード的假名写法。'),(B,13239,'明星奇美拉','{{term:atlas:スターキメラ}}','すたーきめら为スターキメラ的假名写法。'),
 (B,13248,'恶魔领主','{{term:atlas:デビルロード}}','でびるろーど为デビルロード的假名写法。'),(B,13249,'明星奇美拉','{{term:atlas:スターキメラ}}','同一配方中的すたーきめら。'),
 (B,13508,'水晶楼梯','{{term:internal:クリスタルの階段}}','前一片段指水晶楼梯。'),(B,13527,'水晶楼梯','{{term:internal:クリスタルの階段}}','くりすたるノカイダン指水晶楼梯。'),
 (S,980,'波比','{{term:internal:ポッピ}}','同一记录前句明确波比。'),
 (S,3444,'麦基','{{term:internal:マギー}}','现译明确指麦基的儿子。'),(S,3453,'麦基','{{term:internal:マギー}}','现译明确指麦基的儿子。'),
 (S,3760,'幻雪迷宫','{{term:internal:まぼろし雪の迷宮}}','当前记录指向相邻剧情中的幻雪迷宫。'),(S,3772,'幻雪迷宫','{{term:internal:まぼろし雪の迷宮}}','当前记录指向相邻剧情中的幻雪迷宫。'),
 (S,3835,'麦基','{{term:internal:マギー}}','現译以人物名指代魔法屋老板。'),
 (S,4049,'麦基','{{term:internal:マギー}}','现译以人物名指代魔法屋老板。'),(S,4055,'麦基','{{term:internal:マギー}}','现译以人物名指代魔法屋老板。'),(S,4078,'麦基','{{term:internal:マギー}}','现译以人物名指代魔法屋老板。'),(S,4084,'麦基','{{term:internal:マギー}}','现译以人物名指代魔法屋老板。'),
 (M,369,'小徽章','{{term:internal:ちいさなメダル}}','已交出的小徽章数为已知界面对象。'),(P,618,'小徽章','{{term:internal:ちいさなメダル}}','现译指同一徽章兑换机制。')]
def main():
 reg=term_tokens.load_registry();files={};changes=[]
 for path,i,old,new,reason in CASES:
  if path not in files:files[path]=json.loads((ROOT/path).read_text(encoding='utf-8'))
  e=files[path][i];before=e['translation'];assert old in before,(path,i,old)
  after=before.replace(old,new);assert term_tokens.expand(before,reg)==term_tokens.expand(after,reg),(path,i)
  e['translation']=after;changes.append({'path':path,'entry':i,'id':e.get('id'),'before':before,'after':after,'reason':reason})
 for path,rows in files.items():(ROOT/path).write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (ROOT/'reports/术语标记上下文专名补充绑定.json').write_text(json.dumps({'scope':'按语境核对的简称、表记变体和省略对象；不改原译。','changes':changes},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('changes',len(changes))
if __name__=='__main__':main()
