#!/usr/bin/env python3
"""Create subtitle, image and historical P0 work items from pinned inventories."""
import collections,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
FILES={'baseline':'reports/文本审查总基线r327.json','subtitle':'reports/字幕历史逐句复核范围与r327逐条比对.json','images':'reports/图片文字r327构建输入与覆盖边界.json','feedback':'reports/P0错配与玩家反馈清单.json'}
def read(p):return json.loads((ROOT/p).read_bytes())
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def main():
    d={k:read(p) for k,p in FILES.items()};assert d['subtitle']['总基线SHA256']==sha(FILES['baseline'])
    script=collections.defaultdict(list)
    for e in d['subtitle']['项目']:script[e['脚本']].append(e)
    base_scripts=collections.Counter(e['脚本'] for e in d['baseline']['字幕'])
    assert {k:len(v) for k,v in script.items()}==dict(base_scripts)
    subtitles=[]
    for name,entries in sorted(script.items()):
        subtitles.append({'id':name,'序号':[e['序号'] for e in entries],'数量':len(entries),'历史证据分类':dict(collections.Counter(e['状态'] for e in entries)),'优先级':'P3，若关联P0错配则优先','任务':'关联历史报告与后续决定，核原文、译文和术语；时序、语音及画面另行验证。','完成条件':'逐条有可追溯判断；修正已构建验证；待实机项目保留明确状态。'})
    groups=collections.defaultdict(list)
    for e in d['images']['entries']:groups[(e['slot'],e['outer'],e['inner'])].append(e)
    images=[]
    for key,entries in sorted(groups.items()):
        images.append({'纹理':list(key),'位置数':len(entries),'id':[e['id'] for e in entries],'优先级':'P1 地名和常用操作；其他依实际用途排序','任务':'核查原版文字、图片实际像素与术语；确认拼合、游戏显示范围和是否与早期标签重叠。','完成条件':'文字与画面判断可追溯；像素修正使用原版调色板索引，构建回读并按用途实机验证。'})
    feedback=[]
    for e in d['feedback']['项目']:
        feedback.append({'id':e['id'],'主题':e['主题'],'历史资源描述':e.get('资源'),'历史状态':e.get('现状'),'下一步':e.get('下一步'),'历史子项':e.get('分项',[]),'优先级':'P0','约束':'原清单以r197为基线；行动前对照r327、相关后续报告和用户反馈，不自动重新修复。'})
    out={'来源':{k:{'路径':p,'SHA256':sha(p)} for k,p in FILES.items()},'范围':'登记字幕、结构化纹理目标和历史P0索引；不构成全量未知资源清单。','统计':{'字幕脚本':len(subtitles),'字幕条目':sum(x['数量'] for x in subtitles),'纹理':len(images),'结构化矩形':sum(x['位置数'] for x in images),'历史P0主题':len(feedback)},'限制':'图片矩形、标签和纹理并非独立文字数；画面和语义未经此工具验证。P0状态来自旧版，须回查当前；未知资源、未登记字幕和未列入的玩家反馈仍需补充。','P0':feedback,'字幕':subtitles,'图片':images}
    print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':main()
