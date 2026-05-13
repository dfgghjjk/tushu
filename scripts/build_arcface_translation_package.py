from __future__ import annotations

import shutil
from pathlib import Path

import cv2
import numpy as np
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


ROOT = Path(__file__).resolve().parents[1]
BASE_DIR = ROOT / "output" / "foreign_translation"
SOURCE_TXT = BASE_DIR / "ArcFace_CVPR2019_中文翻译.txt"
SOURCE_PDF = BASE_DIR / "ArcFace_CVPR2019_openaccess.pdf"
ASSET_DIR = BASE_DIR / "arcface_assets"
PAGE_DIR = BASE_DIR / "arcface_pages"

PACKAGE_DIR = BASE_DIR / "ArcFace_CVPR2019_黄河交通学院交付包"
FIGURE_DIR = PACKAGE_DIR / "提取图片"
TABLE_DIR = PACKAGE_DIR / "提取表格"
DOC_PATH = PACKAGE_DIR / "ArcFace_CVPR2019_黄河交通学院外文翻译.docx"
ASSET_DOC_PATH = PACKAGE_DIR / "ArcFace_CVPR2019_图表提取.docx"
INLINE_DOC_PATH = PACKAGE_DIR / "ArcFace_CVPR2019_正文图表一体版.docx"
MANIFEST_PATH = PACKAGE_DIR / "ArcFace_CVPR2019_图表提取清单.md"


