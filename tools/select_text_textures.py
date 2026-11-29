#!/usr/bin/env python3
"""Select known text-bearing texture atlases, including glyphs and duplicate copies."""
import collections,json,shutil
from pathlib import Path
root=Path(__file__).resolve().parent.parent/'图片汉化编辑包'
src=root/'全部已盘点日文纹理_彩色平铺';out=root/'含文字日文纹理_彩色平铺'
out.mkdir(exist_ok=False)
m=json.loads((src/'纹理索引.json').read_text(encoding='utf-8'))
def pick(e):
 s,o,i=e['slot'],e['outer'],e['inner']
 if s==2:return o in (2,3)
 if s==4:return o==0
 if s==5:return o in (1,2,3,4,9)
 if s==9:return o==0
 if 10<=s<=152 and s!=16:return o==0
 if s==153:return o in (0,1,2,3,4)
 if s==4732:return o in (1,2,6,7)
 if s==4737:return o not in (0,3)
 if s==154:
  return (o==9 and i in (1,2,6,7)) or (o==14 and i not in (0,3)) or o==11 or (o==15 and i==6) or (o==18 and i in (0,1))
 return False
selected=[e for e in m['textures'] if pick(e)]
for e in selected:
 f=src/e['filename'];d=out/e['filename']
 if d.exists():raise ValueError(d)
 shutil.copy2(f,d)
(out/'纹理索引.json').write_text(json.dumps({'textures':selected},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(out/'使用说明.md').write_text(f'''# 含文字的日文彩色纹理\n\n本目录平铺 {len(selected)} 张从已盘点日版 wZIM 中筛出的彩色完整纹理，包含日文、英文、数字文字或字形图标；按键字母、版权文字和资源槽 154 的相应副本也保留。槽 4737 实际包含一组带文字的图标，之前将其称为起名输入盘的说法有误。\n\n筛选基于纹理内容检查及现有资源盘点，不代表已经穷尽游戏所有图形格式或所有存在文字的画面。完整纹理可能同时含有图标或其他装饰；纹理索引.json 保留来源和已有汉化条目。\n\n颜色来自资源内调色板，游戏内混合、透明度与纹理显示范围未逐一验证；文件为完整纹理而非合成画面。修改后需要重新编码与游戏内测试。\n''',encoding='utf-8')
print('count',len(selected),'by_slot_group',dict(collections.Counter('地名' if 10<=e['slot']<=152 else str(e['slot']) for e in selected)))
print('files',len(list(out.glob('*.png'))),'dirs',sum(p.is_dir() for p in out.iterdir()))
