import argparse,json,hashlib
from pathlib import Path

parser=argparse.ArgumentParser(description="Cross-check reviewed icon records against a confirmed build; abort if review evidence is stale.")
parser.add_argument("--build",type=Path,required=True)
parser.add_argument("--output",type=Path,required=True)
args=parser.parse_args()
import fpk,v3a,message_table
reports=['reports/共享主线药草类获得图标复核.json','reports/药草与麻痹种子图标断行复核.json','reports/共享主线卷轴壶钥匙与怪物图标邻接复核.json','reports/共享主线金币获得提示图标与金额复核.json','reports/伙伴携带条件与莫力道具图标复核.json','reports/铁匠道具情报与图标语气复核.json','reports/麦基捕捉提示图标与口癖断行复核.json']
refs={}
for path in reports:
 x=json.load(open(path))
 for z in x['项目']:
  pair=(z['日文字节'],z['构建字节']);refs.setdefault(pair,[]).append({'报告':path,'编号':z['编号']})
slots=list(range(4743,4759))+list(range(4766,4787));codes={bytes.fromhex(c) for c in ('ce9a','ce9b','ce9c','ce9d','ce9e','ce9f','cea0','cea1','ceb6')}
def parse(data):return {r['id']:r for r in message_table.parse(data)['messages']}
def candidate(z):
 raw=bytes.fromhex(z['raw_hex']);spans=z['candidate_text'];return sorted({raw[p:p+2].hex() for p in range(len(raw)-1) if raw[p:p+2] in codes and not any(s['record_offset']<=p<s['record_offset']+3+2*s['utf16_code_units'] for s in spans)})
# Confirm source records remain equal to the actual latest built records.
rootorig=parse((args.build / '4742.bin').read_bytes())
with open(args.build / 'user-images/IMAGE-191.BIN','rb') as f:
 ix=fpk.read_index(f)
 def get(n):
  e=ix['entries'][n];f.seek(e['offset']);return parse(v3a.decompress(f.read(e['stored_size'])))
 rootbuilt=get(4742); verified={4742:(rootorig,rootbuilt)}
 for path in reports:
  for z in json.load(open(path))['项目']:
   source=int(str(z['资源'])[:4])
   if source not in verified:verified[source]=(parse((args.build / f'{source}.bin').read_bytes()),get(source))
   o,c=verified[source];assert o[z['编号']]['raw_hex']==z['日文字节'] and c[z['编号']]['raw_hex']==z['构建字节'],(path,z['编号'])
 matched={};pending=[];total=0
 for n in slots:
  original=parse((args.build / f'{n}.bin').read_bytes());built=get(n)
  for k,z in original.items():
   icons=candidate(z)
   if not icons:continue
   total+=1;assert k in built,(n,k);pair=(z['raw_hex'],built[k]['raw_hex'])
   if pair in refs:
    digest=hashlib.sha256(bytes.fromhex(pair[0])+b'\0'+bytes.fromhex(pair[1])).hexdigest();entry=matched.setdefault(digest,{'原版记录SHA256':hashlib.sha256(bytes.fromhex(pair[0])).hexdigest(),'构建记录SHA256':hashlib.sha256(bytes.fromhex(pair[1])).hexdigest(),'复用依据':refs[pair],'图标':icons,'位置':[]});entry['位置'].append({'资源':n,'编号':k})
   else:
    pending.append({'资源':n,'编号':k,'图标候选':icons,'日文':[x['text'] for x in z['candidate_text']],'当前译文':[x['text'] for x in built[k]['candidate_text']],'日文字节':z['raw_hex'],'构建字节':built[k]['raw_hex'],'状态':'未与本次七份参考报告完全匹配；需查该记录的其他既有报告及上下文后判断。'})
matched=list(matched.values());count=sum(len(x['位置']) for x in matched);assert total==count+len(pending)
pending_groups={}
for z in pending:
 key=(z['日文字节'],z['构建字节']);item=pending_groups.get(key)
 if item is None:
  item={k:v for k,v in z.items() if k not in ('资源','编号')};item['位置']=[];pending_groups[key]=item
 item['位置'].append({'资源':z['资源'],'编号':z['编号']})
pending_groups=list(pending_groups.values())
r={'构建':str(args.build),'范围':'4743–4758、4766–4786 共37份独立场景资源；从原版文本片段外筛选9种已关注图标候选，对照指定构建。','参考报告':reports,'匹配规则':'原版记录和构建记录均与参考记录完整字节相同方可复用图标邻接结论；不同资源编号不因相同而合并。','统计':{'候选记录':total,'可复用记录':count,'可复用独立字节对':len(matched),'本次参考未匹配':len(pending),'未匹配独立字节对':len(pending_groups)},'限制':'仅筛选指定9种代码；未匹配不等于尚未被其他报告审查，也不等于存在错误；画面、动态量与自动换行待实机。','已复用组':matched,'待比对':pending_groups}
with args.output.open('x',encoding='utf-8') as output:output.write(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(r['统计'],ensure_ascii=False))
