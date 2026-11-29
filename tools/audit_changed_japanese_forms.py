#!/usr/bin/env python3
"""Find kana and possible non-simplified Han in Korean-changed, CN-changed records.

ICU Traditional-Simplified and a small explicit Japanese-variant map generate
review candidates, not definitive language classification.
"""
import collections,ctypes,ctypes.util,json,unicodedata
from pathlib import Path
import message_table
ROOT=Path(__file__).resolve().parent.parent
SRC=Path('/tmp/yangus-korean-audit-reviewed.json')
OUT=ROOT/'reports/korean_changed_cn_changed_script_audit.json'
L=ctypes.CDLL(ctypes.util.find_library('icui18n'));U=ctypes.c_uint16;I=ctypes.c_int32;P=ctypes.POINTER
version=L._name.split('.so.')[-1]
def sym(n):return getattr(L,n+'_'+version)
op=sym('utrans_openU');op.argtypes=[P(U),I,I,P(U),I,ctypes.c_void_p,P(I)];op.restype=ctypes.c_void_p
tr=sym('utrans_transUChars');tr.argtypes=[ctypes.c_void_p,P(U),P(I),I,I,P(I),P(I)];tr.restype=None
name='Traditional-Simplified'.encode('utf-16-le');u=(U*(len(name)//2)).from_buffer_copy(name);err=I(0);trans=op(u,len(u),0,None,0,None,ctypes.byref(err))
if not trans or err.value:raise RuntimeError('ICU transliterator unavailable')
variants={'獣':'兽','壷':'壶','転':'转','変':'变','広':'广','辺':'边','伝':'传','亜':'亚','悪':'恶','圧':'压','囲':'围','為':'为','医':'医','駅':'站','応':'应','黄':'黄','欧':'欧','殴':'殴','温':'温','穏':'稳','仮':'假','価':'价','画':'画','会':'会','絵':'绘','拡':'扩','覚':'觉','学':'学','楽':'乐','割':'割','巻':'卷','勧':'劝','観':'观','関':'关','歓':'欢','気':'气','帰':'归','旧':'旧','挙':'举','狭':'狭','郷':'乡','暁':'晓','区':'区','勲':'勋','経':'经','蛍':'萤','軽':'轻','渓':'溪','継':'继','鶏':'鸡','芸':'艺','撃':'击','検':'检','剣':'剑','険':'险','圏':'圈','権':'权','顕':'显','験':'验','厳':'严','効':'效','鉱':'矿','号':'号','国':'国','黒':'黑','砕':'碎','剤':'剂','雑':'杂','賛':'赞','残':'残','糸':'丝','歯':'齿','児':'儿','辞':'辞','実':'实','写':'写','寿':'寿','収':'收','従':'从','獣':'兽','縦':'纵','縮':'缩','粛':'肃','処':'处','緒':'绪','将':'将','称':'称','焼':'烧','証':'证','条':'条','状':'状','乗':'乘','浄':'净','剰':'剩','畳':'叠','縄':'绳','壌':'壤','嬢':'娘','譲':'让','醸':'酿','触':'触','織':'织','職':'职','寝':'寝','慎':'慎','尽':'尽','図':'图','粋':'粹','酔':'醉','随':'随','数':'数','枢':'枢','瀬':'濑','声':'声','斉':'齐','斎':'斋','剤':'剂','静':'静','斉':'齐','摂':'摄','窃':'窃','戦':'战','浅':'浅','潜':'潜','繊':'纤','禅':'禅','曽':'曾','双':'双','壮':'壮','捜':'搜','挿':'插','巣':'巢','争':'争','荘':'庄','装':'装','総':'总','騒':'骚','増':'增','蔵':'藏','臓':'脏','続':'续','堕':'堕','対':'对','帯':'带','滞':'滞','団':'团','弾':'弹','断':'断','遅':'迟','昼':'昼','虫':'虫','鋳':'铸','庁':'厅','徴':'征','聴':'听','鎮':'镇','鉄':'铁','点':'点','伝':'传','党':'党','盗':'盗','闘':'斗','当':'当','灯':'灯','陶':'陶','読':'读','届':'届','縄':'绳','弐':'贰','悩':'恼','脳':'脑','覇':'霸','拝':'拜','廃':'废','売':'卖','麦':'麦','髪':'发','発':'发','抜':'拔','晩':'晚','蛮':'蛮','秘':'秘','浜':'滨','払':'払','仏':'佛','並':'并','変':'变','宝':'宝','豊':'丰','褒':'褒','没':'没','翻':'翻','満':'满','黙':'默','訳':'译','薬':'药','与':'与','誉':'誉','揺':'摇','様':'样','謡':'谣','来':'来','覧':'览','竜':'龙','両':'两','猟':'猎','緑':'绿','涙':'泪','塁':'垒','類':'类','礼':'礼','励':'励','齢':'龄','恋':'恋','炉':'炉','労':'劳','録':'录','湾':'湾'}
cache={}
def simplified(c):
 if c in cache:return cache[c]
 if c in variants:result=variants[c]
 else:
  b=c.encode('utf-16-le');v=(U*16)();ctypes.memmove(v,b,len(b));n=I(len(b)//2);end=I(n.value);error=I(0)
  tr(trans,v,ctypes.byref(n),16,0,ctypes.byref(end),ctypes.byref(error))
  if error.value:raise RuntimeError(error.value)
  result=bytes(v)[:n.value*2].decode('utf-16-le')
 cache[c]=result;return result

def is_player(table,ident):return table in ('4788','154:22') and (ident.startswith('f4:') or ident in ('f0:0009','f0:0010'))
def scan_gap(raw,spans):
 intervals=[(s['record_offset'],s['record_offset']+3+2*s['utf16_code_units']) for s in spans]
 for i in range(len(raw)-2):
  if any(i<end and start<i+3 for start,end in intervals):continue
  try:c=raw[i:i+3].decode('utf-8')
  except UnicodeDecodeError:continue
  if len(c)==1:yield i,c
m=json.loads(SRC.read_text(encoding='utf-8'));records=[];stats=collections.Counter();chars=collections.Counter()
for e in m['changed_records']:
 if e['status']!='chinese_raw_changed':continue
 stats['changed_records']+=1
 if is_player(e['table'],e['id']):stats['input_records_excluded']+=1;continue
 raw=bytes.fromhex(e['chinese_raw_hex']);spans=message_table.candidate_text(raw);hits=[]
 def consider(c,kind,offset):
  if '\u3040'<=c<='\u30ff' and unicodedata.category(c).startswith(('L','M')):hits.append({'char':c,'suggestion':None,'kind':kind,'offset':offset,'class':'kana'})
  elif '\u3400'<=c<='\u9fff' or '\uf900'<=c<='\ufaff':
   alt=simplified(c)
   if alt!=c:hits.append({'char':c,'suggestion':alt,'kind':kind,'offset':offset,'class':'variant_candidate'})
 for i,span in enumerate(spans):
  for j,c in enumerate(span['text']):consider(c,f'utf16_span_{i}',j)
 for off,c in scan_gap(raw,spans):consider(c,'utf8_gap',off)
 if hits:
  stats['records_with_candidates']+=1
  for h in hits:stats[h['class']+'_hits']+=1;chars[(h['char'],h['suggestion'])]+=1
  records.append({'table':e['table'],'id':e['id'],'japanese_spans':e['japanese_spans'],'chinese_spans':e['chinese_spans'],'hits':hits,'chinese_raw_hex':e['chinese_raw_hex']})
result={'source_archive_sha256':m['archive_sha256'],'scope':'Korean-changed and Chinese-byte-changed records in 47 message tables and 3 embedded message tables; input-character tables excluded',
        'stats':dict(stats),'character_counts':[{'char':c,'suggestion':s,'hits':n} for (c,s),n in chars.most_common()], 'records':records,
        'limitations':'Candidate spans and three-byte UTF-8 sequences outside spans only; ICU traditional-to-simplified and handpicked Japanese variants are not comprehensive or sufficient to determine meaning; UTF-8 byte-pattern matches can be control-data coincidences; other encodings, images, videos, unrecognized resources, and semantic omissions excluded.'}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'stats':dict(stats),'characters':result['character_counts']},ensure_ascii=False))
