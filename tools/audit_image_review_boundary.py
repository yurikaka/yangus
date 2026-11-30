#!/usr/bin/env python3
"""Inventory r327 image inputs and their build evidence, without claiming pixel semantics."""
import collections
import hashlib
import json
from pathlib import Path
import prepare_confirmed_images as images

ROOT = Path(__file__).resolve().parent.parent

def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))

def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()

def main():
    log = read('build/confirmed-r327/build-log.json')
    build_report = read('build/confirmed-r327/user-images/构建与颜色报告.json')
    manifest, files = images.load(ROOT / 'assets/confirmed_textures')
    paths = {'banners':'translation/banners.json', 'picture_book':'translation/picture_book_dungeons.json', 'picture_book_labels':'translation/picture_book_labels.json', 'help_labels':'translation/help_image_labels.json', 'hud_labels':'translation/hud_image_labels.json', 'title_labels':'translation/title_image_labels.json', 'status_icons':'translation/status_icon_labels.json', 'user_image_manifest':'assets/confirmed_textures/manifest.json'}
    hashes = {key: {'path': path, 'sha256': sha(path), 'r327_log_sha256': log[key+'_sha256'], 'matches': sha(path) == log[key+'_sha256']} for key, path in paths.items()}
    digest = images.digest(files)
    assert all(v['matches'] for v in hashes.values()) and digest == log['user_images_sha256'] == build_report['source_images_sha256']
    built = {e['id']: e for e in build_report['entries']}
    textures = {(e['slot'],e['outer'],e['inner']):e for e in build_report['textures']}
    rows = []
    for entry, _ in files:
        b = built[entry['id']]; t = textures[(entry['slot'],entry['outer'],entry['inner'])]
        assert all(entry[k] == b[k] for k in ('filename','index_sha256','palette_sha256'))
        assert entry['original_texture_sha256'] == t['original_sha256'] and t['palette_equal_original'] and t['outside_boxes_equal_original']
        rows.append({k:entry.get(k) for k in ('id','filename','slot','outer','inner','box_inclusive','source','translation','status','index_asset','index_sha256','original_texture_sha256','palette_sha256','bits')})
    assert len(rows) == len(built) == build_report['image_count'] and len(textures) == build_report['texture_count']
    revisions=read('assets/confirmed_textures/revision_catalog.json')['entries']
    names={e['filename'] for e in manifest['entries']}
    revision_rows=[{'id':e['id'],'previous_filename':e.get('previous_filename'),'previous_name_in_manifest':e.get('previous_filename') in names,'desired_filename_in_manifest':e.get('filename') in names,'desired_translation':e['translation'],'previous_translation':e['previous_translation']} for e in revisions]
    pending=[{'id':e['id'],'desired':e['desired_translation'],'current':e['previous_translation']} for e in revision_rows if e['previous_name_in_manifest']]
    assert pending == log['pending_image_translations']
    books=read(paths['picture_book']); titles=read(paths['title_labels'])
    result={'baseline':'r327', 'scope':'构建输入与构建报告关联；不是图片像素语义、游戏显示坐标或完整图片资源盘点', 'input_hashes':hashes,'index_assets_digest':digest,'counts':{'manifest_entries':len(rows),'target_textures':len(textures),'target_slots':len({e['slot'] for e in rows}),'build_changed_slots_including_mirror':build_report['slot_count'],'banner_labels':len(read(paths['banners'])),'picture_book_names':sum(map(len,books.values())),'picture_book_labels':len(read(paths['picture_book_labels'])),'help_labels':len(read(paths['help_labels'])),'hud_labels':len(read(paths['hud_labels'])),'title_image_entries':sum(map(len,titles.values())),'status_icons':len(read(paths['status_icons'])),'manifest_status':dict(collections.Counter(str(e['status']) for e in rows)),'missing_source':sum(not e['source'] for e in rows),'missing_translation':sum(not e['translation'] for e in rows)},'build_order':'标签先在原资源上生成黑体图；其后索引图片处理按纹理从日版重建，框内写入索引、框外还原日版；未选目标纹理保留上一阶段结果。镜像槽按构建脚本同步。','palette_evidence':'构建时核验日版纹理和调色板哈希，目标纹理除像素区外字节与原版相同；本清单核对输入及r327构建报告，未重新回读ISO。','revision_rule':'仅以 previous_filename 是否存在于当前 manifest 判定待更新，文件名匹配不能证明图片像素内容。','revision_catalog_sha256':sha('assets/confirmed_textures/revision_catalog.json'),'revisions':revision_rows,'entries':rows,'limitations':['标签和矩形有重叠，不得相加作为文字数量。','条目中的旧状态文本可能滞后，需结合文件名及像素人工判断。','source和translation是元数据，不证明实际图片内容、裁切范围、拼合或画面。','未知资源和未选纹理文字未作全量枚举；运行时显示、边缘及UV待核。']}
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