FIGURE_SPECS = [
    {
        "id": "fig1",
        "kind": "copy",
        "source": ASSET_DIR / "page_01_img_01.png",
        "name": "图1_GDis约束示意图.png",
        "title": "图1 GDis 约束示意图",
        "caption": "基于中心归一化和特征归一化，论文比较了 Margin-Loss、Intra-Loss、Inter-Loss 与 Triplet-Loss 四类测地距离约束。",
    },
    {
        "id": "fig2",
        "kind": "copy",
        "source": ASSET_DIR / "page_03_img_02.png",
        "name": "图2_ArcFace训练流程图.png",
        "title": "图2 ArcFace 监督下的人脸识别训练流程",
        "caption": "对特征和权重归一化后计算目标角度，在目标类别上加入加性角度间隔，再经 softmax 与交叉熵损失进行监督。",
    },
    {
        "id": "alg1",
        "kind": "crop",
        "source": PAGE_DIR / "page_03.png",
        "name": "algorithm1_arcface_mxnet.png",
        "title": "算法1 MXNet 中 ArcFace 的伪代码",
        "caption": "对应原文 Algorithm 1，给出 ArcFace 在 MXNet 中的核心实现流程。",
        "box": (35, 365, 760, 930),
    },
    {
        "id": "fig3",
        "kind": "crop",
        "source": PAGE_DIR / "page_03.png",
        "name": "图3_Softmax与ArcFace二维示意图.png",
        "title": "图3 Softmax 与 ArcFace 的二维示意图",
        "caption": "二维特征空间中的玩具示例，对比普通 softmax 与 ArcFace 的特征分布和类间间隔。",
        "box": (655, 760, 1185, 1260),
    },
    {
        "id": "fig4a",
        "kind": "copy",
        "source": ASSET_DIR / "page_04_img_05.png",
        "name": "图4a_角度分布统计.png",
        "title": "图4(a) 角度分布统计",
        "caption": "ArcFace 训练开始、中期与结束阶段的角度分布变化。",
    },
    {
        "id": "fig4b",
        "kind": "copy",
        "source": ASSET_DIR / "page_04_img_02.png",
        "name": "图4b_目标logit曲线.png",
        "title": "图4(b) 目标 logit 曲线",
        "caption": "softmax、SphereFace、ArcFace、CosFace 与组合 margin 的目标 logit 曲线。",
    },
    {
        "id": "fig5",
        "kind": "copy",
        "source": ASSET_DIR / "page_04_img_03.png",
        "name": "图5_不同损失函数的判别间隔.png",
        "title": "图5 不同损失函数的判别间隔",
        "caption": "在二分类情况下比较 Softmax、SphereFace、CosFace 与 ArcFace 的决策边界和间隔。",
    },
    {
        "id": "fig6a",
        "kind": "copy",
        "source": ASSET_DIR / "page_06_img_01.png",
        "name": "图6a_ArcFace角度分布.png",
        "title": "图6(a) ArcFace 角度分布",
        "caption": "LFW 上 ArcFace 的正负样本对角度分布。",
    },
    {
        "id": "fig6b",
        "kind": "copy",
        "source": ASSET_DIR / "page_06_img_03.png",
        "name": "图6b_TripletLoss角度分布.png",
        "title": "图6(b) Triplet-Loss 角度分布",
        "caption": "LFW 上 Triplet-Loss 的正负样本对角度分布。",
    },
    {
        "id": "fig7a",
        "kind": "copy",
        "source": ASSET_DIR / "page_07_img_07.png",
        "name": "图7a_LFW角度分布.png",
        "title": "图7(a) LFW 角度分布",
        "caption": "LFW 上的正负样本对角度分布。",
    },
    {
        "id": "fig7b",
        "kind": "copy",
        "source": ASSET_DIR / "page_07_img_09.png",
        "name": "图7b_CFP-FP角度分布.png",
        "title": "图7(b) CFP-FP 角度分布",
        "caption": "CFP-FP 上的正负样本对角度分布。",
    },
    {
        "id": "fig7c",
        "kind": "copy",
        "source": ASSET_DIR / "page_07_img_11.png",
        "name": "图7c_AgeDB-30角度分布.png",
        "title": "图7(c) AgeDB-30 角度分布",
        "caption": "AgeDB-30 上的正负样本对角度分布。",
    },
    {
        "id": "fig7d",
        "kind": "copy",
        "source": ASSET_DIR / "page_07_img_13.png",
        "name": "图7d_YTF角度分布.png",
        "title": "图7(d) YTF 角度分布",
        "caption": "YTF 上的正负样本对角度分布。",
    },
    {
        "id": "fig7e",
        "kind": "copy",
        "source": ASSET_DIR / "page_07_img_15.png",
        "name": "图7e_CPLFW角度分布.png",
        "title": "图7(e) CPLFW 角度分布",
        "caption": "CPLFW 上的正负样本对角度分布。",
    },
    {
        "id": "fig7f",
        "kind": "copy",
        "source": ASSET_DIR / "page_07_img_16.png",
        "name": "图7f_CALFW角度分布.png",
        "title": "图7(f) CALFW 角度分布",
        "caption": "CALFW 上的正负样本对角度分布。",
    },
    {
        "id": "fig8a",
        "kind": "copy",
        "source": ASSET_DIR / "page_07_img_04.png",
        "name": "图8a_MegaFace_CMC曲线.png",
        "title": "图8(a) MegaFace CMC 曲线",
        "caption": "MegaFace 上不同模型的 CMC 曲线。",
    },
    {
        "id": "fig8b",
        "kind": "copy",
        "source": ASSET_DIR / "page_07_img_02.png",
        "name": "图8b_MegaFace_ROC曲线.png",
        "title": "图8(b) MegaFace ROC 曲线",
        "caption": "MegaFace 上不同模型的 ROC 曲线。",
    },
    {
        "id": "fig9a",
        "kind": "copy",
        "source": ASSET_DIR / "page_08_img_01.png",
        "name": "图9a_IJB-B_ROC曲线.png",
        "title": "图9(a) IJB-B ROC 曲线",
        "caption": "IJB-B 数据集 1:1 验证协议下的 ROC 曲线。",
    },
    {
        "id": "fig9b",
        "kind": "copy",
        "source": ASSET_DIR / "page_08_img_03.png",
        "name": "图9b_IJB-C_ROC曲线.png",
        "title": "图9(b) IJB-C ROC 曲线",
        "caption": "IJB-C 数据集 1:1 验证协议下的 ROC 曲线。",
    },
]


