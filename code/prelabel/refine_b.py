"""Build refined, QC-verified CVAT for video 1.1 annotations for Person B."""

from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import cv2
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from refine_c import fmt_pts, interp_seq  # noqa: E402

B_CLIP_SPECS: dict[str, dict] = {
    "c01": {
        "task_name": "teamA_c01_ann2",
        "out_rel": "cvat_export/v0/teamA_c01_ann2.xml",
        "tracks": [
            {
                "label": "drivable",
                "shape": "polygon",
                "attrs": {},
                "keyframes": {
                    0: [(110, 719), (210, 632), (325, 582), (435, 540), (615, 535), (820, 535), (1040, 585), (1260, 660), (1279, 719), (650, 719)],
                    4: [(100, 719), (200, 632), (320, 582), (435, 540), (615, 535), (820, 535), (1045, 585), (1260, 660), (1279, 719), (650, 719)],
                    9: [(95, 719), (195, 630), (315, 580), (435, 538), (615, 535), (825, 535), (1045, 585), (1260, 655), (1279, 719), (650, 719)],
                    14: [(85, 719), (190, 628), (312, 578), (435, 538), (615, 534), (825, 534), (1050, 585), (1260, 650), (1279, 719), (650, 719)],
                    19: [(75, 719), (185, 625), (308, 575), (435, 536), (615, 532), (825, 532), (1055, 585), (1260, 645), (1279, 719), (650, 719)],
                },
                "occluded_frames": set(range(0, 20)),  # Partially occluded by silver KIA & adjacent cars/scooters
            },
            {
                "label": "road_curb",
                "shape": "polyline",
                "attrs": {},
                "keyframes": {
                    0: [(95, 686), (208, 634), (322, 582), (432, 540)],
                    4: [(88, 686), (204, 632), (318, 580), (432, 538)],
                    9: [(80, 686), (198, 630), (314, 578), (432, 536)],
                    14: [(70, 686), (192, 628), (310, 576), (432, 535)],
                    19: [(60, 686), (186, 625), (306, 574), (432, 534)],
                },
                "occluded_frames": set(range(0, 14)),  # Left scooter covers curb segments f00..f13
            },
            {
                "label": "lane",
                "shape": "polyline",
                "attrs": {"type": "dut", "color": "trang"},
                "keyframes": {
                    0: [(950, 719), (878, 658), (808, 598), (738, 540)],
                    4: [(944, 719), (872, 656), (802, 595), (734, 536)],
                    9: [(918, 715), (855, 655), (792, 595), (728, 535)],
                    14: [(886, 719), (832, 656), (778, 594), (722, 534)],
                    19: [(866, 719), (816, 656), (766, 594), (716, 534)],
                },
                "occluded_frames": set(range(9, 20)),  # Champagne sedan overlaps lane f09..f19
            },
            {
                "label": "traffic_light",
                "shape": "rectangle",
                "attrs": {"color": "xanh"},
                "keyframes": {
                    0: (882, 358, 901, 405),
                    4: (890, 355, 910, 404),
                    9: (901, 345, 922, 398),
                    14: (926, 333, 950, 390),
                    19: (961, 320, 987, 381),
                },
            },
            {
                "label": "traffic_light",
                "shape": "rectangle",
                "attrs": {"color": "xanh"},
                "keyframes": {
                    0: (948, 428, 958, 444),
                    4: (952, 426, 962, 442),
                    9: (956, 423, 966, 440),
                    11: (959, 422, 969, 439),
                },
                "occluded_frames": {4, 5, 6},
                "end_outside": 12,  # Hidden >5 frames behind dark sedan roof f12..f19
            },
            {
                "label": "traffic_sign",
                "shape": "rectangle",
                "attrs": {"group": "hieu_lenh"},
                "keyframes": {
                    0: (500, 359, 528, 389),
                    4: (498, 356, 526, 387),
                    9: (490, 347, 521, 380),
                    14: (479, 335, 513, 369),
                    19: (466, 319, 502, 355),
                },
            },
            {
                "label": "traffic_sign",
                "shape": "rectangle",
                "attrs": {"group": "cam"},
                "keyframes": {
                    9: (534, 414, 550, 428),
                    14: (532, 411, 549, 427),
                    19: (528, 405, 548, 425),
                },
                "occluded_frames": {9, 10},  # Partially behind KIA roof at f09..f10
            },
            {
                "label": "traffic_sign",
                "shape": "rectangle",
                "attrs": {"group": "hieu_lenh"},
                "keyframes": {
                    7: (32, 390, 62, 422),
                    9: (16, 385, 48, 417),
                    12: (0, 378, 22, 412),
                },
                "end_outside": 13,  # Blue circular sign on left side street exits left at f13
            },
            {
                "label": "traffic_sign",
                "shape": "rectangle",
                "attrs": {"group": "hieu_lenh"},
                "keyframes": {
                    0: (228, 432, 243, 450),
                    4: (226, 430, 241, 449),
                },
                "end_outside": 5,  # Left one-way arrow occluded >5 frames by rider f05..f11
            },
            {
                "label": "traffic_sign",
                "shape": "rectangle",
                "attrs": {"group": "hieu_lenh"},
                "keyframes": {
                    12: (206, 425, 222, 444),
                    14: (203, 422, 220, 441),
                    19: (196, 416, 214, 436),
                },
                "occluded_frames": {17, 18, 19},  # Re-acquired left one-way arrow after rider clears, occluded f17..19
            },
        ],
    },
    "c02": {
        "task_name": "teamA_c02_ann2",
        "out_rel": "cvat_export/v0/teamA_c02_ann2.xml",
        "tracks": [
            {
                "label": "drivable",
                "shape": "polygon",
                "attrs": {},
                "keyframes": {
                    0: [(18, 719), (200, 594), (370, 550), (508, 514), (705, 514), (805, 558), (940, 626), (1120, 719)],
                    4: [(10, 719), (200, 592), (370, 550), (510, 514), (705, 514), (800, 560), (925, 628), (1095, 719)],
                    9: [(0, 719), (202, 592), (372, 550), (512, 515), (705, 515), (792, 562), (905, 630), (1060, 719)],
                    14: [(0, 719), (205, 594), (374, 552), (514, 516), (700, 516), (788, 564), (890, 632), (1040, 719)],
                    19: [(0, 719), (208, 596), (376, 554), (516, 518), (695, 518), (782, 566), (875, 634), (1025, 719)],
                },
                "occluded_frames": set(range(0, 20)),  # Center motorbike rides over middle of drivable polygon
            },
            {
                "label": "lane",
                "shape": "polyline",
                "attrs": {"type": "dut", "color": "trang"},
                "keyframes": {
                    0: [(478, 695), (518, 620), (550, 562), (576, 516)],
                    4: [(474, 695), (516, 620), (550, 562), (578, 516)],
                    9: [(470, 695), (514, 620), (550, 562), (580, 516)],
                    14: [(474, 695), (516, 620), (550, 562), (578, 516)],
                    19: [(478, 695), (518, 620), (552, 562), (578, 516)],
                },
            },
            {
                "label": "road_curb",
                "shape": "polyline",
                "attrs": {},
                "keyframes": {
                    0: [(0, 650), (205, 594), (370, 550), (508, 514)],
                    4: [(0, 648), (205, 592), (370, 550), (510, 514)],
                    9: [(0, 646), (205, 592), (372, 550), (512, 515)],
                    14: [(0, 650), (208, 594), (374, 552), (514, 516)],
                    19: [(0, 654), (210, 596), (376, 554), (516, 518)],
                },
                "occluded_frames": {0, 1, 2, 13, 14, 15, 16, 17, 18, 19},
            },
            {
                "label": "road_curb",
                "shape": "polyline",
                "attrs": {},
                "keyframes": {
                    0: [(1279, 712), (1055, 634), (860, 568), (735, 520)],
                    4: [(1279, 714), (1050, 638), (855, 570), (732, 520)],
                    9: [(1279, 716), (1045, 642), (850, 574), (728, 520)],
                    14: [(1279, 718), (1040, 644), (845, 575), (724, 521)],
                    19: [(1279, 719), (1035, 646), (840, 576), (720, 522)],
                },
                "occluded_frames": {0, 1, 2, 3, 4, 5, 6, 16, 17, 18, 19},
            },
        ],
    },
    "c05": {
        "task_name": "teamA_c05",
        "out_rel": "cvat_export/v0/teamA_c05_ann2.xml",
        "tracks": [
            {
                "label": "drivable",
                "shape": "polygon",
                "attrs": {},
                "keyframes": {
                    0: [(0, 518), (220, 505), (465, 492), (690, 492), (915, 494), (1120, 555), (1279, 615), (1279, 719), (0, 719)],
                    4: [(0, 518), (220, 505), (465, 492), (690, 492), (915, 496), (1135, 560), (1279, 620), (1279, 719), (0, 719)],
                    9: [(0, 518), (220, 505), (465, 492), (690, 492), (920, 496), (1150, 565), (1279, 625), (1279, 719), (0, 719)],
                    14: [(0, 520), (220, 505), (465, 492), (690, 492), (925, 496), (1160, 568), (1279, 630), (1279, 719), (0, 719)],
                    19: [(0, 522), (220, 505), (465, 492), (690, 492), (930, 498), (1175, 572), (1279, 635), (1279, 719), (0, 719)],
                },
                "occluded_frames": set(range(0, 20)),  # Moving/parked vehicles cover outer strips
            },
            {
                "label": "road_curb",
                "shape": "polyline",
                "attrs": {},
                "keyframes": {
                    0: [(0, 516), (175, 508), (335, 498), (470, 490)],
                    4: [(0, 516), (175, 508), (335, 498), (470, 490)],
                    9: [(0, 516), (175, 508), (335, 498), (470, 490)],
                    14: [(0, 518), (175, 508), (335, 498), (470, 490)],
                    19: [(0, 520), (175, 508), (335, 498), (470, 490)],
                },
                "occluded_frames": set(range(0, 20)),  # Cars along left curb
            },
            {
                "label": "road_curb",
                "shape": "polyline",
                "attrs": {},
                "keyframes": {
                    0: [(1279, 616), (1120, 558), (995, 516), (910, 494)],
                    4: [(1279, 620), (1130, 562), (1000, 518), (915, 495)],
                    9: [(1279, 625), (1145, 566), (1010, 520), (920, 496)],
                    14: [(1279, 630), (1160, 570), (1018, 522), (925, 497)],
                    19: [(1279, 635), (1175, 574), (1028, 524), (930, 498)],
                },
                "occluded_frames": set(range(0, 18)),  # Blue truck, teal EV, blue KIA overlap right curb
            },
            {
                "label": "lane",
                "shape": "polyline",
                "attrs": {"type": "dut", "color": "trang"},
                "keyframes": {
                    0: [(305, 719), (400, 640), (485, 565), (555, 515)],
                    4: [(285, 719), (385, 640), (475, 565), (550, 515)],
                    9: [(260, 719), (365, 640), (462, 565), (542, 515)],
                    11: [(250, 719), (355, 640), (456, 565), (538, 515)],
                },
                "end_outside": 12,  # Transitions into crosswalk zone from f12
            },
            {
                "label": "lane",
                "shape": "polyline",
                "attrs": {"type": "dut", "color": "trang"},
                "keyframes": {
                    0: [(865, 719), (820, 640), (778, 565), (742, 515)],
                    4: [(875, 719), (828, 640), (782, 565), (744, 515)],
                    9: [(888, 719), (836, 640), (788, 565), (746, 515)],
                    11: [(894, 719), (840, 640), (790, 565), (747, 515)],
                },
                "end_outside": 12,
            },
            {
                "label": "crosswalk",
                "shape": "polygon",
                "attrs": {},
                "keyframes": {
                    8: [(325, 548), (945, 548), (978, 526), (355, 526)],
                    11: [(210, 588), (1055, 588), (1035, 546), (265, 546)],
                    14: [(40, 648), (1185, 648), (1110, 572), (165, 572)],
                    17: [(0, 719), (1279, 719), (1220, 665), (20, 665)],
                },
                "end_outside": 18,  # Crosswalk exits below bottom edge at f18
            },
            {
                "label": "traffic_sign",
                "shape": "rectangle",
                "attrs": {"group": "chi_dan"},
                "keyframes": {
                    0: (866, 447, 876, 459),
                    4: (860, 446, 871, 459),
                    9: (850, 445, 863, 460),
                    14: (842, 444, 856, 461),
                    19: (834, 444, 851, 463),
                },
            },
            {
                "label": "traffic_sign",
                "shape": "rectangle",
                "attrs": {"group": "cam"},
                "keyframes": {
                    0: (876, 442, 891, 458),
                    4: (873, 440, 889, 458),
                    9: (868, 437, 887, 458),
                    14: (864, 434, 886, 458),
                    19: (861, 431, 887, 458),
                },
            },
        ],
    },
    "c06": {
        "task_name": "teamA_c06",
        "out_rel": "cvat_export/v0/teamA_c06_ann2.xml",
        "tracks": [
            {
                "label": "drivable",
                "shape": "polygon",
                "attrs": {},
                "keyframes": {
                    0: [(0, 608), (190, 560), (355, 520), (475, 494), (720, 494), (1020, 498), (1279, 535), (1279, 719), (0, 719)],
                    4: [(0, 604), (185, 558), (350, 518), (475, 494), (720, 494), (1020, 498), (1279, 535), (1279, 719), (0, 719)],
                    9: [(0, 598), (180, 555), (345, 516), (475, 494), (720, 494), (1020, 498), (1279, 535), (1279, 719), (0, 719)],
                    14: [(0, 592), (175, 552), (340, 514), (475, 494), (720, 494), (1020, 498), (1279, 535), (1279, 719), (0, 719)],
                    19: [(0, 586), (170, 548), (335, 512), (475, 494), (720, 494), (1020, 498), (1279, 535), (1279, 719), (0, 719)],
                },
                "occluded_frames": set(range(0, 20)),  # Trucks, cars, motorbikes occupy lanes
            },
            {
                "label": "road_curb",
                "shape": "polyline",
                "attrs": {},
                "keyframes": {
                    0: [(0, 608), (170, 564), (320, 526), (445, 496)],
                    4: [(0, 604), (165, 562), (315, 524), (440, 496)],
                    9: [(0, 598), (160, 558), (308, 522), (435, 495)],
                    14: [(0, 592), (155, 554), (302, 518), (430, 494)],
                    19: [(0, 586), (150, 550), (296, 515), (425, 494)],
                },
                "occluded_frames": {15, 16, 17, 18, 19},  # Box truck overlaps far left curb end
            },
            {
                "label": "lane",
                "shape": "polyline",
                "attrs": {"type": "dut", "color": "trang"},
                "keyframes": {
                    0: [(340, 719), (412, 645), (480, 575), (538, 522)],
                    4: [(340, 719), (410, 645), (478, 575), (535, 522)],
                    9: [(342, 719), (408, 645), (474, 575), (530, 522)],
                    14: [(350, 719), (412, 645), (472, 575), (525, 522)],
                    19: [(360, 719), (416, 645), (470, 575), (520, 522)],
                },
                "occluded_frames": {14, 15, 16, 17, 18, 19},  # Box truck overlaps far section
            },
            {
                "label": "lane",
                "shape": "polyline",
                "attrs": {"type": "dut", "color": "trang"},
                "keyframes": {
                    0: [(865, 719), (815, 645), (768, 575), (728, 522)],
                    4: [(855, 719), (808, 645), (762, 575), (724, 522)],
                    9: [(842, 719), (798, 645), (756, 575), (720, 522)],
                    14: [(828, 719), (788, 645), (750, 575), (716, 522)],
                    19: [(815, 719), (778, 645), (742, 575), (712, 522)],
                },
                "occluded_frames": {5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16},  # Rider & cars overlap line
            },
            {
                "label": "traffic_sign",
                "shape": "rectangle",
                "attrs": {"group": "cam"},
                "keyframes": {
                    0: (260, 353, 314, 409),
                    2: (200, 331, 258, 391),
                    4: (109, 300, 180, 368),
                    5: (57, 283, 138, 357),
                    6: (0, 261, 82, 344),
                    7: (0, 248, 16, 326),
                },
                "end_outside": 8,  # Left prohibitory sign exits left edge at f08
            },
            {
                "label": "traffic_sign",
                "shape": "rectangle",
                "attrs": {"group": "cam"},
                "keyframes": {
                    0: (702, 376, 715, 389),
                    4: (709, 369, 721, 382),
                    9: (715, 360, 728, 374),
                    14: (721, 353, 735, 367),
                    19: (727, 344, 742, 360),
                },
            },
            {
                "label": "traffic_sign",
                "shape": "rectangle",
                "attrs": {"group": "cam"},
                "keyframes": {
                    0: (573, 457, 584, 468),
                    4: (569, 455, 580, 466),
                    9: (564, 452, 576, 464),
                    14: (560, 446, 572, 458),
                    19: (556, 442, 568, 455),
                },
                "occluded_frames": {0, 1, 2},
            },
            {
                "label": "traffic_sign",
                "shape": "rectangle",
                "attrs": {"group": "chi_dan"},
                "keyframes": {
                    0: (1066, 443, 1110, 475),
                    4: (1112, 439, 1162, 473),
                    9: (1184, 430, 1244, 468),
                    11: (1222, 424, 1278, 465),
                    12: (1254, 421, 1279, 463),
                },
                "end_outside": 13,  # Blue directional sign exits right edge at f13
            },
            {
                "label": "traffic_light",
                "shape": "rectangle",
                "attrs": {"color": "xanh"},
                "keyframes": {
                    0: (1013, 378, 1026, 405),
                    4: (1040, 372, 1055, 402),
                    9: (1080, 364, 1098, 398),
                    14: (1128, 354, 1149, 392),
                    19: (1174, 344, 1196, 386),
                },
            },
            {
                "label": "traffic_light",
                "shape": "rectangle",
                "attrs": {"color": "tat"},
                "keyframes": {
                    0: (977, 383, 989, 407),
                    4: (1000, 378, 1014, 404),
                    9: (1032, 371, 1048, 400),
                    14: (1070, 363, 1088, 395),
                    19: (1108, 354, 1126, 389),
                },
            },
            {
                "label": "traffic_light",
                "shape": "rectangle",
                "attrs": {"color": "do"},
                "keyframes": {
                    0: (616, 421, 622, 435),
                    4: (614, 419, 621, 434),
                    9: (612, 417, 619, 432),
                    14: (610, 412, 617, 428),
                    19: (607, 408, 615, 424),
                },
            },
            {
                "label": "traffic_light",
                "shape": "rectangle",
                "attrs": {"color": "do"},
                "keyframes": {
                    0: (648, 422, 654, 436),
                    4: (648, 420, 654, 434),
                    9: (647, 417, 653, 432),
                    14: (646, 412, 653, 428),
                    19: (645, 408, 653, 425),
                },
            },
            {
                "label": "traffic_light",
                "shape": "rectangle",
                "attrs": {"color": "do"},
                "keyframes": {
                    17: (463, 412, 479, 441),
                    19: (465, 413, 482, 443),
                },
            },
        ],
    },
    "c03": {
        "task_name": "teamA_c03_edited_b",
        "out_rel": "cvat_export/prelabel/teamA_c03_edited_b.xml",
        "tracks": [
            {
                # Matches c03 prelabel track #0 (edited: fill holes around 3 waiting scooters)
                "id": 0,
                "label": "drivable",
                "shape": "polygon",
                "attrs": {},
                "keyframes": {
                    0: [(0, 544), (0, 719), (1279, 719), (1279, 558), (1055, 514), (820, 496), (480, 494), (210, 512)],
                    4: [(0, 544), (0, 719), (1279, 719), (1279, 558), (1055, 512), (820, 496), (480, 494), (210, 512)],
                    9: [(0, 544), (0, 719), (1279, 719), (1279, 554), (1065, 510), (820, 494), (480, 492), (200, 512)],
                    14: [(0, 544), (0, 719), (1279, 719), (1279, 550), (1080, 508), (820, 492), (480, 492), (185, 514)],
                    19: [(0, 544), (0, 719), (1279, 719), (1279, 546), (1105, 506), (820, 492), (480, 492), (175, 516)],
                },
                "occluded_frames": set(range(0, 20)),
            },
            {
                # Matches c03 prelabel track #1 (edited: extend full f00..f19 along right curb bottom->top)
                "id": 1,
                "label": "road_curb",
                "shape": "polyline",
                "attrs": {},
                "keyframes": {
                    0: [(1279, 554), (1120, 526), (1012, 505), (978, 492)],
                    4: [(1279, 552), (1125, 524), (1022, 504), (990, 490)],
                    9: [(1279, 548), (1138, 520), (1038, 500), (1008, 488)],
                    14: [(1279, 544), (1158, 516), (1062, 498), (1030, 486)],
                    19: [(1279, 540), (1182, 512), (1090, 495), (1055, 485)],
                },
                "occluded_frames": set(range(0, 20)),
            },
            {
                # Matches c03 prelabel track #2 (accepted: far left red traffic_light, exact keyframes)
                "id": 2,
                "label": "traffic_light",
                "shape": "rectangle",
                "attrs": {"color": "do"},
                "keyframes": {
                    0: (617.99, 410.37, 624.03, 422.64),
                    4: (617.60, 403.69, 624.39, 420.51),
                    8: (616.77, 403.26, 623.08, 417.98),
                    12: (613.95, 403.55, 621.17, 419.85),
                    16: (613.05, 401.38, 619.60, 418.15),
                    19: (613.07, 399.31, 619.64, 416.90),
                },
            },
            {
                # Matches c03 prelabel track #3 (accepted: right overhead red traffic_light, exact keyframes)
                "id": 3,
                "label": "traffic_light",
                "shape": "rectangle",
                "attrs": {"color": "do"},
                "keyframes": {
                    0: (840.38, 314.22, 851.33, 335.48),
                    4: (884.50, 282.21, 900.41, 317.68),
                    8: (949.67, 237.39, 967.83, 282.46),
                    12: (1020.94, 185.67, 1045.19, 243.89),
                    16: (1110.44, 117.90, 1142.32, 191.58),
                    19: (1191.11, 59.52, 1233.08, 144.91),
                },
            },
            {
                # Matches c03 prelabel track #4 (edited: extend uninterrupted f00..f15 -> outside at f16)
                "id": 4,
                "label": "traffic_light",
                "shape": "rectangle",
                "attrs": {"color": "do"},
                "keyframes": {
                    0: (919, 409, 932, 441),
                    4: (980, 392, 996, 428),
                    9: (1088, 368, 1105, 413),
                    14: (1227, 329, 1249, 386),
                    15: (1266, 318, 1279, 380),
                },
                "occluded_frames": {3, 4, 5, 6},
                "end_outside": 16,
            },
            {
                # Missed by prelabel: double yellow center lane (f00..f19)
                "id": 20,
                "label": "lane",
                "shape": "polyline",
                "attrs": {"type": "lien", "color": "vang"},
                "keyframes": {
                    0: [(228, 719), (326, 650), (418, 580), (496, 515)],
                    4: [(222, 719), (314, 650), (402, 580), (478, 515)],
                    9: [(214, 719), (304, 650), (384, 580), (456, 518)],
                    14: [(208, 719), (294, 650), (370, 580), (436, 522)],
                    19: [(202, 719), (284, 650), (356, 580), (418, 525)],
                },
            },
            {
                # Missed by prelabel: right prohibitory sign (Cam re trai, f00..f01 -> outside at f02)
                "id": 21,
                "label": "traffic_sign",
                "shape": "rectangle",
                "attrs": {"group": "cam"},
                "keyframes": {
                    0: (1200, 370, 1239, 409),
                    1: (1248, 364, 1279, 405),
                },
                "end_outside": 2,
            },
            {
                # Kept/cleaned far traffic signs on right (street signs f05..f19)
                "id": 17,
                "label": "traffic_sign",
                "shape": "rectangle",
                "attrs": {"group": "chi_dan"},
                "keyframes": {
                    5: (970, 427, 994, 441),
                    9: (1032, 423, 1058, 438),
                    14: (1108, 418, 1138, 435),
                    19: (1199, 410, 1236, 430),
                },
            },
            {
                "id": 19,
                "label": "traffic_sign",
                "shape": "rectangle",
                "attrs": {"group": "chi_dan"},
                "keyframes": {
                    7: (998, 412, 1013, 425),
                    11: (1058, 406, 1077, 421),
                    15: (1122, 398, 1148, 416),
                    19: (1194, 389, 1224, 411),
                },
            },
        ],
    },
}


