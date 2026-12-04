"""Redraw c10 drivable per guideline v1 R1+R2.

Road region  = the existing c10 drivable polygon (already bounded by the left median curb and the
               right road_curb, checked visually on re-extracted frames).
Vehicles     = YOLOv8-seg masks (car, motorcycle, bus, truck, bicycle, person), dilated 3 px.
drivable     = road region minus vehicles. Interior holes are opened with a 1 px slit to the top
               boundary so each frame stays ONE CVAT polygon. occluded=0 everywhere (R1).

usage: python redraw_c10_drivable.py <in_xml> <frames_dir> <out_xml>
"""
import sys, re, os
import xml.etree.ElementTree as ET
import numpy as np, cv2
from ultralytics import YOLO

in_xml, fdir, out_xml = sys.argv[1:4]
W, H = 1280, 720
VEH = {0, 1, 2, 3, 5, 7}  # person, bicycle, car, motorcycle, bus, truck

text = open(in_xml, encoding="utf-8").read()
root = ET.fromstring(text.encode("utf-8"))
drv = [t for t in root.iter("track") if t.get("label") == "drivable"][0]
road_pts = {int(p.get("frame")): np.array([[float(v) for v in s.split(",")] for s in p.get("points").split(";")])
            for p in drv.findall("polygon")}

model = YOLO("yolov8x-seg.pt")
new_pts, stats = {}, []
for f in range(20):
    img = cv2.imread(os.path.join(fdir, f"vtv24_c10_{f+1:03d}.jpg"))
    road = np.zeros((H, W), np.uint8)
    cv2.fillPoly(road, [np.round(road_pts[f]).astype(np.int32)], 255)
    veh = np.zeros((H, W), np.uint8)
    r = model.predict(img, conf=0.25, imgsz=1280, verbose=False, retina_masks=True)[0]
    n = 0
    if r.masks is not None:
        for m, c in zip(r.masks.data.cpu().numpy(), r.boxes.cls.cpu().numpy().astype(int)):
            if c in VEH:
                mm = (cv2.resize(m, (W, H)) > 0.5).astype(np.uint8) * 255
                if cv2.countNonZero(cv2.bitwise_and(mm, road)) > 30:
                    veh |= mm; n += 1
    veh = cv2.dilate(veh, np.ones((7, 7), np.uint8))
    mask = cv2.bitwise_and(road, cv2.bitwise_not(veh))
    # open interior holes with a vertical slit up to the top boundary
    cnts, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    if hier is not None:
        for i, h in enumerate(hier[0]):
            if h[3] != -1:  # hole
                hc = cnts[i][:, 0, :]
                top = hc[hc[:, 1].argmin()]
                cv2.line(mask, (int(top[0]), int(top[1])), (int(top[0]), 0), 0, 1)
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    big = max(cnts, key=cv2.contourArea)
    poly = cv2.approxPolyDP(big, 1.5, True)[:, 0, :].astype(float)
    # densify every edge to ~12 px steps: geometry unchanged, but vertices are spread evenly along the
    # outline so check_tracks' vertex-mean centroid (QCV-23) follows the real shape, not the vertex count
    dense = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        k = max(1, int(np.ceil(np.linalg.norm(b - a) / 12.0)))
        dense.extend(a + (b - a) * t / k for t in range(k))
    poly = np.array(dense)
    new_pts[f] = poly
    stats.append((f, n, len(poly), cv2.contourArea(big), cv2.countNonZero(road)))
    print(f"f{f:02d}: vehicles_on_road={n} vertices={len(poly)} area={cv2.contourArea(big):.0f} (road {cv2.countNonZero(road)})")

def pts_str(p):
    return ";".join(f"{x:.2f},{y:.2f}" for x, y in p)

# rewrite only the drivable track: every frame becomes a keyframe, occluded=0
m = re.search(r'(<track [^>]*label="drivable"[^>]*>)(.*?)(</track>)', text, flags=re.S)
indent = re.search(r'\n(\s*)<polygon', m.group(2)).group(1)
body = "".join(
    f'\n{indent}<polygon frame="{f}" keyframe="1" outside="0" occluded="0" points="{pts_str(new_pts[f])}" z_order="0">\n{indent}</polygon>'
    for f in range(20))
tail = re.search(r'\n\s*$', m.group(2))
text = text[:m.start(2)] + body + (tail.group(0) if tail else "\n  ") + text[m.end(2):]
open(out_xml, "w", encoding="utf-8", newline="").write(text)
print("written", out_xml)