TABLE_SPECS = [
    {
        "id": "tab1",
        "source": PAGE_DIR / "page_05.png",
        "name": "表1_训练与测试数据集.png",
        "title": "表1 人脸训练与测试数据集",
        "caption": "对应原文 Table 1，统计训练集与测试集的身份数量和图像规模。",
        "box": (35, 25, 610, 500),
    },
    {
        "id": "tab2",
        "source": PAGE_DIR / "page_06.png",
        "name": "表2_不同损失函数验证结果.png",
        "title": "表2 不同损失函数的验证结果",
        "caption": "对应原文 Table 2，在 CASIA、ResNet50 设置下比较不同损失函数。",
        "box": (20, 20, 600, 510),
    },
    {
        "id": "tab3",
        "source": PAGE_DIR / "page_06.png",
        "name": "表3_不同损失下角度统计.png",
        "title": "表3 不同损失下的角度统计",
        "caption": "对应原文 Table 3，比较不同损失函数下的角度统计量。",
        "box": (20, 430, 600, 920),
    },
    {
        "id": "tab4",
        "source": PAGE_DIR / "page_06.png",
        "name": "表4_LFW与YTF验证性能.png",
        "title": "表4 LFW 与 YTF 验证性能",
        "caption": "对应原文 Table 4，开源方法在 LFW 和 YTF 上的验证性能。",
        "box": (650, 410, 1185, 840),
    },
    {
        "id": "tab5",
        "source": PAGE_DIR / "page_07.png",
        "name": "表5_LFW_CALFW_CPLFW验证性能.png",
        "title": "表5 LFW、CALFW、CPLFW 验证性能",
        "caption": "对应原文 Table 5，开源方法在三个验证集上的表现。",
        "box": (25, 20, 620, 430),
    },
    {
        "id": "tab6",
        "source": PAGE_DIR / "page_07.png",
        "name": "表6_MegaFace识别与验证结果.png",
        "title": "表6 MegaFace 识别与验证结果",
        "caption": "对应原文 Table 6，MegaFace Challenge1 上的识别与验证评估。",
        "box": (650, 15, 1190, 570),
    },
    {
        "id": "tab7",
        "source": PAGE_DIR / "page_08.png",
        "name": "表7_IJB-B与IJB-C验证结果.png",
        "title": "表7 IJB-B 与 IJB-C 验证结果",
        "caption": "对应原文 Table 7，IJB-B 与 IJB-C 上的 TAR 指标结果。",
        "box": (20, 25, 625, 440),
    },
    {
        "id": "tab8",
        "source": PAGE_DIR / "page_08.png",
        "name": "表8_Trillion-Pairs识别与验证结果.png",
        "title": "表8 Trillion-Pairs 识别与验证结果",
        "caption": "对应原文 Table 8，Trillion-Pairs 数据集上的识别与验证结果。",
        "box": (650, 20, 1185, 450),
    },
    {
        "id": "tab9",
        "source": PAGE_DIR / "page_08.png",
        "name": "表9_iQIYI-VID_MAP结果.png",
        "title": "表9 iQIYI-VID 的 MAP 结果",
        "caption": "对应原文 Table 9，iQIYI-VID 测试集上的 MAP 指标结果。",
        "box": (650, 350, 1185, 760),
    },
]