def write_clip_xml_b(root_dir: Path, cid: str, spec: dict, preview_dir: Path) -> Path:
    """Interpolate keyframes smoothly, write CVAT video 1.1 XML, and render 5-frame preview."""
    task_name = spec["task_name"]
    xml_root = ET.Element("annotations")
    ET.SubElement(xml_root, "version").text = "1.1"
    meta = ET.SubElement(xml_root, "meta")
    task_el = ET.SubElement(meta, "task")
    ET.SubElement(task_el, "name").text = task_name
    ET.SubElement(task_el, "size").text = "20"
    ET.SubElement(task_el, "mode").text = "interpolation"

    per_frame_draw: dict[int, list] = {i: [] for i in range(20)}

    for idx, tr_spec in enumerate(spec["tracks"]):
        tid = tr_spec.get("id", idx)
        lbl = tr_spec["label"]
        shp = tr_spec["shape"]
        attrs = tr_spec.get("attrs", {})
        occ_set = tr_spec.get("occluded_frames", set())
        seq = interp_seq(tr_spec["keyframes"], is_box=(shp == "rectangle"))
        end_outside = tr_spec.get("end_outside")
        if end_outside is None and seq[-1][0] < 19:
            end_outside = seq[-1][0] + 1

        tr_el = ET.SubElement(xml_root, "track", id=str(tid), label=lbl, source="manual")
        for fidx, is_kf, val in seq:
            occ = "1" if fidx in occ_set else "0"
            if shp == "rectangle":
                el = ET.SubElement(
                    tr_el,
                    "box",
                    frame=str(fidx),
                    keyframe=str(is_kf),
                    outside="0",
                    occluded=occ,
                    xtl=f"{val[0]:.2f}",
                    ytl=f"{val[1]:.2f}",
                    xbr=f"{val[2]:.2f}",
                    ybr=f"{val[3]:.2f}",
                    z_order="0",
                )
            else:
                el = ET.SubElement(
                    tr_el,
                    shp,
                    frame=str(fidx),
                    keyframe=str(is_kf),
                    outside="0",
                    occluded=occ,
                    points=fmt_pts(val),
                    z_order="0",
                )
            for k, v in attrs.items():
                ET.SubElement(el, "attribute", name=k).text = str(v)
            per_frame_draw[fidx].append((tid, lbl, shp, val, attrs, occ))

        if end_outside is not None and end_outside <= 19:
            last_val = seq[-1][2]
            if shp == "rectangle":
                el = ET.SubElement(
                    tr_el,
                    "box",
                    frame=str(end_outside),
                    keyframe="1",
                    outside="1",
                    occluded="0",
                    xtl=f"{last_val[0]:.2f}",
                    ytl=f"{last_val[1]:.2f}",
                    xbr=f"{last_val[2]:.2f}",
                    ybr=f"{last_val[3]:.2f}",
                    z_order="0",
                )
            else:
                el = ET.SubElement(
                    tr_el,
                    shp,
                    frame=str(end_outside),
                    keyframe="1",
                    outside="1",
                    occluded="0",
                    points=fmt_pts(last_val),
                    z_order="0",
                )
            for k, v in attrs.items():
                ET.SubElement(el, "attribute", name=k).text = str(v)

    out_xml = root_dir / spec["out_rel"]
    out_xml.parent.mkdir(parents=True, exist_ok=True)
    ET.indent(xml_root, space="  ")
    ET.ElementTree(xml_root).write(out_xml, encoding="utf-8", xml_declaration=True)

    jpgs = sorted((root_dir / "frames" / cid).glob("*.jpg"))
    panels = []
    for fidx in (0, 4, 9, 14, 19):
        img = cv2.imread(str(jpgs[fidx]))
        for tid, lbl, shp, val, attrs, occ in per_frame_draw[fidx]:
            if lbl in ("drivable", "crosswalk"):
                arr = np.array(val, dtype=np.int32)
                ov = img.copy()
                fill_col = (0, 190, 80) if lbl == "drivable" else (255, 220, 0)
                line_col = (0, 255, 110) if lbl == "drivable" else (255, 255, 0)
                cv2.fillPoly(ov, [arr], fill_col)
                img = cv2.addWeighted(ov, 0.26, img, 0.74, 0)
                cv2.polylines(img, [arr], True, line_col, 2)
            elif lbl == "lane":
                arr = np.array(val, dtype=np.int32)
                col = (0, 220, 255) if attrs.get("color") == "vang" else (255, 255, 0)
                cv2.polylines(img, [arr], False, col, 3)
                cv2.putText(img, f"lane#{tid}", tuple(arr[1]), cv2.FONT_HERSHEY_SIMPLEX, 0.55, col, 2)
            elif lbl == "road_curb":
                arr = np.array(val, dtype=np.int32)
                col = (0, 140, 255) if occ == "0" else (120, 120, 255)
                cv2.polylines(img, [arr], False, col, 3)
                cv2.putText(img, f"curb#{tid}", tuple(arr[1]), cv2.FONT_HERSHEY_SIMPLEX, 0.5, col, 2)
            elif shp == "rectangle":
                x1, y1, x2, y2 = [int(round(v)) for v in val]
                col = (0, 255, 0) if lbl == "traffic_light" else (255, 90, 0)
                cv2.rectangle(img, (x1, y1), (x2, y2), col, 2)
                tag = f"#{tid}:{list(attrs.values())[0]}"
                cv2.putText(img, tag, (max(5, x1 - 15), max(20, y1 - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, col, 2)
        cv2.putText(img, f"{task_name} f{fidx+1:03d} (B REFINED)", (15, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (255, 255, 0), 2)
        panels.append(cv2.resize(img, (640, 360)))

    preview_dir.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(preview_dir / f"refined_preview_{cid}.jpg"), np.hstack(panels), [cv2.IMWRITE_JPEG_QUALITY, 92])
    return out_xml


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    preview_dir = root / "cvat_export" / "prelabel" / "tool_b"
    for cid, spec in B_CLIP_SPECS.items():
        out = write_clip_xml_b(root, cid, spec, preview_dir)
        print(f"Wrote {out} ({len(spec['tracks'])} tracks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
