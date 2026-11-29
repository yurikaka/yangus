#!/usr/bin/env python3
"""Export original texture regions with context. These are not verified game UVs."""
import json
from pathlib import Path
from PIL import ImageChops
import export_graphics_edit_pack as source

ROOT = source.OUT
OUT = ROOT / '日文原版_扩边参考'
PADDING = 8

def main():
    manifest = json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8'))
    OUT.mkdir(exist_ok=False)
    entries = []
    for entry in manifest['entries']:
        plane = source.decode(source.blob(entry['slot'], entry['image'], False),
                              *entry['plane_size'], entry['bits'])
        x0,y0,x1,y1=entry['box_inclusive']
        box=(max(0,x0-PADDING),max(0,y0-PADDING),
             min(plane.width,x1+1+PADDING),min(plane.height,y1+1+PADDING))
        image=plane.crop(box)
        image.save(OUT / entry['filename'])
        entries.append({'id':entry['id'],'filename':entry['filename'],
                        'slot':entry['slot'],'image':entry['image'],
                        'crop_xyxy_exclusive':list(box),
                        'old_edit_box_inclusive':entry['box_inclusive'],
                        'repeat_x':entry['repeat_x'], 'png_size':list(image.size)})
    (OUT/'坐标映射.json').write_text(json.dumps({'padding_pixels':PADDING,
        'warning':'旧覆盖框向外扩展，并非有效日文边界或游戏显示范围；可能包含相邻图形。',
        'entries':entries},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (OUT/'说明.md').write_text('''# 日文原版扩边参考\n\n本目录 194 张图片来自日版原始纹理。以旧中文覆盖框为起点向各方向扩展 8 像素，并在纹理边界处截断。它不是已识别的日文字形边界，也不是游戏实际显示范围；部分相邻图形可能同时被包含或仍处于裁剪范围之外。请结合“完整日文原始纹理_显示范围待确认”及其中索引核对，若发现文字或装饰仍被裁掉，请以完整纹理为准。\n\n图片为色板索引灰度预览，不代表游戏中的实际颜色或透明度。若修改扩边图，只改目标图形，保留周围其他图形，保持文件名与尺寸；部分图共用纹理且扩边区域可能重叠，避免在不同图片上对同一位置做冲突修改。完整纹理中的重复图案可能需要同步处理。\n\n不超出日文可见边界可降低越界风险，但不能保证游戏显示范围、相邻图形和色板效果一定正确；重新编码导入后仍需验证。坐标映射.json 记录每张图的准确裁切位置及旧框，供回写时使用。\n''',encoding='utf-8')
    print(f'exported {len(entries)} padded original regions')

if __name__ == '__main__': main()