INLINE_ITEMS = {
    "fig1": {"kind": "figure", "layout": "single", "title": "图1 GDis 约束示意图", "assets": ["fig1"], "caption": "基于中心归一化和特征归一化，论文比较了 Margin-Loss、Intra-Loss、Inter-Loss 与 Triplet-Loss 四类测地距离约束。"},
    "fig2": {"kind": "figure", "layout": "single", "title": "图2 ArcFace 监督下的人脸识别训练流程", "assets": ["fig2"], "caption": "对特征和权重归一化后计算目标角度，在目标类别上加入加性角度间隔，再经 softmax 与交叉熵损失进行监督。"},
        "alg1": {"kind": "figure", "layout": "single", "title": "算法1 MXNet 中 ArcFace 的伪代码", "assets": ["alg1"], "caption": "对应原文 Algorithm 1，给出 ArcFace 在 MXNet 中的核心实现流程。"},
"fig3": {"kind": "figure", "layout": "single", "title": "图3 Softmax 与 ArcFace 的二维示意图", "assets": ["fig3"], "caption": "二维特征空间中的玩具示例，对比普通 softmax 与 ArcFace 的特征分布和类间间隔。"},
    "fig4": {"kind": "figure", "layout": "two_up", "title": "图4 Target logit 分析", "assets": ["fig4a", "fig4b"], "caption": "图4(a) 为 ArcFace 训练过程中的角度分布，图4(b) 为不同 margin 损失函数的目标 logit 曲线。"},
    "fig5": {"kind": "figure", "layout": "single", "title": "图5 不同损失函数的判别间隔", "assets": ["fig5"], "caption": "二分类情况下不同损失函数对应的决策边界与间隔区域。"},
    "fig6": {"kind": "figure", "layout": "two_up", "title": "图6 不同损失下的正负样本角度分布", "assets": ["fig6a", "fig6b"], "caption": "图6(a) 为 ArcFace，图6(b) 为 Triplet-Loss，在 LFW 上比较正负样本对角度分布。"},
    "fig7": {"kind": "figure", "layout": "three_by_two", "title": "图7 多个基准数据集上的角度分布", "assets": ["fig7a", "fig7b", "fig7c", "fig7d", "fig7e", "fig7f"], "caption": "依次给出 LFW、CFP-FP、AgeDB-30、YTF、CPLFW 与 CALFW 上正负样本对的角度分布。"},
    "fig8": {"kind": "figure", "layout": "two_up", "title": "图8 MegaFace 上的 CMC 与 ROC 曲线", "assets": ["fig8a", "fig8b"], "caption": "MegaFace 数据集上不同模型的 CMC 曲线和 ROC 曲线。"},
    "fig9": {"kind": "figure", "layout": "two_up", "title": "图9 IJB-B 与 IJB-C 上的 ROC 曲线", "assets": ["fig9a", "fig9b"], "caption": "IJB-B 与 IJB-C 数据集 1:1 验证协议下的 ROC 曲线。"},
    "tab1": {"kind": "table", "layout": "single", "title": "表1 人脸训练与测试数据集", "assets": ["tab1"], "caption": "对应原文 Table 1，统计训练集与测试集的身份数量和图像规模。"},
    "tab2": {"kind": "table", "layout": "single", "title": "表2 不同损失函数的验证结果", "assets": ["tab2"], "caption": "对应原文 Table 2，在 CASIA、ResNet50 设置下比较不同损失函数。"},
    "tab3": {"kind": "table", "layout": "single", "title": "表3 不同损失下的角度统计", "assets": ["tab3"], "caption": "对应原文 Table 3，比较不同损失函数下的角度统计量。"},
    "tab4": {"kind": "table", "layout": "single", "title": "表4 LFW 与 YTF 验证性能", "assets": ["tab4"], "caption": "对应原文 Table 4，开源方法在 LFW 和 YTF 上的验证性能。"},
    "tab5": {"kind": "table", "layout": "single", "title": "表5 LFW、CALFW、CPLFW 验证性能", "assets": ["tab5"], "caption": "对应原文 Table 5，开源方法在三个验证集上的表现。"},
    "tab6": {"kind": "table", "layout": "single", "title": "表6 MegaFace 识别与验证结果", "assets": ["tab6"], "caption": "对应原文 Table 6，MegaFace Challenge1 上的识别与验证评估。"},
    "tab7": {"kind": "table", "layout": "single", "title": "表7 IJB-B 与 IJB-C 验证结果", "assets": ["tab7"], "caption": "对应原文 Table 7，IJB-B 与 IJB-C 上的 TAR 指标结果。"},
    "tab8": {"kind": "table", "layout": "single", "title": "表8 Trillion-Pairs 识别与验证结果", "assets": ["tab8"], "caption": "对应原文 Table 8，Trillion-Pairs 数据集上的识别与验证结果。"},
    "tab9": {"kind": "table", "layout": "single", "title": "表9 iQIYI-VID 的 MAP 结果", "assets": ["tab9"], "caption": "对应原文 Table 9，iQIYI-VID 测试集上的 MAP 指标结果。"},
}


