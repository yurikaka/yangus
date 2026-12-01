#!/usr/bin/env python3
"""Reconcile currently detected candidates against recorded context decisions."""
import argparse,hashlib,json
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
LITERAL=ROOT/'reports/术语标记剩余同形文本候选.json'
OLD=ROOT/'reports/术语标记剩余同形候选判断.json'
ABILITY=ROOT/'reports/能力术语剩余候选语境判断.json'
KANA=ROOT/'reports/术语假名异体候选扫描.json'
KANA_REVIEW=ROOT/'reports/术语假名异体候选判断.json'
CONDITION_REVIEW=ROOT/'reports/条件短名称候选判断.json'

NEW_DECISIONS={
 ('translation/part21_full_draft.json','ed:0000','史莱姆'):('不绑定','此处是怪物系别标签，不是图鉴中单只怪物的名称；完整系别名称另行保留。'),
 ('translation/part21_full_draft.json','3c:0036','海狮'):('不绑定','未鉴定卷轴使用普通海狮作为外观名称，日文アシカ不是怪物シーライオン。'),
 ('translation/part21_full_draft.json','79:0032','魔法水'):('不绑定','魔法水壶对应魔法の水差し，魔法修饰水壶；中文前缀不是独立道具魔法の水。前一片段的魔法之水已绑定。'),
 ('translation/part21_full_draft.json','6c:0004','面包'):('不绑定','此处是「くさりきったパン」道具说明中对该道具的描述，不是普通「パン」的完整名称。'),
 ('translation/battle_messages_draft.json','8c:0692','毒箭'):('暂不绑定','射手谈论毒矢，一般描述；没有证据确认是玩家道具「毒の矢」。'),
 ('translation/shared_scenes/slot-4780.json','83:0186','毒箭'):('暂不绑定','回忆标题中的敌人毒矢，不能仅凭中文同形认定为道具「毒の矢」。'),
 ('translation/shared_scenes/slot-4780.json','83:0219','毒箭'):('暂不绑定','同一回忆标题的确认文本；敌人毒矢是否等同玩家道具缺少机制证据。'),
}
def literal_key(e):
 return (e['文件'],e['序号'],e['字面文字'],tuple((x['字典'],x['日文'],x['变体']) for x in e['候选术语']))
def main():
 p=argparse.ArgumentParser();p.add_argument('--exact',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 current=json.loads(LITERAL.read_text(encoding='utf-8'))['候选'];old={literal_key(e):e for e in json.loads(OLD.read_text(encoding='utf-8'))['项目']};decisions=[]
 for e in current:
  previous=old.get(literal_key(e));extra=NEW_DECISIONS.get((e['文件'],e['id'],e['字面文字']))
  if previous:
   reason=previous['原因'];status='待机制证据' if e['字面文字']=='小恶魔' else '不绑定'
  elif extra:status,reason=extra
  else:status,reason='未判断','当前候选没有匹配的审查记录。'
  decisions.append({'kind':'中文同形','file':e['文件'],'id':e['id'],'entry':e['序号'],'candidate':e['字面文字'],'status':status,'reason':reason})
 previous={(e['文件'],e['id'],e['源词']):e for e in json.loads(ABILITY.read_text(encoding='utf-8'))['entries']}
 condition={(e['file'],e['id'],e['candidate']):e for e in json.loads(CONDITION_REVIEW.read_text(encoding='utf-8'))['entries']}
 for e in json.loads(a.exact.read_text(encoding='utf-8'))['候选']:
  prior=previous.get((e['文件'],e['id'],e['源词']))
  extra=condition.get((e['文件'],e['id'],e['源词']))
  if extra:status,reason=extra['status'],extra['reason']
  elif not prior:status,reason='未判断','当前候选没有匹配的审查记录。'
  else:
   reason=prior['judgment'];status='待机制证据' if e['id']=='81:0312' and e['源词']=='ぶんれつ' else '不绑定'
  decisions.append({'kind':'原文精确匹配','file':e['文件'],'id':e['id'],'candidate':e['源词'],'status':status,'reason':reason})
 reviewed={(e['path'],e['id'],e['term']):e for e in json.loads(KANA_REVIEW.read_text(encoding='utf-8'))['entries']}
 for e in json.loads(KANA.read_text(encoding='utf-8'))['candidates']:
  prior=reviewed.get((e['path'],e['id'],e['term']));decisions.append({'kind':'假名异体','file':e['path'],'id':e['id'],'candidate':e['term'],'status':'不绑定' if prior else '未判断','reason':prior['judgment'] if prior else '当前候选没有匹配的审查记录。'})
 counts={k:sum(e['status']==k for e in decisions) for k in ('不绑定','暂不绑定','待机制证据','未判断')}
 sources=[LITERAL,OLD,ABILITY,KANA,KANA_REVIEW,CONDITION_REVIEW,a.exact]
 report={'method':'按文件、编号、原文词条或中文候选与既有逐项判断对照，并单列四个新增同形候选；所有当前扫描候选均保留决定和原因。','limitations':'只汇总这三类扫描的当前结果；不能覆盖未入库专名、未匹配简称、扫描误差或其他历史报告中的候选。暂不绑定表示当前缺证据，不是已证实对象无关。','source_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},'counts':counts,'entries':decisions}
 a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(counts)
if __name__=='__main__':main()
