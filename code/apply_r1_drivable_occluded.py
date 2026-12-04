"""Apply rule R1 (guideline v1): drivable polygons never carry occluded=1.
Usage: python apply_r1.py <in.xml> <out.xml>
Text-level edit so the CVAT for video 1.1 layout is preserved byte-for-byte elsewhere."""
import re, sys

src, dst = sys.argv[1], sys.argv[2]
text = open(src, encoding="utf-8").read()
changed = 0

def fix(m):
    global changed
    block = m.group(0)
    n = block.count('occluded="1"')
    changed += n
    return block.replace('occluded="1"', 'occluded="0"')

text = re.sub(r'<track [^>]*label="drivable"[^>]*>.*?</track>', fix, text, flags=re.S)
open(dst, "w", encoding="utf-8", newline="").write(text)
print(f"{src} -> {dst}: drivable occluded 1->0 on {changed} shape(s)")