INLINE_PLAN = {
    "1 引言": {4: ["fig1"]},
    "2.1 ArcFace 的基本思想": {3: ["fig2", "alg1"], 4: ["fig3"]},
    "2.2 与 SphereFace 和 CosFace 的比较": {2: ["fig4"], 4: ["fig5"]},
    "3.1 实现细节": {2: ["tab1"]},
    "3.2 关于损失函数的消融实验": {1: ["tab2"], 2: ["tab3"], 4: ["fig6"]},
    "3.3.1 LFW、YTF、CALFW 与 CPLFW": {1: ["tab4"], 2: ["tab5", "fig7"]},
    "3.3.2 MegaFace": {1: ["tab6"], 2: ["fig8"]},
    "3.3.3 IJB-B 与 IJB-C": {1: ["tab7", "fig9"]},
    "3.3.4 Trillion-Pairs": {1: ["tab8"]},
    "3.3.5 iQIYI-VID": {1: ["tab9"]},
}


FORMULA_INSERTS = {
    "2.1 ArcFace 的基本思想": {
        3: [
            ("式(2) 归一化 softmax 损失", [
                "L2 = -(1/N) Sum_{i=1..N} log( e^{s cos(theta_yi)} / ( e^{s cos(theta_yi)} + Sum_{j=1,j!=yi..n} e^{s cos(theta_j)} ) )"
            ]),
            ("式(3) ArcFace 损失", [
                "L3 = -(1/N) Sum_{i=1..N} log( e^{s cos(theta_yi + m)} / ( e^{s cos(theta_yi + m)} + Sum_{j=1,j!=yi..n} e^{s cos(theta_j)} ) )"
            ]),
        ]
    },
    "2.2 与 SphereFace 和 CosFace 的比较": {
        2: [
            ("式(4) 统一的组合 margin 形式", [
                "L4 = -(1/N) Sum_{i=1..N} log( e^{s( cos(m1*theta_yi + m2) - m3 )} / ( e^{s( cos(m1*theta_yi + m2) - m3 )} + Sum_{j=1,j!=yi..n} e^{s cos(theta_j)} ) )"
            ])
        ]
    },
    "2.3 与其他损失函数的比较": {
        3: [
            ("式(5) Intra-Loss", [
                "L5 = L2 + (1/(pi*N)) Sum_{i=1..N} theta_yi"
            ]),
            ("式(6) Inter-Loss", [
                "L6 = L2 - (1/(pi*N*(n-1))) Sum_{i=1..N} Sum_{j=1,j!=yi..n} arccos(W_yi^T W_j)"
            ]),
            ("Triplet-Loss 的角度约束", [
                "arccos(x_i_pos * x_i) + m <= arccos(x_i_neg * x_i)"
            ]),
        ]
    },
}


