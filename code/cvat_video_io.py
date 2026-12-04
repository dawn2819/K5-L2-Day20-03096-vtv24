"""Đọc và ghi file XML định dạng `CVAT for video 1.1` (thuần Python stdlib).

Hỗ trợ:
  - <track id="..." label="..." source="..."> chứa <box>, <polyline>, <polygon>
  - Tự động bỏ qua shape có outside="1" khi trích xuất frame hiển thị
  - Tùy chọn nội suy tuyến tính giữa các keyframe (để đọc được cả file pre-label thưa keyframe
    lẫn file CVAT export đầy đủ mọi frame).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape, quoteattr


Point = Tuple[float, float]


@dataclass
class FrameShape:
    frame: int
    shape_type: str  # "box" | "polyline" | "polygon"
    outside: bool = False
    occluded: bool = False
    keyframe: bool = True
    box: Optional[Tuple[float, float, float, float]] = None  # (xtl, ytl, xbr, ybr)
    points: Optional[List[Point]] = None
    attrs: Dict[str, str] = field(default_factory=dict)
    z_order: int = 0


@dataclass
class Track:
    track_id: int
    label: str
    source: str = "manual"
    shapes: Dict[int, FrameShape] = field(default_factory=dict)  # frame -> FrameShape

    def visible_frames(self) -> List[int]:
        return sorted(f for f, s in self.shapes.items() if not s.outside)

    def all_frames(self) -> List[int]:
        return sorted(self.shapes.keys())


def parse_points(s: str) -> List[Point]:
    pts: List[Point] = []
    for pair in s.strip().split(";"):
        pair = pair.strip()
        if not pair:
            continue
        xs, ys = pair.split(",", 1)
        pts.append((float(xs), float(ys)))
    return pts


def format_points(pts: List[Point]) -> str:
    return ";".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def _lerp_box(
    b1: Tuple[float, float, float, float],
    b2: Tuple[float, float, float, float],
    t: float,
) -> Tuple[float, float, float, float]:
    return tuple(b1[i] + (b2[i] - b1[i]) * t for i in range(4))  # type: ignore[return-value]


def _lerp_points(p1: List[Point], p2: List[Point], t: float) -> List[Point]:
    if len(p1) == len(p2):
        return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(p1, p2)]
    # Nếu số đỉnh khác nhau, giữ gần nhất theo t
    return list(p1 if t < 0.5 else p2)


def expand_track_interpolation(track: Track, num_frames: int = 20) -> Track:
    """Mở rộng các frame ở giữa hai keyframe nếu file XML chỉ lưu keyframe thưa."""
    frames = track.all_frames()
    if not frames:
        return track
    expanded = Track(track_id=track.track_id, label=track.label, source=track.source)
    for idx, f0 in enumerate(frames):
        s0 = track.shapes[f0]
        expanded.shapes[f0] = s0
        if s0.outside:
            continue
        if idx + 1 < len(frames):
            f1 = frames[idx + 1]
            s1 = track.shapes[f1]
            if f1 - f0 <= 1:
                continue
            for f in range(f0 + 1, f1):
                if s1.outside:
                    # Vẫn giữ vị trí s0 đến trước frame outside
                    expanded.shapes[f] = FrameShape(
                        frame=f,
                        shape_type=s0.shape_type,
                        outside=False,
                        occluded=s0.occluded,
                        keyframe=False,
                        box=s0.box,
                        points=list(s0.points) if s0.points is not None else None,
                        attrs=dict(s0.attrs),
                        z_order=s0.z_order,
                    )
                else:
                    t = (f - f0) / float(f1 - f0)
                    expanded.shapes[f] = FrameShape(
                        frame=f,
                        shape_type=s0.shape_type,
                        outside=False,
                        occluded=s0.occluded,
                        keyframe=False,
                        box=_lerp_box(s0.box, s1.box, t) if (s0.box and s1.box) else s0.box,
                        points=_lerp_points(s0.points, s1.points, t) if (s0.points and s1.points) else s0.points,
                        attrs=dict(s0.attrs),
                        z_order=s0.z_order,
                    )
        else:
            # Keyframe cuối cùng không có outside=1 -> CVAT giữ đến hết clip
            for f in range(f0 + 1, num_frames):
                expanded.shapes[f] = FrameShape(
                    frame=f,
                    shape_type=s0.shape_type,
                    outside=False,
                    occluded=s0.occluded,
                    keyframe=False,
                    box=s0.box,
                    points=list(s0.points) if s0.points is not None else None,
                    attrs=dict(s0.attrs),
                    z_order=s0.z_order,
                )
    return expanded


def load_cvat_video_xml(path: Path, interpolate: bool = True, default_num_frames: int = 20) -> Tuple[List[Track], int]:
    """Đọc file XML CVAT for video 1.1 -> (danh sách Track, số frame của task)."""
    tree = ET.parse(path)
    root = tree.getroot()

    num_frames = default_num_frames
    size_el = root.find("./meta/task/size")
    if size_el is not None and size_el.text and size_el.text.strip().isdigit():
        num_frames = int(size_el.text.strip())

    tracks: List[Track] = []
    for tr_el in root.findall("track"):
        tid = int(tr_el.attrib["id"])
        label = tr_el.attrib["label"]
        source = tr_el.attrib.get("source", "manual")
        tr = Track(track_id=tid, label=label, source=source)

        for child in tr_el:
            tag = child.tag.lower()
            if tag not in ("box", "polyline", "polygon"):
                continue
            frame = int(child.attrib["frame"])
            outside = child.attrib.get("outside", "0") == "1"
            occluded = child.attrib.get("occluded", "0") == "1"
            keyframe = child.attrib.get("keyframe", "1") == "1"
            z_order = int(child.attrib.get("z_order", "0"))
            attrs = {
                a.attrib["name"]: (a.text or "").strip()
                for a in child.findall("attribute")
                if "name" in a.attrib
            }
            box = None
            pts = None
            if tag == "box":
                box = (
                    float(child.attrib["xtl"]),
                    float(child.attrib["ytl"]),
                    float(child.attrib["xbr"]),
                    float(child.attrib["ybr"]),
                )
            else:
                pts = parse_points(child.attrib["points"])
            tr.shapes[frame] = FrameShape(
                frame=frame,
                shape_type=tag,
                outside=outside,
                occluded=occluded,
                keyframe=keyframe,
                box=box,
                points=pts,
                attrs=attrs,
                z_order=z_order,
            )

        if interpolate:
            tr = expand_track_interpolation(tr, num_frames=num_frames)
        tracks.append(tr)

    return tracks, num_frames


def write_cvat_video_xml(
    tracks: List[Track],
    out_path: Path,
    num_frames: int = 20,
    width: int = 1280,
    height: int = 720,
    task_name: str = "",
) -> None:
    """Ghi danh sách Track ra file XML chuẩn `CVAT for video 1.1` (sẵn sàng upload CVAT)."""
    lines: List[str] = [
        '<?xml version="1.0" encoding="utf-8"?>',
        "<annotations>",
        "  <version>1.1</version>",
        "  <meta>",
        "    <task>",
        f"      <name>{escape(task_name)}</name>",
        f"      <size>{num_frames}</size>",
        "      <mode>interpolation</mode>",
        "      <overlap>0</overlap>",
        "      <original_size>",
        f"        <width>{width}</width>",
        f"        <height>{height}</height>",
        "      </original_size>",
        "    </task>",
        "  </meta>",
    ]

    for tr in tracks:
        frames = tr.all_frames()
        if not frames:
            continue
        lines.append(
            f'  <track id="{tr.track_id}" label={quoteattr(tr.label)} source={quoteattr(tr.source)}>'
        )
        for f in frames:
            sh = tr.shapes[f]
            out_flag = "1" if sh.outside else "0"
            occ_flag = "1" if sh.occluded else "0"
            kf_flag = "1" if sh.keyframe else "0"
            attr_xml = "".join(
                f'<attribute name={quoteattr(k)}>{escape(v)}</attribute>'
                for k, v in sh.attrs.items()
            )
            if sh.shape_type == "box" and sh.box is not None:
                x1, y1, x2, y2 = sh.box
                geom = f'xtl="{x1:.2f}" ytl="{y1:.2f}" xbr="{x2:.2f}" ybr="{y2:.2f}"'
                tag = "box"
            elif sh.shape_type in ("polyline", "polygon") and sh.points is not None:
                geom = f'points="{format_points(sh.points)}"'
                tag = sh.shape_type
            else:
                continue

            if attr_xml:
                lines.append(
                    f'    <{tag} frame="{sh.frame}" outside="{out_flag}" occluded="{occ_flag}" '
                    f'keyframe="{kf_flag}" {geom} z_order="{sh.z_order}">{attr_xml}</{tag}>'
                )
            else:
                lines.append(
                    f'    <{tag} frame="{sh.frame}" outside="{out_flag}" occluded="{occ_flag}" '
                    f'keyframe="{kf_flag}" {geom} z_order="{sh.z_order}"/>'
                )
        lines.append("  </track>")

    lines.append("</annotations>")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
