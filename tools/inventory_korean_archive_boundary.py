#!/usr/bin/env python3
"""Compare compressed FPK slot payloads and link r327 input inventories."""
import collections,hashlib,json
from pathlib import Path
import fpk
ROOT=Path(__file__).resolve().parent.parent
JP=Path('/tmp/yangus-scan/IMAGE.BIN');KR=Path('/tmp/yangus-scan/IMAGE-kr.BIN')
HASHES={JP:'19b54d85caef2bbd8e78ec05b9263a280d0b75f3ca9feaaf6325f51dc22fa764',KR:'21b61b4ce29c070617047f5f2dab48f7a97483ca41ade41f96e77719c8d04228'}
def digest(data):return hashlib.sha256(data).hexdigest()
def filehash(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 for p,h in HASHES.items():assert filehash(p)==h
 images_path=ROOT/'reports/图片文字r327构建输入与覆盖边界.json'; images=json.loads(images_path.read_bytes()); targeted={e['slot'] for e in images['entries']}
 rows=[];counts=collections.Counter()
 with JP.open('rb') as a, KR.open('rb') as b:
  ji=fpk.read_index(a);ki=fpk.read_index(b);assert ji['entry_count']==ki['entry_count']==4793
  for j,k in zip(ji['entries'],ki['entries']):
   assert j['id']==k['id'];n=j['id'];a.seek(j['offset']);left=a.read(j['stored_size']);b.seek(k['offset']);right=b.read(k['stored_size'])
   if left==right:continue
   category='图片相关槽' if n in (2,4,5,9,4732,4737) or 10<=n<=153 else '混合资源154' if n==154 else '消息表' if 4742<=n<=4788 else '未分类槽'
   counts[category]+=1
   row={'槽':n,'类别候选':category,'日版压缩SHA256':digest(left),'韩版压缩SHA256':digest(right),'日版长度':len(left),'韩版长度':len(right),'r327结构化纹理输入涉及此槽':n in targeted}
   # Previously extracted buffers are supporting evidence, not independently validated decoder outputs.
   jp=Path('/tmp/yangus-scan/jp')/f'{n}.bin';kr=Path('/tmp/yangus-scan/kr')/f'{n}.bin'
   if jp.is_file() and kr.is_file():
    row['历史提取日版SHA256']=filehash(jp);row['历史提取韩版SHA256']=filehash(kr);row['历史提取内容相同']=row['历史提取日版SHA256']==row['历史提取韩版SHA256']
   rows.append(row)
 out={'日版档案SHA256':HASHES[JP],'韩版档案SHA256':HASHES[KR],'图片清单SHA256':filehash(images_path),'范围':'逐槽使用各自索引比对4793项压缩负载；不以偏移变化判为内容变化。','统计':{'压缩负载不同槽':len(rows),**dict(counts),'结构化图片输入涉及的图片相关差异槽':sum(r['类别候选']=='图片相关槽' and r['r327结构化纹理输入涉及此槽'] for r in rows),'未涉及结构化图片输入的图片相关差异槽':sum(r['类别候选']=='图片相关槽' and not r['r327结构化纹理输入涉及此槽'] for r in rows)},'限制':'压缩不同不自动证明解压内容或翻译不同；历史提取结果未在本工具中重新验证解码，不能作为独立解码证明。结构化输入涉及槽不证明覆盖该槽全部纹理或文字；不审计槽内子资源、ELF、字幕、FPK填充和未知格式。韩版未改资源亦可能包含需要汉化的内容。','项目':rows}
 print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