HEADING_LEVELS = {
    "外文文献翻译": 1,
    "摘要": 2,
    "1 引言": 2,
    "2 方法": 2,
    "2.1 ArcFace 的基本思想": 3,
    "2.2 与 SphereFace 和 CosFace 的比较": 3,
    "2.3 与其他损失函数的比较": 3,
    "3 实验": 2,
    "3.1 实现细节": 3,
    "3.2 关于损失函数的消融实验": 3,
    "3.3 综合评价结果": 3,
    "3.3.1 LFW、YTF、CALFW 与 CPLFW": 4,
    "3.3.2 MegaFace": 4,
    "3.3.3 IJB-B 与 IJB-C": 4,
    "3.3.4 Trillion-Pairs": 4,
    "3.3.5 iQIYI-VID": 4,
    "4 结论": 2,
    "参考文献（节选翻译）": 2,
    "译文说明": 2,
}


def ensure_dirs() -> None:
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    TABLE_DIR.mkdir(parents=True, exist_ok=True)


def load_image(path: Path) -> np.ndarray:
    image = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise FileNotFoundError(f"无法读取图片：{path}")
    return image


def save_image(path: Path, image: np.ndarray) -> None:
    ok, encoded = cv2.imencode(".png", image)
    if not ok:
        raise RuntimeError(f"无法编码图片：{path}")
    encoded.tofile(path)


def crop_image(src: Path, dst: Path, box: tuple[int, int, int, int]) -> None:
    image = load_image(src)
    x1, y1, x2, y2 = box
    save_image(dst, image[y1:y2, x1:x2])


def materialize_assets() -> tuple[dict[str, dict], dict[str, dict]]:
    figure_records: dict[str, dict] = {}
    table_records: dict[str, dict] = {}

    for item in FIGURE_SPECS:
        target = FIGURE_DIR / item["name"]
        if item["kind"] == "copy":
            shutil.copyfile(item["source"], target)
        else:
            crop_image(item["source"], target, item["box"])
        figure_records[item["id"]] = {**item, "target": target}

    for item in TABLE_SPECS:
        target = TABLE_DIR / item["name"]
        crop_image(item["source"], target, item["box"])
        table_records[item["id"]] = {**item, "target": target}

    return figure_records, table_records


def set_run_font(run, east_asia: str, size_pt: float, bold: bool = False) -> None:
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), east_asia)
    run.font.size = Pt(size_pt)
    run.bold = bold


def style_paragraph(paragraph, line_spacing: float = 1.5, first_line_chars: float | None = 2) -> None:
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.line_spacing_rule = (
        WD_LINE_SPACING.ONE_POINT_FIVE if line_spacing == 1.5 else WD_LINE_SPACING.SINGLE
    )
    if first_line_chars is not None:
        paragraph.paragraph_format.first_line_indent = Cm(0.74 * first_line_chars)


def configure_document(doc: Document, left_cm: float = 3.0, right_cm: float = 2.5) -> None:
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(left_cm)
    section.right_margin = Cm(right_cm)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(12)


def add_text_paragraph(
    doc: Document,
    text: str,
    font: str = "宋体",
    size: float = 12,
    bold: bool = False,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    first_line_chars: float | None = 2,
) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = align
    style_paragraph(paragraph, 1.5, first_line_chars)
    run = paragraph.add_run(text)
    set_run_font(run, font, size, bold)


def add_heading(doc: Document, text: str, level: int) -> None:
    size_map = {1: 16, 2: 14, 3: 12, 4: 11}
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    style_paragraph(paragraph, 1.5, None)
    run = paragraph.add_run(text)
    set_run_font(run, "黑体", size_map.get(level, 12), True)


def add_center_line(doc: Document, text: str, font: str, size: float, bold: bool = False) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    style_paragraph(paragraph, 1.5, None)
    run = paragraph.add_run(text)
    set_run_font(run, font, size, bold)


def add_image_row(doc: Document, paths: list[Path], width_cm: float) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    style_paragraph(paragraph, 1.0, None)
    for index, path in enumerate(paths):
        run = paragraph.add_run()
        run.add_picture(str(path), width=Cm(width_cm))
        if index != len(paths) - 1:
            paragraph.add_run("  ")


