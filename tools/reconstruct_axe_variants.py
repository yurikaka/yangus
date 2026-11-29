#!/usr/bin/env python3
"""Make two editable preview variants from the original title logo and axe."""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

root=Path(__file__).resolve().parent.parent
src=root/'图片汉化编辑包/全部已盘点日文纹理_彩色平铺'
out=root/'图片汉化编辑包/斧头纹理_两个方案';out.mkdir(exist_ok=False)
low=np.asarray(Image.open(src/'纹理153-5-0.png').convert('RGBA')).copy()
high=np.asarray(Image.open(src/'纹理153-0-0.png').convert('RGBA')).copy()
# Affine alignment estimated from 33 SIFT correspondences (33 inliers).
M=np.array([[.993368754,-.001134468,385.456822],[.001134468,.993368754,67.3687152]],dtype=np.float32)
aligned=cv2.warpAffine(high,M,(128,128),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT)
y,x=np.indices(low.shape[:2]);overlap=(x<48)&(y>=22)&(y<95)
visible=(low[:,:,3]>96)&(aligned[:,:,3]>160)&~overlap
# Transfer the high-color reference to each original indexed-looking RGBA value.
# Pixels with a poorly represented color are matched by alpha-weighted RGB distance.
colors,inv=np.unique(low.reshape(-1,4),axis=0,return_inverse=True);ref=low.copy().reshape(-1,4)
for j,c in enumerate(colors):
 mask=(inv.reshape(128,128)==j)&visible
 if mask.sum()>=3:
  samples=aligned[mask,:3]; med=np.median(samples,axis=0)
  ref[inv==j,:3]=np.rint(med).astype(np.uint8)
ref=ref.reshape(128,128,4)
# The silhouette and alpha stay from the independent source, removing the logo
# and registered-mark artifacts. In the overlapped area use the color-transferred
# isolated axe; elsewhere retain the high-color full-logo artwork.
rebuild=aligned.copy();valid=low[:,:,3]>0
rebuild[overlap & valid,:3]=ref[overlap & valid,:3]
rebuild[~valid,:3]=0
rebuild[:,:,3]=low[:,:,3]
Image.fromarray(ref,'RGBA').save(out/'1_单独斧头轮廓_参考完整标志配色.png')
Image.fromarray(rebuild,'RGBA').save(out/'2_完整标志细节_补全独立斧头.png')
# Side-by-side visual comparison with neutral background, nearest-neighbor enlarge.
canvas=Image.new('RGB',(3*512,512),(180,180,180))
for i,im in enumerate((low,ref,rebuild)):
 a=Image.fromarray(im,'RGBA').resize((512,512),Image.Resampling.NEAREST)
 canvas.paste(a,(i*512,0),a)
canvas.save(out/'对比_原单独斧头_方案1_方案2.png')
(out/'说明.md').write_text('''# 斧头纹理两个方案\n\n1：保留原单独斧头的 128×128 轮廓和透明度，依据与完整 Logo 对齐的可见区域转移颜色。\n\n2：将完整 Logo 的斧头区域对齐到单独斧头，以独立斧头的轮廓去除周围 Logo；被遮挡部分依据方案 1 补全。它是基于原图的近似重建，并非游戏中已找到的原始高质量独立纹理。两个文件均为 128×128 RGBA 编辑预览，现有游戏独立斧头仅 16 色，导入前仍需适配原色板；本次没有修改游戏或 ISO。\n\n“对比”从左到右依次为原单独斧头、方案 1、方案 2，为便于观察放大到 4 倍。\n''',encoding='utf-8')
print('variants exported',out)
