#!/usr/bin/env python3
"""Generate smaller responsive WebP covers, without modifying original editorial art."""
from pathlib import Path
import hashlib, json, shutil, re
import yaml
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/generated/home-covers'
DATA = ROOT / '_data/home_covers.json'
if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir(parents=True)
covers = set()
for post in sorted((ROOT / '_posts').rglob('*')):
    if not post.is_file() or post.suffix.lower() not in {'.md', '.markdown', '.html'}:
        continue
    text = post.read_text(encoding='utf-8-sig')
    if not text.startswith('---\n'):
        continue
    match = re.match(r'\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)', text, re.S)
    if not match:
        raise ValueError(f'Missing complete front matter: {post}')
    fields = yaml.safe_load(match[1])
    if not isinstance(fields, dict) or fields.get('editorial_status') != 'pubblicato' or fields.get('reviewed') is not True:
        continue
    path = fields.get('cover_image') or fields.get('image')
    if isinstance(path, str) and path.startswith('/assets/'):
        covers.add(path)
result = {}
for path in sorted(covers):
    src = ROOT / path.lstrip('/')
    if not src.is_file() or not src.resolve().is_relative_to(ROOT / 'assets'):
        continue
    if src.suffix.lower() not in {'.jpg','.jpeg','.png','.webp'} or src.stat().st_size < 80_000:
        continue
    digest = hashlib.sha256(src.read_bytes()).hexdigest()[:20]
    with Image.open(src) as raw:
        if getattr(raw, 'is_animated', False):
            continue
        im = ImageOps.exif_transpose(raw)
        im = im.convert('RGBA' if 'A' in im.getbands() or 'transparency' in im.info else 'RGB')
        variants = []
        for width in (480,768,1024,1440):
            if width >= im.width:
                continue
            resized = im.resize((width, max(1, round(im.height * width / im.width))), Image.Resampling.LANCZOS)
            dest = OUT / f'{digest}-{width}.webp'
            resized.save(dest, format='WEBP', quality=82, method=6)
            if dest.stat().st_size >= src.stat().st_size:
                dest.unlink()
                continue
            variants.append({'path':'/'+dest.relative_to(ROOT).as_posix(),'width':width})
        if variants:
            variants.append({'path':path,'width':im.width})
            result[path] = variants
DATA.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
print(json.dumps({'cover_sources':len(covers),'responsive_sources':len(result),'generated_variants':sum(len(v)-1 for v in result.values())}))