def add_inline_item(doc: Document, item_id: str, assets: dict[str, dict]) -> None:
    item = INLINE_ITEMS[item_id]
    paths = [assets[asset_id]["target"] for asset_id in item["assets"]]

    if item["kind"] == "table":
        add_text_paragraph(
            doc,
            item["title"],
            font="黑体",
            size=10.5,
            bold=True,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            first_line_chars=None,
        )

    if item["layout"] == "single":
        add_image_row(doc, paths, 15.2)
    elif item["layout"] == "two_up":
        add_image_row(doc, paths, 7.3)
    elif item["layout"] == "three_by_two":
        add_image_row(doc, paths[:3], 4.75)
        add_image_row(doc, paths[3:], 4.75)
    else:
        raise ValueError(f"未知布局：{item['layout']}")

    if item["kind"] == "figure":
        add_text_paragraph(
            doc,
            item["title"],
            font="黑体",
            size=10.5,
            bold=True,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            first_line_chars=None,
        )

    add_text_paragraph(
        doc,
        item["caption"],
        font="宋体",
        size=10.5,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        first_line_chars=None,
    )


def add_formula_block(doc: Document, title: str, lines: list[str]) -> None:
    add_text_paragraph(
        doc,
        title,
        font="??",
        size=10.5,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        first_line_chars=None,
    )
    for line in lines:
        add_text_paragraph(
            doc,
            line,
            font="Times New Roman",
            size=10.5,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            first_line_chars=None,
        )


def parse_translation() -> list[str]:
    return [block.strip() for block in SOURCE_TXT.read_text(encoding="utf-8").split("\n\n") if block.strip()]


def build_translation_doc(figure_records: dict[str, dict], table_records: dict[str, dict]) -> None:
    doc = Document()
    configure_document(doc)

    add_center_line(doc, "黄河交通学院本科毕业设计（论文）外文文献翻译", "黑体", 18, True)
    add_center_line(doc, "ArcFace: Additive Angular Margin Loss for Deep Face Recognition", "Times New Roman", 12)
    doc.add_paragraph("")

    add_text_paragraph(
        doc,
        "说明：本稿为 ArcFace 论文中文译文整理版。为便于学校归档，原文 PDF 与图表提取文件已一并放入同目录交付包中。",
        first_line_chars=None,
    )

    blocks = parse_translation()
    for block in blocks:
        if block == "外文文献翻译":
            continue
        if block in HEADING_LEVELS:
            add_heading(doc, block, HEADING_LEVELS[block])
        elif block.startswith("原文题目：") or block.startswith("中文题目：") or block.startswith("作者：") or block.startswith("来源："):
            add_text_paragraph(doc, block, first_line_chars=None)
        else:
            add_text_paragraph(doc, block)

    doc.add_paragraph("")
    add_heading(doc, "图表提取说明", 2)
    add_text_paragraph(
        doc,
        f"本交付包共提取图片 {len(figure_records)} 项、表格 {len(table_records)} 项，详见同目录的图表提取清单和图表提取文档。",
    )
    doc.save(DOC_PATH)


def build_asset_doc(figure_records: dict[str, dict], table_records: dict[str, dict]) -> None:
    doc = Document()
    configure_document(doc)

    add_center_line(doc, "ArcFace 文献图表提取", "黑体", 18, True)
    add_text_paragraph(doc, "说明：本文件单独汇总原文中的主要图片和表格截图，便于归档。", first_line_chars=None)

    add_heading(doc, "图片提取", 2)
    merged_assets = {**figure_records, **table_records}
    for item_id in ["fig1", "fig2", "alg1", "fig3", "fig4", "fig5", "fig6", "fig7", "fig8", "fig9"]:
        add_inline_item(doc, item_id, merged_assets)

    doc.add_section(WD_SECTION.NEW_PAGE)
    add_heading(doc, "表格提取", 2)
    for item_id in ["tab1", "tab2", "tab3", "tab4", "tab5", "tab6", "tab7", "tab8", "tab9"]:
        add_inline_item(doc, item_id, merged_assets)

    doc.save(ASSET_DOC_PATH)


def build_inline_doc(figure_records: dict[str, dict], table_records: dict[str, dict]) -> None:
    blocks = parse_translation()
    assets = {**figure_records, **table_records}
    doc = Document()
    configure_document(doc, left_cm=2.6, right_cm=2.2)

    add_center_line(doc, "ArcFace：用于深度人脸识别的加性角度间隔损失", "黑体", 18, True)
    add_center_line(doc, "Jiankang Deng, Jia Guo, Niannan Xue, Stefanos Zafeiriou", "Times New Roman", 11)
    add_center_line(doc, "CVPR 2019（中文翻译一体版，含正文、图与表）", "宋体", 10.5)

    current_heading = ""
    paragraph_count = 0

    for block in blocks:
        if block == "外文文献翻译":
            continue

        if block in HEADING_LEVELS:
            current_heading = block
            paragraph_count = 0
            add_heading(doc, block, HEADING_LEVELS[block])
            continue

        if block.startswith("原文题目：") or block.startswith("中文题目：") or block.startswith("作者：") or block.startswith("来源："):
            add_text_paragraph(doc, block, first_line_chars=None)
            continue

        add_text_paragraph(doc, block)
        paragraph_count += 1

        for item_id in INLINE_PLAN.get(current_heading, {}).get(paragraph_count, []):
            add_inline_item(doc, item_id, assets)

        for formula_title, formula_lines in FORMULA_INSERTS.get(current_heading, {}).get(paragraph_count, []):
            add_formula_block(doc, formula_title, formula_lines)

    doc.save(INLINE_DOC_PATH)


def build_manifest(figure_records: dict[str, dict], table_records: dict[str, dict]) -> None:
    lines = [
        "# ArcFace_CVPR2019 图表提取清单",
        "",
        "## 一、材料说明",
        "",
        f"- 原文 PDF：`{SOURCE_PDF.name}`",
        "- 提取原则：图片优先使用 PDF 内嵌资源；表格因原文为文本排版，使用对应页面高清截图裁切。",
        f"- 图片数量：{len(figure_records)}",
        f"- 表格数量：{len(table_records)}",
        "",
        "## 二、图片清单",
        "",
    ]

    for record in figure_records.values():
        lines.extend(
            [
                f"### {record['title']}",
                "",
                f"- 文件名：`提取图片/{record['target'].name}`",
                f"- 内容说明：{record['caption']}",
                "",
            ]
        )

    lines.extend(["## 三、表格清单", ""])
    for record in table_records.values():
        lines.extend(
            [
                f"### {record['title']}",
                "",
                f"- 文件名：`提取表格/{record['target'].name}`",
                f"- 内容说明：{record['caption']}",
                "",
            ]
        )

    lines.extend(
        [
            "## 四、文件建议",
            "",
            "- `ArcFace_CVPR2019_正文图表一体版.docx`：正文、图、表按原论文顺序内联排布。",
            "- `ArcFace_CVPR2019_黄河交通学院外文翻译.docx`：归档型译文整理版。",
            "- `ArcFace_CVPR2019_图表提取.docx`：图表独立汇总版。",
            "",
        ]
    )

    MANIFEST_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    ensure_dirs()
    figure_records, table_records = materialize_assets()
    build_translation_doc(figure_records, table_records)
    build_asset_doc(figure_records, table_records)
    build_inline_doc(figure_records, table_records)
    build_manifest(figure_records, table_records)
    shutil.copyfile(SOURCE_PDF, PACKAGE_DIR / SOURCE_PDF.name)
    shutil.copyfile(SOURCE_TXT, PACKAGE_DIR / SOURCE_TXT.name)
    print(f"交付包已更新：{PACKAGE_DIR}")


if __name__ == "__main__":
    main()
