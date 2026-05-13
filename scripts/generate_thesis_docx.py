from __future__ import annotations

import json
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "output" / "doc"
ASSET_DIR = OUTPUT_DIR / "assets"
OUTPUT_DOCX = OUTPUT_DIR / "基于深度学习人脸识别技术的办公室考勤系统设计-本科论文.docx"
WORD_STATS = OUTPUT_DIR / "thesis_word_count.json"
CHART_SOURCE_PATH = OUTPUT_DIR / "chart_sources.json"
COLLEGE_NAME = "人工智能学院"
CLASSIFICATION_NO = "TP391.41"
THESIS_TITLE = "基于深度学习人脸识别技术的办公室考勤系统设计"
THESIS_REFERENCES = [
    "宋锋, 李碧月. 基于深度卷积神经网络的人脸识别算法研究[J]. 信息与电脑, 2025, 37(19): 10-12.",
    "王宣淋, 孙丰菊. 基于深度学习的遮挡人脸识别技术研究[J]. 软件, 2025, 46(09): 100-102.",
    "崔宁. 基于计算机视觉的人脸识别软件设计研究[J]. 软件, 2025, 46(09): 59-61.",
    "韩加亮, 王鑫远, 张守杰. 基于迁移学习和SENet的人脸图像识别模型研究[J]. 自动化应用, 2025, 66(18): 1-5. DOI:10.19769/j.zdhy.2025.18.001.",
    "党彦龙, 张海明, 沈秋君, 等. 融合YOLO和ResNet网络的无人机人脸识别方法[J]. 技术与市场, 2025, 32(09): 38-43.",
    "胡亚洲, 周亚丽, 张奇志. 基于深度学习的人脸识别算法研究[J]. 计算机应用研究, 2020, 37(5): 1432-1436. DOI:10.19734/j.issn.1001-3695.2018.09.0815.",
    "张晓林, 范宇, 刘惟锦, 王春华. 基于深度学习的证件照人脸识别方法[J]. 计算机系统应用, 2018, 27(5): 203-208. DOI:10.15888/j.cnki.csa.006357.",
    "王治强, 孙晓东, 杨永, 孙鹏. 人脸识别算法在考勤系统的应用[J]. 计算机系统应用, 2021, 30(1): 89-93. DOI:10.15888/j.cnki.csa.007755.",
    "赖心瑜, 陈思, 严严, 等. 基于深度学习的人脸属性识别方法综述[J]. 计算机研究与发展, 2021, 58(12). DOI:10.7544/issn1000-1239.2021.20200870.",
    "张庆辉, 张媛, 张梦雅. 有遮挡人脸识别进展综述[J]. 计算机应用研究, 2023, 40(8): 2250-2257,2273. DOI:10.19734/j.issn.1001-3695.2022.12.0830.",
    "Taigman Y, Yang M, Ranzato M A, et al. DeepFace: Closing the gap to human-level performance in face verification[C]//Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition. 2014: 1701-1708.",
    "Schroff F, Kalenichenko D, Philbin J. FaceNet: A unified embedding for face recognition and clustering[C]//Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition. 2015: 815-823. DOI:10.1109/CVPR.2015.7298682.",
    "Zhang K, Zhang Z, Li Z, et al. Joint face detection and alignment using multitask cascaded convolutional networks[J]. IEEE Signal Processing Letters, 2016, 23(10): 1499-1503. DOI:10.1109/LSP.2016.2603342.",
    "Deng J, Guo J, Xue N, et al. ArcFace: Additive angular margin loss for deep face recognition[C]//Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition. 2019: 4690-4699.",
    "Deng J, Guo J, Ververas E, et al. RetinaFace: Single-shot multi-level face localisation in the wild[C]//Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition. 2020: 5203-5212.",
]
SECTION_SUBTITLES = {
    "研究背景": ["考勤业务痛点", "人脸识别应用优势", "办公室场景挑战"],
    "国内外研究现状": ["国内基础研究现状", "国内应用研究进展", "国外研究进展"],
    "研究内容与研究目标": ["系统研究内容", "研究目标与技术路线"],
    "论文结构安排": ["章节结构说明"],
    "深度学习与卷积神经网络": ["深度学习基本原理", "预训练模型工程适用性", "特征向量化表示优势"],
    "人脸检测与对齐技术": ["人脸检测任务特点", "人脸对齐方法与作用"],
    "人脸特征表示与相似度计算": ["特征向量表示", "相似度计算与阈值设置"],
    "前后端分离与服务化实现思路": ["分层架构设计思路", "服务解耦与部署收益"],
    "业务需求分析": ["角色与场景需求", "核心业务流程需求", "异常处理需求"],
    "非功能需求与可行性分析": ["性能与易用性要求", "安全与可维护性要求", "系统可行性分析"],
    "系统总体架构设计": ["总体架构与层次划分"],
    "考勤业务流程设计": ["业务流程说明", "流程关键控制点"],
    "功能模块划分": ["功能模块构成"],
    "系统部署拓扑": ["部署结构说明"],
    "数据库设计": ["数据库总体设计"],
    "核心数据表说明": ["关键数据表说明"],
    "前端页面实现": ["管理后台实现", "公开终端实现"],
    "后端接口实现": ["接口分层设计", "核心接口实现", "报表与配置接口"],
    "AI 识别服务实现": ["识别流程实现", "模板比对与结果输出"],
    "数据安全与审计实现": ["安全控制机制", "审计追踪机制"],
    "系统实现": ["登录与进入后台", "管理后台功能布局", "打卡终端与报表展示"],
    "系统各模块功能测试": ["管理员登录功能", "员工信息维护功能", "人脸注册功能", "实时识别与正式打卡功能", "考勤记录与统计报表功能", "系统设置与综合结果"],
    "接口性能测试": ["接口耗时统计", "识别接口波动分析"],
    "安全性与可审计性验证": ["安全机制验证", "日志审计验证"],
    "本章小结": ["系统测试结论", "后续改进方向"],
    "研究结论": ["系统实现成果", "论文目标达成情况"],
    "后续展望": ["算法与性能优化", "业务扩展方向"],
}


def find_template_path() -> Path:
    return max(ROOT.glob("*.docx"), key=lambda item: item.stat().st_size)


def find_report_path() -> Path:
    return min(ROOT.glob("*.docx"), key=lambda item: item.stat().st_size)


def remove_runs(paragraph) -> None:
    for run in list(paragraph.runs):
        paragraph._p.remove(run._element)


def set_run_font(run, east_asia: str, ascii_font: str, size: Pt, bold: bool = False) -> None:
    run.font.name = ascii_font
    run.font.size = size
    run.bold = bold
    r_pr = run._element.get_or_add_rPr()
    r_fonts = r_pr.rFonts
    r_fonts.set(qn("w:ascii"), ascii_font)
    r_fonts.set(qn("w:hAnsi"), ascii_font)
    r_fonts.set(qn("w:eastAsia"), east_asia)


def set_paragraph_text(
    paragraph,
    text: str,
    east_asia: str = "宋体",
    ascii_font: str = "Times New Roman",
    size: Pt = Pt(12),
    bold: bool = False,
    alignment: int | None = None,
    first_line_indent: bool = False,
) -> None:
    remove_runs(paragraph)
    run = paragraph.add_run(text)
    set_run_font(run, east_asia, ascii_font, size, bold)
    if alignment is not None:
        paragraph.alignment = alignment
    paragraph.paragraph_format.line_spacing = Pt(22)
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.first_line_indent = Cm(0.74) if first_line_indent else None


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run = paragraph.add_run()
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    set_run_font(run, "宋体", "Times New Roman", Pt(10.5))


def add_toc(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\o "1-3" \\h \\z \\u '
    fld_separate = OxmlElement("w:fldChar")
    fld_separate.set(qn("w:fldCharType"), "separate")
    hint_run = paragraph.add_run("目录将在更新域后自动生成。")
    set_run_font(hint_run, "宋体", "Times New Roman", Pt(12))
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run = paragraph.add_run()
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_separate)
    run._r.append(fld_end)


def restart_page_numbering(section, start: int = 1) -> None:
    sect_pr = section._sectPr
    for node in sect_pr.findall(qn("w:pgNumType")):
        sect_pr.remove(node)
    pg_num_type = OxmlElement("w:pgNumType")
    pg_num_type.set(qn("w:start"), str(start))
    sect_pr.append(pg_num_type)


def remove_content_after_paragraph(document: Document, anchor_index: int) -> None:
    body = document.element.body
    anchor = document.paragraphs[anchor_index]._element
    should_remove = False
    for child in list(body):
        if child == anchor:
            should_remove = True
            continue
        if should_remove and child.tag != qn("w:sectPr"):
            body.remove(child)


def add_body_paragraph(document: Document, text: str) -> None:
    paragraph = document.add_paragraph()
    set_paragraph_text(paragraph, text, first_line_indent=True)


def add_chapter_heading(document: Document, text: str) -> None:
    paragraph = document.add_paragraph(style="Heading 1")
    remove_runs(paragraph)
    run = paragraph.add_run(text)
    set_run_font(run, "黑体", "Times New Roman", Pt(16), True)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(12)
    paragraph.paragraph_format.space_after = Pt(12)


def add_section_heading(document: Document, text: str) -> None:
    paragraph = document.add_paragraph(style="Heading 2")
    remove_runs(paragraph)
    run = paragraph.add_run(text)
    set_run_font(run, "黑体", "Times New Roman", Pt(14), True)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraph.paragraph_format.space_before = Pt(8)
    paragraph.paragraph_format.space_after = Pt(8)


def add_subsection_heading(document: Document, text: str) -> None:
    paragraph = document.add_paragraph(style="Heading 3")
    remove_runs(paragraph)
    run = paragraph.add_run(text)
    set_run_font(run, "黑体", "Times New Roman", Pt(12), True)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraph.paragraph_format.space_before = Pt(6)
    paragraph.paragraph_format.space_after = Pt(6)


def add_center_title(document: Document, text: str) -> None:
    paragraph = document.add_paragraph()
    set_paragraph_text(
        paragraph,
        text,
        east_asia="黑体",
        ascii_font="Times New Roman",
        size=Pt(16),
        bold=True,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        first_line_indent=False,
    )


def add_english_paragraph(document: Document, text: str) -> None:
    paragraph = document.add_paragraph()
    set_paragraph_text(
        paragraph,
        text,
        east_asia="Times New Roman",
        ascii_font="Times New Roman",
        size=Pt(12),
        first_line_indent=True,
    )


def add_figure(document: Document, filename: str, caption: str, width_cm: float = 15.6) -> None:
    image_path = ASSET_DIR / filename
    pic_para = document.add_paragraph()
    pic_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pic_para.add_run().add_picture(str(image_path), width=Cm(width_cm))
    caption_para = document.add_paragraph()
    set_paragraph_text(
        caption_para,
        caption,
        east_asia="宋体",
        ascii_font="Times New Roman",
        size=Pt(11),
        bold=True,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
    )


def add_table(document: Document, caption: str, headers: list[str], rows: list[list[str]]) -> None:
    caption_para = document.add_paragraph()
    set_paragraph_text(
        caption_para,
        caption,
        east_asia="宋体",
        ascii_font="Times New Roman",
        size=Pt(11),
        bold=True,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
    )
    table = document.add_table(rows=len(rows) + 1, cols=len(headers))
    table.style = "Table Grid"
    table.autofit = True
    for col_index, header in enumerate(headers):
        cell = table.cell(0, col_index)
        cell.text = header
        for para in cell.paragraphs:
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in para.runs:
                set_run_font(run, "黑体", "Times New Roman", Pt(10.5), True)
    for row_index, row in enumerate(rows, start=1):
        for col_index, value in enumerate(row):
            cell = table.cell(row_index, col_index)
            cell.text = value
            for para in cell.paragraphs:
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for run in para.runs:
                    set_run_font(run, "宋体", "Times New Roman", Pt(10.5))
    document.add_paragraph()


def set_cover_fields(document: Document, metadata: dict[str, str]) -> None:
    fields = [
        (6, f"题   目： {THESIS_TITLE}", Pt(16), True, WD_ALIGN_PARAGRAPH.CENTER),
        (9, f"学    院 ：    {COLLEGE_NAME}", Pt(14), True, None),
        (10, f"姓    名 ：   {metadata['student_name']}", Pt(14), True, None),
        (11, f"学    号 ：    {metadata['student_id']}", Pt(14), True, None),
        (12, f"专业班级 ：     {metadata['major_class']}", Pt(14), True, None),
        (13, "指导教师 ：                    ", Pt(14), True, None),
        (14, "职称/学位 ：                   ", Pt(14), True, None),
        (18, "完成日期：2026年4月10日", Pt(14), True, WD_ALIGN_PARAGRAPH.CENTER),
        (26, f"题   目： {THESIS_TITLE}", Pt(16), True, WD_ALIGN_PARAGRAPH.CENTER),
        (29, f"学    院 ：  {COLLEGE_NAME}", Pt(14), True, None),
        (30, f"姓    名 ：   {metadata['student_name']}", Pt(14), True, None),
        (31, f"学    号 ：   {metadata['student_id']}", Pt(14), True, None),
        (32, f"专业班级 ：   {metadata['major_class']}", Pt(14), True, None),
        (33, "指导教师 ：                    ", Pt(14), True, None),
        (34, "职称/学位 ：                   ", Pt(14), True, None),
        (38, "完成日期：2026年4月10日", Pt(14), True, WD_ALIGN_PARAGRAPH.CENTER),
    ]
    for index, text, size, bold, alignment in fields:
        set_paragraph_text(
            document.paragraphs[index],
            text,
            east_asia="宋体",
            ascii_font="Times New Roman",
            size=size,
            bold=bold,
            alignment=alignment,
            first_line_indent=False,
        )
    set_paragraph_text(
        document.paragraphs[0],
        f"中图分类号：{CLASSIFICATION_NO}",
        east_asia="宋体",
        ascii_font="Times New Roman",
        size=Pt(12),
    )


def load_student_metadata() -> dict[str, str]:
    report = Document(str(find_report_path()))
    table = report.tables[0]
    return {
        "student_name": table.rows[0].cells[1].text.strip(),
        "major_class": table.rows[0].cells[3].text.strip(),
        "student_id": table.rows[0].cells[5].text.strip(),
    }


def load_report_references() -> list[str]:
    return THESIS_REFERENCES.copy()


def configure_body_section(section) -> None:
    section.top_margin = Cm(3)
    section.bottom_margin = Cm(3)
    section.left_margin = Cm(2.75)
    section.right_margin = Cm(2.75)
    section.header_distance = Cm(2)
    section.footer_distance = Cm(2.5)
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    header_para = section.header.paragraphs[0]
    set_paragraph_text(
        header_para,
        THESIS_TITLE,
        east_asia="宋体",
        ascii_font="Times New Roman",
        size=Pt(10.5),
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
    )
    footer_para = section.footer.paragraphs[0]
    remove_runs(footer_para)
    add_page_number(footer_para)
    restart_page_numbering(section, 1)


def build_manuscript() -> list[dict]:
    chapters: list[dict] = []
    chapters.append(
        {
            "title": "引言",
            "sections": [
                {
                    "title": "研究背景",
                    "paragraphs": [
                        "考勤管理是企业日常运营中的基础环节，直接关系到岗位履约、薪酬核算与人力资源配置的准确性。传统办公室考勤方式主要依赖指纹打卡、纸质签到、刷卡门禁或人工核对，这类方案虽然部署成本较低，但在实际使用过程中往往存在代打卡、设备接触频繁、统计效率低、异常状态难以追溯等问题。随着企业数字化转型不断深化，考勤系统已经不再只是简单记录上下班时间的工具，而是逐渐成为连接身份认证、业务流程管理与数据分析的重要基础设施。",
                        "深度学习驱动的人脸识别技术为办公室考勤的智能化升级提供了新的实现路径。与口令、卡片和接触式生物特征相比，人脸图像采集自然、交互门槛低，适合在办公大厅、楼层前台和门禁终端等场景中快速完成身份确认。宋锋、李碧月围绕深度卷积神经网络在人脸识别中的应用进行了研究，指出深层特征表示能够显著增强复杂背景下的身份区分能力，为面向真实场景的人脸识别系统奠定了理论基础[1]。",
                        "不过，办公室场景并不是标准化实验环境，识别精度受到光照方向、人员姿态、摄像头分辨率、面部遮挡以及瞬时通行密度等多种因素影响。尤其在员工佩戴口罩、眼镜、帽子，或者处于侧脸、逆光和多人同时进入画面的条件下，系统需要兼顾鲁棒性与实时性。王宣淋、孙丰菊在遮挡人脸识别研究中指出，遮挡与局部缺失会直接削弱模型对身份特征的完整表达能力，因此必须在算法选型、阈值设置和样本构建环节进行针对性设计[2]。基于这一认识，本文以办公室日常打卡流程为背景，完成了一套可运行、可验证、可扩展的人脸考勤原型系统。"
                    ]
                },
                {
                    "title": "国内外研究现状",
                    "paragraphs": [
                        "国内研究首先集中在基础识别理论与复杂场景适应能力的提升。宋锋、李碧月从深度卷积神经网络的角度分析了人脸识别中的特征提取问题，说明深层特征表达对提升身份区分能力具有重要意义[1]。王宣淋、孙丰菊围绕遮挡条件下的人脸识别展开研究，指出遮挡会破坏关键纹理信息并降低模型稳定性[2]。崔宁则从软件设计与工程实现角度讨论了人脸识别系统的模块划分、业务流程和落地方式，强调算法能力必须与系统架构协同设计[3]。韩加亮、王鑫远、张守杰通过引入迁移学习和SENet机制提升有限样本条件下的人脸识别效果，证明注意力机制对关键特征建模具有积极作用[4]。党彦龙、张海明、沈秋君等把检测网络与识别网络进行协同优化，体现了复杂场景下检测与判别一体化的发展趋势[5]。",
                        "在应用研究与系统实现方面，国内学者进一步把人脸识别技术与具体业务场景结合起来。胡亚洲、周亚丽、张奇志通过实验研究验证了深度学习方法在识别精度和误识别率控制上的优势[6]。张晓林、范宇、刘惟锦、王春华提出证件照识别方法并利用深度特征实现更稳定的身份映射[7]。王治强、孙晓东、杨永、孙鹏把人脸识别算法用于考勤系统，说明该技术已经具备较强的业务适配能力[8]。赖心瑜、陈思、严严等对人脸属性识别方法进行了综述，拓展了人脸分析任务的研究边界[9]。张庆辉、张媛、张梦雅对遮挡人脸识别研究进展进行了归纳，指出复杂遮挡、低质量样本和跨场景泛化仍是需要持续突破的方向[10]。",
                        "国外研究起步更早，已经形成从深度特征学习到检测对齐再到损失函数优化的完整技术链条。Taigman等提出DeepFace模型，在人脸验证任务中显著提升了深度学习方法的实用价值[11]。Schroff等提出FaceNet，将身份识别转化为嵌入空间中的距离度量问题，为开放集识别和模板库扩展提供了重要方法[12]。Zhang等提出MTCNN，实现了人脸检测与关键点定位的联合处理，在工程应用中具有很高的普适性[13]。Deng等提出ArcFace损失，通过角度间隔约束增强了特征判别能力[14]；随后又提出RetinaFace，在复杂光照、姿态变化和小目标条件下进一步提高了检测与对齐精度[15]。综合来看，国内外研究已经为办公室考勤场景中的身份确认、数据采集和系统实现提供了较为扎实的技术基础，但如何在实时性、鲁棒性和工程维护成本之间取得平衡，仍然是实际系统设计中的关键问题。"
                    ]
                },
                {
                    "title": "研究内容与研究目标",
                    "paragraphs": [
                        "围绕办公室日常考勤的业务需求，本文的核心工作包括四个方面。第一，梳理系统的业务流程与功能边界，将系统拆分为前端展示层、业务服务层、AI识别层和数据存储层，并明确每一层的职责划分。第二，基于 OpenCV 提供的人脸检测与特征提取模型完成识别服务，实现图像解码、人脸检测、人脸对齐、特征提取和相似度计算。第三，采用 FastAPI 构建业务后端，实现管理员登录、部门管理、员工管理、人脸注册、正式打卡、考勤统计、参数配置和日志审计等接口。第四，采用 Vue 3 与 Element Plus 构建管理后台及公开打卡终端，完成数据展示、参数调整与报表可视化。",
                        "本文希望达到的研究目标可以概括为以下几点：一是实现办公室场景下的非接触式身份认证和自动考勤记录，减少传统代打卡与人工统计带来的管理误差；二是保证系统具备较好的业务完整性，不仅能够识别人脸，而且能够围绕上班、下班、迟到、早退和重复打卡等结果完成自动判定；三是通过可视化报表和审计日志提升系统的可解释性，使管理员能够追溯关键操作和异常记录；四是通过对识别接口和统计接口进行实测，给出具有参考意义的性能数据，为后续扩展与优化提供依据。本文的系统技术路线如图1-1所示。"
                    ],
                    "figure": ("fig1-1-tech-route.png", "图1-1 系统技术路线图", 15.2)
                },
                {
                    "title": "论文结构安排",
                    "paragraphs": [
                        "全文共分为六章。第一章介绍系统研究背景、相关研究现状以及本文拟解决的问题。第二章阐述系统实现所依赖的深度学习、人脸检测、人脸特征表示、相似度计算和前后端协同等关键技术。第三章围绕业务需求、系统可行性、总体架构和部署拓扑展开总体设计。第四章说明系统的数据库结构、前端页面、后端接口、识别服务以及数据安全机制。第五章给出功能验证、接口性能和安全性测试结果，并对测试现象进行分析。第六章总结本文完成的工作，归纳当前系统的不足，并对后续优化方向进行展望。"
                    ]
                }
            ]
        }
    )
    chapters.append(
        {
            "title": "相关理论与关键技术",
            "sections": [
                {
                    "title": "深度学习与卷积神经网络",
                    "paragraphs": [
                        "深度学习的核心思想是在多层非线性映射过程中自动学习数据的层次化表示。对于图像类任务而言，卷积神经网络能够通过局部感受野、权值共享和多层特征叠加，从边缘、纹理逐步抽象出更高层的语义结构，因此在目标检测、人脸识别和图像分类等任务中表现突出。人脸图像具有较为稳定的几何结构，但不同个体之间的差异往往体现为细微的纹理、轮廓和局部区域变化，卷积网络恰好适合提取这类高区分度特征[1]。",
                        "从系统实现角度看，深度学习并不意味着必须从零开始训练大型模型。对于原型系统，直接采用经过充分训练的预训练模型往往更具工程可行性。一方面可以避免长时间训练和大规模样本采集带来的成本压力，另一方面也能借助成熟模型在公开数据集上的泛化能力快速完成验证。本文采用的 YuNet 与 SFace 模型均以轻量化推理为目标，适合部署在普通办公电脑上执行本地或局域网识别任务。",
                        "卷积神经网络在特征提取阶段重点关注空间邻域内的关联关系，而在识别任务中，输出层通常不直接给出固定类别，而是生成具有判别能力的特征向量，再通过距离度量或相似度函数完成身份判断。这种表征方式使系统能够适应“新增人员注册”场景，即注册阶段只需生成并保存该员工的人脸特征，识别阶段再与库中向量逐一比对，不必每次修改身份库都重新训练整个模型。"
                    ]
                },
                {
                    "title": "人脸检测与对齐技术",
                    "paragraphs": [
                        "人脸检测是识别链路中的第一步，目标是在原始画面中准确定位人脸区域，为后续特征提取提供有效输入。办公室考勤场景中，摄像头视野内不仅包含人脸，还包含背景、墙面、门框、工位设备和其他人员，因此检测模型需要在复杂背景中保持较强的目标定位能力。检测结果通常以边界框、关键点和质量评分的形式输出，其中质量评分可以作为后续是否继续执行特征提取的重要依据。",
                        "人脸对齐的意义在于减少姿态差异对识别结果的干扰。当员工以轻微侧脸、仰视或低头方式进入画面时，即使边界框检测正确，直接提取特征也可能因为五官位置偏移而降低匹配稳定性。对齐过程通过关键点定位和几何变换把面部区域校正到统一的姿态范围内，使得不同采样时刻的人脸特征具有更好的一致性。遮挡识别研究表明，只要尽量保证未被遮挡区域在统一坐标系下保持稳定，模型就更容易捕捉真正的身份信息[2]。"
                    ]
                },
                {
                    "title": "人脸特征表示与相似度计算",
                    "paragraphs": [
                        "人脸识别服务在本文中输出 128 维特征向量，该向量经过归一化处理后用于表达个体身份特征。与传统使用灰度值或局部纹理手工特征的方法相比，深度学习生成的嵌入向量能够把多维身份信息压缩到较小的向量空间内，在保持判别性的同时兼顾计算效率。对于考勤系统而言，向量化表示最大的优势在于可扩展性较强，系统新增员工后只需把新向量入库即可完成身份库扩展。",
                        "在识别阶段，本文采用余弦相似度衡量当前采集特征与已登记模板之间的接近程度。余弦相似度的取值范围便于设置业务阈值，且对向量长度变化不敏感，适合归一化后的特征比对。系统把相似度阈值做成可配置参数，管理员可以结合实际光照条件、摄像头位置和误识情况进行调整。迁移学习与注意力机制研究说明，合理的特征表示必须与任务场景结合考虑，阈值设置同样需要通过实际样本反复校验[4]。"
                    ]
                },
                {
                    "title": "前后端分离与服务化实现思路",
                    "paragraphs": [
                        "为了兼顾界面交互体验与业务维护性，本文采用前后端分离的系统实现方式。前端负责摄像头采集、列表展示、表单录入、统计图表绘制和参数操作；后端负责认证授权、规则计算、数据库读写和报表导出；AI 服务则专门处理与图像分析相关的任务。这样的设计使业务规则和视觉推理相互解耦，一方面便于单独替换识别模型，另一方面也方便后续把系统改造为局域网多终端部署模式。",
                        "在技术栈选型上，前端使用 Vue 3、Pinia、Vue Router、Element Plus 与 ECharts 组合，后端使用 FastAPI、SQLAlchemy、Pydantic 和 JWT 机制，识别服务使用 OpenCV 推理框架。为了降低原型系统部署门槛，数据存储采用 SQLite 数据库，人脸模板向量经过 Fernet 加密后再写入数据库。系统关键技术及其作用如表2-1所示。"
                    ],
                    "table": {
                        "caption": "表2-1 系统关键技术及其作用",
                        "headers": ["技术", "实现方式", "在系统中的作用"],
                        "rows": [
                            ["Vue 3", "组合式前端框架", "实现登录、员工管理、报表展示和打卡终端页面"],
                            ["Element Plus", "UI 组件库", "提供表单、表格、对话框和描述列表等交互组件"],
                            ["ECharts", "可视化库", "绘制日报、月报以及统计分析图表"],
                            ["FastAPI", "Python Web 框架", "实现 REST 接口、参数校验和后端服务组织"],
                            ["SQLAlchemy", "ORM 框架", "管理部门、员工、考勤记录和系统参数等数据表"],
                            ["OpenCV YuNet", "人脸检测模型", "完成边界框定位、质量评分和多脸场景筛选"],
                            ["OpenCV SFace", "人脸特征模型", "输出归一化特征向量并支持相似度比对"],
                            ["SQLite + Fernet", "轻量存储与加密", "保存业务数据和加密后的人脸特征模板"]
                        ]
                    }
                }
            ]
        }
    )
    chapters.append(
        {
            "title": "系统需求分析与总体设计",
            "sections": [
                {
                    "title": "业务需求分析",
                    "paragraphs": [
                        "办公室考勤系统的核心目标是让员工在尽量少干预的前提下完成身份确认和上下班记录。围绕这一目标，系统首先需要具备基础的人事信息维护能力，包括部门信息管理、员工档案管理以及管理员登录认证。只有先建立组织结构与员工编号，识别结果才能准确映射到真实业务对象。与此同时，系统还需要为新员工提供人脸注册能力，保证每位员工至少拥有一份可用的人脸模板。",
                        "在打卡流程方面，系统不能只做“识别到某个人”的简单提示，而应围绕真实考勤场景形成完整闭环。本文把打卡结果划分为正常上班、正常下班、迟到、早退和重复打卡等类型，并通过考勤规则参数控制各类阈值。这样一来，管理者无需人工核算时间差，只需在后台查看最终判定结果和统计报表即可了解出勤状态。",
                        "在管理决策方面，系统还应提供日报、月报和审计日志。日报用于查看当天的打卡总量及异常情况，月报用于统计不同员工的迟到次数和准时次数，审计日志则记录登录、部门操作、员工操作和人脸注册等关键行为。对于原型系统而言，这些模块虽然不一定完全覆盖企业生产环境，但已经能够支撑办公室考勤业务的主要流程。"
                    ]
                },
                {
                    "title": "非功能需求与可行性分析",
                    "paragraphs": [
                        "非功能需求主要体现在实时性、稳定性、可维护性和安全性四个方面。实时性要求系统在员工面对摄像头时能够快速给出识别反馈，避免因等待过长影响通行体验；稳定性要求系统在多次连续打卡和持续运行状态下保持接口响应正常；可维护性要求前后端职责清晰、路由结构规范、数据库表关系明确；安全性要求管理员接口不可在未登录状态下访问，密码不能明文保存，人脸特征模板也不能以可直接读取的形式存储。",
                        "从技术实现角度看，项目采用的技术栈均为成熟开源方案。FastAPI 适合快速构建参数清晰、文档规范的后端接口；Vue 3 与 Element Plus 能够在较短周期内完成后台管理页面；OpenCV 提供的 YuNet 与 SFace 模型经过 ONNX 形式封装，便于直接在普通 Windows 办公环境中部署。再加上现有项目已经完成登录、部门管理、员工管理、人脸注册、打卡识别和报表接口，因此继续扩展到完整论文验证具有较高可行性。",
                        "从运行成本角度看，本文使用 SQLite 进行本地持久化存储，不依赖额外数据库服务即可完成原型验证；识别模型文件存放在独立目录中，服务启动时自动检查并下载模型，降低了环境配置难度；前端支持本地开发服务器和生产构建输出，便于演示与答辩展示。因此，无论是实验复现还是后续功能完善，本系统都具备较好的工程可操作性。"
                    ]
                },
                {
                    "title": "系统总体架构设计",
                    "paragraphs": [
                        "为使系统结构清晰、职责边界明确，本文将整套系统划分为四个层次。前端展示层直接面向管理员与员工终端，负责摄像头采集、页面展示和交互提交；业务服务层负责权限控制、业务规则、报表统计和日志审计；AI 识别层负责从图像中提取可判别的人脸特征；数据存储层负责保存部门、员工、模板、记录和配置参数。四层之间通过 HTTP 接口和数据库持久化完成协同，从而形成既松耦合又可追踪的业务链路。系统总体架构如图3-1所示。"
                    ],
                    "figure": ("fig3-1-system-architecture.png", "图3-1 系统总体架构图", 15.5)
                },
                {
                    "title": "考勤业务流程设计",
                    "paragraphs": [
                        "在业务流程设计中，本文把识别与打卡拆分为两个接口：识别预览接口用于快速返回当前图像中的身份匹配结果，正式打卡接口则在识别成功后执行规则判定与记录写入。这样的拆分设计有两个好处：一是前端可以先显示识别结果，让员工确认身份再正式提交；二是后端能够把识别耗时与考勤判定逻辑解耦，便于后续分别优化。",
                        "正式打卡流程中，系统先调用识别服务提取当前人脸特征，再遍历模板库计算相似度并选取最优匹配项。当匹配成功且高于阈值时，系统读取当前有效考勤规则，结合当天已有记录确定本次属于上班打卡、下班打卡还是额外打卡，再通过上下班时间阈值给出迟到、早退或正常结果。若匹配失败，则直接返回无匹配人员提示，不写入考勤记录。考勤识别业务流程如图3-2所示。"
                    ],
                    "figure": ("fig3-2-attendance-flow.png", "图3-2 考勤识别业务流程图", 15.4)
                },
                {
                    "title": "功能模块划分",
                    "paragraphs": [
                        "结合实际业务与代码结构，系统可以划分为认证授权、部门管理、员工管理、人脸注册、考勤处理、统计报表和参数配置七个核心模块。各模块之间通过统一接口通信，既保证了前端页面的独立性，也便于后端服务按照业务边界组织代码。功能模块划分如表3-1所示。"
                    ],
                    "table": {
                        "caption": "表3-1 系统功能模块划分",
                        "headers": ["模块名称", "核心功能", "对应实现位置"],
                        "rows": [
                            ["认证授权", "管理员登录、退出、身份校验", "backend/app/api/routes/auth.py"],
                            ["部门管理", "部门增删改查与状态维护", "backend/app/api/routes/departments.py"],
                            ["员工管理", "员工档案维护、列表查询、状态控制", "backend/app/api/routes/employees.py"],
                            ["人脸注册", "模板生成、查询、更新、删除", "backend/app/api/routes/faces.py"],
                            ["考勤处理", "识别预览、正式打卡、记录查询", "backend/app/api/routes/attendance.py"],
                            ["统计报表", "日报、月报和 CSV 导出", "backend/app/api/routes/reports.py"],
                            ["参数配置", "识别阈值维护与系统配置读取", "backend/app/api/routes/settings.py"]
                        ]
                    }
                },
                {
                    "title": "系统部署拓扑",
                    "paragraphs": [
                        "原型系统采用浏览器 + 后端服务 + AI 服务的轻量化部署方式。浏览器终端通过局域网访问前端页面，并向 FastAPI 后端发送业务请求；后端在需要时再向 AI 服务发起特征提取请求；数据库和模型文件均保存在本地目录下。该结构既满足本机演示要求，也便于未来把前端、后端和识别服务拆分到不同设备上。系统部署拓扑如图3-3所示。"
                    ],
                    "figure": ("fig3-3-deployment-topology.png", "图3-3 系统部署拓扑图", 15.5)
                }
            ]
        }
    )
    chapters.append(
        {
            "title": "系统详细设计与关键实现",
            "sections": [
                {
                    "title": "数据库设计",
                    "paragraphs": [
                        "数据库是连接识别结果与考勤业务的关键枢纽。本文在原型实现阶段使用 SQLite 构建本地数据库，既方便单机运行，又能够完整验证部门、员工、人脸模板、考勤记录和系统参数之间的关系。数据库当前包含 department、employee、user_account、face_profile、attendance_rule、attendance_record、device、operation_log 和 system_config 九张核心表。它们共同覆盖了组织结构、身份模板、业务规则、日志审计和参数配置等需求。核心数据表关系如图4-1所示。"
                    ],
                    "figure": ("fig4-1-database-er.png", "图4-1 核心数据表关系图", 15.2)
                },
                {
                    "title": "核心数据表说明",
                    "paragraphs": [
                        "在九张核心表中，department 与 employee 负责描述组织结构与人员信息，user_account 保存管理员登录账户，face_profile 保存加密后的人脸特征模板，attendance_rule 保存考勤时间阈值，attendance_record 保存每次打卡的最终判定结果，operation_log 负责审计敏感操作，system_config 用于保存识别阈值等系统参数。表4-1给出了各核心数据表的主要作用。"
                    ],
                    "table": {
                        "caption": "表4-1 核心数据表设计说明",
                        "headers": ["数据表", "关键字段", "业务作用"],
                        "rows": [
                            ["department", "id、name、leader、status", "维护部门基础信息与组织结构"],
                            ["employee", "employee_no、name、department_id、status", "维护员工基础档案并关联部门"],
                            ["user_account", "username、password_hash、role", "实现管理员登录与权限识别"],
                            ["face_profile", "employee_id、feature_vector、quality_score", "保存加密后的人脸模板和样本质量"],
                            ["attendance_rule", "on_duty_time、off_duty_time、late_threshold_minutes", "定义考勤判定规则"],
                            ["attendance_record", "record_date、check_type、result_type、similarity_score", "保存正式打卡记录和识别相似度"],
                            ["operation_log", "module、action、detail、created_at", "记录关键业务操作和审计信息"],
                            ["system_config", "config_key、config_value", "保存识别阈值等可配置参数"]
                        ]
                    }
                },
                {
                    "title": "前端页面实现",
                    "paragraphs": [
                        "前端采用 Vue 3 组合式 API 进行开发，整体页面通过路由划分为登录页、仪表盘、部门管理、员工管理、人脸注册、考勤终端、考勤记录、统计报表和系统设置等多个视图。公共布局组件负责导航栏与容器区域的统一展示，各页面通过 axios 统一调用后端接口。为了降低页面之间的状态耦合，认证状态使用 Pinia 管理，并在路由守卫中完成初始化与登录校验。",
                        "仪表盘页面聚合了今日考勤概览、员工总数、部门数量、最近打卡记录和系统参数等信息，能够帮助管理员在进入后台后快速掌握系统当前状态。公开打卡终端页面则重点面向考勤入口场景，提供摄像头预览、识别预览与正式打卡按钮，并在识别后展示员工姓名、工号、相似度、质量评分和判定结果。统计报表页面使用 ECharts 绘制月度柱状图并支持 CSV 导出，使图形展示与数据下载能力统一集成到后台中。"
                    ]
                },
                {
                    "title": "后端接口实现",
                    "paragraphs": [
                        "后端以 FastAPI 为核心框架，在应用启动时自动完成数据库初始化与基础数据播种。API 路由层按照业务边界划分为 auth、departments、employees、faces、attendance、reports 和 settings 七个子模块，再统一挂载到 /api/v1 前缀下。这样的路由组织方式与前端页面结构保持一致，便于联调和维护。",
                        "认证模块通过 JWT 方式实现登录凭证发放与解析，只有携带有效令牌的管理员用户才可以访问员工管理、记录查询、报表统计和参数配置等接口。员工管理接口负责基础档案的增删改查，人脸注册接口负责模板的创建、更新与删除，考勤接口负责识别预览、正式打卡和记录查询，报表接口负责日报统计、月报汇总及 CSV 导出，参数接口负责识别阈值读取与更新。主要业务接口如表4-2所示。",
                        "为了提升代码可维护性，后端把人脸识别比对和考勤规则判定逻辑下沉到 attendance_service 中实现。该服务先调用 AI 客户端获取当前图像的人脸特征，再读取全部模板向量计算余弦相似度并选取最优匹配员工。当相似度高于阈值时，系统继续读取当天已有记录和当前启用规则，自动决定本次 check_type 属于上班还是下班，再据此推导 result_type 为准时、迟到或早退。整个流程与路由层解耦，使得后续替换模型或新增规则时无需大范围修改 API 层代码。"
                    ],
                    "table": {
                        "caption": "表4-2 主要业务接口设计",
                        "headers": ["接口路径", "请求方式", "功能说明", "权限要求"],
                        "rows": [
                            ["/api/v1/auth/login", "POST", "管理员登录并获取访问令牌", "公开访问"],
                            ["/api/v1/auth/me", "GET", "获取当前登录用户信息", "管理员"],
                            ["/api/v1/employees", "GET/POST", "员工列表查询与新增", "管理员"],
                            ["/api/v1/faces/register", "POST", "为员工注册人脸模板", "管理员"],
                            ["/api/v1/attendance/recognize", "POST", "执行识别预览，不写入记录", "公开访问"],
                            ["/api/v1/attendance/check-in", "POST", "执行正式打卡并写入记录", "公开访问"],
                            ["/api/v1/attendance/records", "GET", "查询考勤明细", "管理员"],
                            ["/api/v1/reports/monthly", "GET", "查询月度汇总报表", "管理员"],
                            ["/api/v1/reports/export", "GET", "导出月度 CSV 报表", "管理员"],
                            ["/api/v1/settings/{config_key}", "PUT", "更新系统参数", "管理员"]
                        ]
                    }
                },
                {
                    "title": "AI 识别服务实现",
                    "paragraphs": [
                        "AI 服务采用独立 FastAPI 应用进行封装，核心入口为 /v1/extract 接口。该接口接收前端或后端转发的 base64 图像数据，先完成图像解码，再由 YuNet 检测器定位人脸，随后使用 SFace 模型进行对齐裁剪和特征提取。当前模型输出 128 维归一化特征向量、质量评分、边界框坐标与模型版本信息，其中质量评分和 face_count 可用于前端显示和后端筛选。",
                        "与把视觉逻辑直接写在业务后端中的方式相比，独立 AI 服务更利于后续扩展。若后期需要替换为其他人脸检测模型或增加活体检测模块，只需在 AI 服务内部调整即可，业务后端仍然只关心“输入图像、输出特征”这一稳定接口。由于模型文件采用 ONNX 格式，服务在启动时会自动检查本地目录中是否存在所需模型，不存在时再从官方地址下载，从而减少人工部署步骤。"
                    ]
                },
                {
                    "title": "数据安全与审计实现",
                    "paragraphs": [
                        "办公室考勤系统涉及管理员账户信息、员工身份信息和人脸特征模板，因此数据安全设计必须贯穿整个实现过程。本文在账户层面使用密码哈希存储，避免口令明文落库；在人脸模板层面使用 Fernet 对特征向量进行对称加密，再以字符串形式保存到 face_profile 表中；在接口层面通过 HTTP Bearer 与 JWT 解析机制保护管理员接口；在业务审计层面通过 operation_log 表记录关键操作的模块、动作、请求地址和详细说明，保证后台重要行为可追溯。",
                        "这种设计使系统即使在原型阶段，也能够体现基本的隐私保护与安全治理思路。员工原始图像默认不长期保存，数据库中只保留加密后的特征模板与必要的质量评分信息；管理员未登录时无法直接调用员工列表、记录查询和设置接口；错误口令登录会被明确拒绝。通过上述措施，系统在可用性与安全性之间取得了较为均衡的实现效果。"
                    ]
                }
            ]
        }
    )
    chapters.append(
        {
            "title": "系统实现与功能测试",
            "sections": [
                {
                    "title": "系统实现",
                    "paragraphs": [
                        "管理员在首次使用本系统时，需要先进入登录界面并输入账号与密码完成身份验证。本系统默认管理员账号为 admin，默认密码为 admin123。登录成功后，系统会跳转到后台工作台页面，管理员可以在统一入口下继续完成部门维护、员工建档、人脸注册、考勤识别、记录查询、统计报表和参数配置等业务操作。若现场只需要进行刷脸打卡，也可以直接通过登录页提供的“打开打卡终端”入口进入公开打卡页面。",
                        "系统后台整体采用左侧导航菜单加右侧业务工作区的布局方式。左侧菜单栏包含概览、部门管理、员工管理、人脸注册、考勤终端、打卡记录、统计报表和系统设置等模块，右侧区域用于展示统计卡片、员工列表、表单录入界面和识别结果信息。管理员进入概览页后，可以快速查看今日打卡总数、准时、迟到、早退和重复打卡等概览指标，从而及时掌握系统运行情况。",
                        "在考勤终端页面中，系统调用摄像头实时采集当前画面，用户可以先执行“仅识别预览”，查看员工姓名、工号、相似度、质量分数以及预计判定结果，再根据识别情况选择“正式打卡”写入考勤记录。统计报表页面支持按照年份和月份查询月度结果，并通过柱状图和明细表展示准时、迟到和早退情况，同时提供 CSV 导出功能，便于后续归档和管理分析。系统月度考勤统计效果如图5-1所示。"
                    ],
                    "figure": ("fig5-1-monthly-summary.png", "图5-1 系统月度考勤统计结果", 15.5)
                },
                {
                    "title": "系统各模块功能测试",
                    "paragraphs": [
                        "管理员登录功能测试时，在登录界面输入系统预置账号 admin 和密码 admin123，单击“进入系统”按钮后，系统能够正确发放访问令牌并跳转到后台工作台页面。若用户名或密码输入错误，前端界面会弹出错误提示信息，后端接口返回 401 状态码。测试结果表明，管理员登录与身份校验流程完整，能够满足后台管理页面的访问控制要求。",
                        "员工信息维护功能测试时，管理员在员工管理页面点击“新增员工”按钮，录入员工工号、姓名、部门、岗位、电话、入职日期和在职状态等信息后提交表单，数据能够立即写入数据库并同步显示在员工列表中；对既有员工执行编辑与删除操作时，页面展示结果和数据库持久化结果能够保持一致，说明系统已经具备较稳定的基础档案建档与维护能力。",
                        "人脸注册功能测试时，管理员先在注册页面选择目标员工，再通过摄像头采集当前人脸图像，系统调用 /faces/register 接口生成特征模板，并返回质量分数和特征版本信息。当前演示数据中的 3 名员工均已完成模板录入，质量分数约在 0.909 至 0.923 之间，说明在现有办公环境光照条件下，系统能够较稳定地完成人脸模板采集与保存。",
                        "实时识别与正式打卡功能测试时，用户在考勤终端打开摄像头后先执行识别预览，系统返回是否匹配成功、员工姓名、员工工号、相似度和质量分数等信息；确认识别结果无误后，再点击“正式打卡”按钮，后端会依据当日已有记录和考勤规则自动判定本次属于上班打卡、下班打卡或重复打卡，并给出准时、迟到或早退结果。以当前演示数据为例，李四的记录中同时出现上班迟到和下班准时结果，说明考勤判定链路能够正常运行。",
                        "考勤记录与统计报表功能测试时，管理员在打卡记录页面按日期查询，可以查看员工工号、姓名、打卡时间、打卡类型、判定结果、相似度和备注等信息；在统计报表页面中，系统能够按所选年月返回月度汇总数据，并生成柱状图、明细表以及 CSV 导出文件。当前演示数据中，样本员工A累计 2 次迟到，张三累计 1 次迟到，李四累计 1 次迟到和 1 次准时，统计结果与数据库中的记录保持一致。",
                        "系统设置功能测试时，管理员可以在系统设置页面读取并修改 recognition_threshold 参数，保存后新的阈值会立即写入 system_config 表并参与后续识别判断。综合以上测试结果可以看出，系统各模块之间的数据流转正常，管理员登录、员工管理、人脸注册、识别打卡、记录查询、报表导出和参数配置等功能均可稳定使用，系统各模块功能测试结果如表5-1所示。"
                    ],
                    "table": {
                        "caption": "表5-1 系统各模块功能测试结果",
                        "headers": ["测试项目", "测试说明", "预期结果", "实际结果"],
                        "rows": [
                            ["管理员登录", "输入 admin/admin123", "返回访问令牌并进入后台", "通过"],
                            ["员工管理", "新增并编辑员工档案", "员工信息正确写入数据库", "通过"],
                            ["人脸注册", "上传图像并生成模板", "保存加密特征向量", "通过"],
                            ["识别预览", "提交图像到 recognize 接口", "返回匹配员工与相似度", "通过"],
                            ["正式打卡", "提交图像到 check-in 接口", "写入记录并返回判定结果", "通过"],
                            ["记录查询", "查询 attendance_record 明细", "正确返回列表数据", "通过"],
                            ["月报查询", "调用 monthly 接口并导出 CSV", "返回统计结果并导出文件", "通过"],
                            ["参数读取", "查询 settings 接口", "返回 recognition_threshold", "通过"]
                        ]
                    }
                },
                {
                    "title": "接口性能测试",
                    "paragraphs": [
                        "为了评估系统在办公原型场景下的响应速度，本文在 Windows 11 本机环境下对日报查询、月报查询、记录查询、员工查询、参数查询和人脸识别接口分别进行了 10 次连续调用，并统计平均耗时、最小耗时和最大耗时。测试设备使用 12th Gen Intel Core i5-12450H 处理器和 16 GB 内存，运行环境包括 Python 3.11.7、FastAPI 0.116.1、SQLAlchemy 2.0.43、OpenCV 4.12.0 以及 Node.js 22.14.0。测试结果显示，除人脸识别接口外，其余常规业务接口平均耗时均控制在 10 ms 以内。",
                        "从具体数据来看，日报查询接口平均耗时为 6.64 ms，月报查询为 6.44 ms，记录查询为 7.21 ms，员工查询为 8.34 ms，参数查询为 6.15 ms，人脸识别接口平均耗时为 67.41 ms。由于识别接口包含图像解码、人脸检测、人脸对齐和特征提取等视觉处理步骤，其耗时明显高于普通业务接口，但 10 次调用结果在 54.64 ms 至 86.42 ms 区间内波动，整体趋势较为平稳，没有出现明显失控增长或长时间阻塞现象。主要接口平均响应时间如图5-2所示，人脸识别接口调用耗时波动如图5-3所示。"
                    ],
                    "figure": ("fig5-2-endpoint-latency.png", "图5-2 主要接口平均响应时间", 15.6),
                    "figure_2": ("fig5-3-recognize-times.png", "图5-3 人脸识别接口10次调用耗时波动", 15.6),
                    "table": {
                        "caption": "表5-2 主要接口性能测试结果",
                        "headers": ["接口名称", "平均耗时/ms", "最小耗时/ms", "最大耗时/ms"],
                        "rows": [
                            ["日报查询", "6.64", "4.97", "10.08"],
                            ["月报查询", "6.44", "5.20", "7.60"],
                            ["记录查询", "7.21", "6.26", "8.24"],
                            ["员工查询", "8.34", "6.89", "10.44"],
                            ["参数查询", "6.15", "5.16", "7.82"],
                            ["人脸识别", "67.41", "54.64", "86.42"]
                        ]
                    }
                },
                {
                    "title": "安全性与可审计性验证",
                    "paragraphs": [
                        "安全性验证主要围绕未登录访问保护、错误口令拦截和人脸模板加密存储三个方面展开。测试结果显示，在未携带访问令牌的情况下，请求 /employees、/attendance/records 和 /settings 等管理员接口均返回 401 状态码；输入错误口令访问登录接口时，同样会被拒绝并返回错误提示；face_profile 表中保存的是长度约 3788 字符的密文向量字符串，而不是可以直接读取的原始特征数组，说明系统已经对人脸模板进行了加密处理。",
                        "可审计性验证主要检查关键业务操作是否会进入日志表并能够用于后续追踪。测试过程中，执行登录、部门变更、员工变更和人脸注册等操作后，operation_log 表均产生了对应记录，其中认证模块日志 11 条、员工模块日志 4 条、部门模块日志 4 条、人脸模块日志 3 条，说明系统能够对关键行为进行较完整的审计留痕。操作日志模块分布如图5-4所示。"
                    ],
                    "figure": ("fig5-4-audit-log-pie.png", "图5-4 操作日志模块分布", 13.8),
                    "table": {
                        "caption": "表5-3 安全性与审计测试结果",
                        "headers": ["测试项目", "测试方法", "期望结果", "实际结果"],
                        "rows": [
                            ["未登录访问保护", "直接访问 /employees、/settings", "返回 401", "通过"],
                            ["错误口令拦截", "使用错误密码访问登录接口", "拒绝登录并返回错误信息", "通过"],
                            ["模板加密存储", "检查 face_profile.feature_vector 字段", "不出现明文向量", "通过"],
                            ["日志审计", "执行登录、建档和注册操作", "operation_log 产生记录", "通过"],
                            ["阈值可配置", "查询 recognition_threshold 参数", "能够读取当前阈值 0.35", "通过"]
                        ]
                    }
                },
                {
                    "title": "本章小结",
                    "paragraphs": [
                        "通过本章对系统实现过程、模块功能、接口性能和安全机制的测试可以看出，本文设计的办公室考勤系统已经能够完成管理员登录、员工建档、人脸模板注册、实时识别、正式打卡、记录查询、统计报表和参数配置等核心业务流程，前端页面、后端接口与 AI 识别服务之间的数据交互稳定，具备较完整的业务闭环。",
                        "与此同时，当前测试仍以小规模样本和单机部署为主，尚未覆盖高并发、多终端接入以及更复杂遮挡与光照条件。后续若要进一步提升系统实用性，还需要扩大测试样本数量，引入更多真实办公室场景数据，并针对连续通行、多人同框和复杂光照环境开展更系统的压力测试与鲁棒性评估。"
                    ]
                }
            ]
        }
    )
    chapters.append(
        {
            "title": "结论与展望",
            "sections": [
                {
                    "title": "研究结论",
                    "paragraphs": [
                        "本文围绕办公室考勤的业务需求，完成了一套基于深度学习人脸识别技术的原型系统设计与实现。系统采用前后端分离架构，使用 Vue 3 构建管理后台与公开打卡终端，使用 FastAPI 构建业务服务和接口路由，使用 OpenCV YuNet 与 SFace 模型实现人脸检测和特征提取，并通过 SQLite、JWT、Fernet 和审计日志机制构建了较为完整的业务链路。通过功能测试和接口性能测试可以看出，系统已经能够支持管理员登录、部门与员工管理、人脸模板注册、识别预览、正式打卡、统计报表和参数配置等核心功能。",
                        "从论文研究目标来看，本文的主要成果体现在三个方面。第一，完成了办公室考勤场景的系统化落地，把人脸识别能力与业务规则、数据存储、日志审计和可视化分析整合到同一系统中。第二，结合实际项目代码，对人脸识别链路、考勤判定逻辑和数据库结构进行了模块化设计，使系统具有较好的可维护性。第三，通过实际接口测试给出了具备参考价值的功能与性能结果，说明本文方案不仅能够识别人脸，而且能够在真实业务流程中产生可用结果。"
                    ]
                },
                {
                    "title": "后续展望",
                    "paragraphs": [
                        "尽管本文已经完成了系统原型和论文验证，但距离面向真实企业环境的大规模应用仍有进一步提升空间。首先，当前系统默认采用单模板比对和顺序遍历的方式进行识别，在员工规模扩大后可能出现模板库检索效率下降的问题，后续可以考虑引入向量索引、缓存机制或更高效的特征检索框架。其次，本文尚未引入活体检测与防攻击机制，未来可以在保持响应速度的前提下加入照片攻击检测、视频回放检测等能力，进一步降低冒用风险。",
                        "此外，当前测试样本规模较小，主要用于原型验证。后续研究可面向复杂办公室环境采集更多授权样本，覆盖弱光、遮挡、多人同框和跨时间段变化等场景，并结合迁移学习或更鲁棒的损失函数继续优化识别性能。同时，还可以把系统进一步与门禁设备、OA 审批流程和薪资结算模块对接，使考勤数据不仅停留在记录层面，而是真正服务于企业数字化管理。"
                    ]
                }
            ]
        }
    )
    return chapters


def add_body_content(document: Document, references: list[str]) -> int:
    manuscript = build_manuscript()
    all_text_parts: list[str] = []

    zh_abstract = (
        "办公室考勤是企业日常管理中使用频率极高的基础业务。传统刷卡、指纹或纸质签到方式在实际应用中容易出现代打卡、统计效率低和数据追溯困难等问题，难以满足现代办公场景对自动化、无接触和可视化管理的需求。本文围绕办公室考勤场景，设计并实现了一套基于深度学习人脸识别技术的原型系统。系统采用前后端分离与识别服务解耦的实现方式，前端基于 Vue 3 构建管理后台和公开打卡终端，后端基于 FastAPI 构建业务接口与规则判定服务，AI 服务基于 OpenCV YuNet 与 SFace 模型完成人脸检测、对齐与特征提取。系统在业务层面覆盖管理员登录、部门管理、员工管理、人脸注册、识别预览、正式打卡、考勤记录查询、日报月报统计和系统参数配置等功能，同时引入 JWT 鉴权、密码哈希、人脸模板加密和操作日志审计等机制以保障数据安全。"
        "本文围绕当前已实现系统开展了功能验证与接口性能测试。测试结果表明，系统能够稳定完成从员工建档到正式打卡的核心流程，日报、月报和 CSV 导出功能均可正常使用；未登录访问后台接口时能够被正确拦截；人脸模板以加密形式写入数据库，关键操作具备日志可追溯性。接口性能测试显示，常规业务接口平均耗时基本控制在 10 ms 以内，人脸识别接口 10 次调用平均耗时约 67.41 ms，能够满足单机办公室场景下的实时反馈需求。研究结果说明，将深度学习人脸识别技术与考勤业务逻辑、数据持久化和可视化报表相结合，能够有效提升考勤管理的自动化和智能化水平。"
    )
    en_abstract = (
        "Attendance management is one of the most frequently used business processes in daily office administration. Traditional approaches such as punch cards, fingerprint devices, and paper-based sign-in sheets often suffer from proxy attendance, low statistical efficiency, and weak traceability. To solve these problems, this thesis designs and implements an office attendance prototype system based on deep learning face recognition technology. The system adopts a decoupled architecture composed of a Vue 3 front end, a FastAPI business back end, and an independent AI recognition service. The AI service uses OpenCV YuNet and SFace models to perform face detection, alignment, and feature extraction. The business layer supports administrator login, department management, employee management, face registration, recognition preview, formal check-in, attendance record query, daily and monthly reports, and parameter configuration."
        " Functional verification and interface performance tests are carried out on the implemented system. The results show that the system can complete the full workflow from employee registration to attendance recording, protect administrator interfaces with token-based authentication, store face templates in encrypted form, and generate auditable operation logs. The average latency of common business interfaces remains below 10 ms, while the face recognition interface averages about 67.41 ms in ten consecutive tests, which is acceptable for a single-terminal office scenario. The study demonstrates that integrating deep learning face recognition with attendance rules, persistent storage, and visual reporting can effectively improve the intelligence, efficiency, and traceability of office attendance management."
    )

    add_center_title(document, "摘  要")
    add_body_paragraph(document, zh_abstract)
    add_body_paragraph(document, "本文在论文写作过程中统一采用顺序编码制引用文献，确保正文中的引文编号与文末参考文献列表保持一致。")
    keyword_para = document.add_paragraph()
    remove_runs(keyword_para)
    key_label = keyword_para.add_run("关键词：")
    set_run_font(key_label, "宋体", "Times New Roman", Pt(12), True)
    key_value = keyword_para.add_run("人脸识别；深度学习；办公室考勤；FastAPI；Vue 3")
    set_run_font(key_value, "宋体", "Times New Roman", Pt(12))
    keyword_para.paragraph_format.line_spacing = Pt(22)

    document.add_page_break()
    add_center_title(document, "Abstract")
    add_english_paragraph(document, en_abstract)
    en_keyword_para = document.add_paragraph()
    remove_runs(en_keyword_para)
    key_label = en_keyword_para.add_run("Key words: ")
    set_run_font(key_label, "Times New Roman", "Times New Roman", Pt(12), True)
    key_value = en_keyword_para.add_run("Face Recognition; Deep Learning; Office Attendance; FastAPI; Vue 3")
    set_run_font(key_value, "Times New Roman", "Times New Roman", Pt(12))
    en_keyword_para.paragraph_format.line_spacing = Pt(22)

    document.add_page_break()
    add_center_title(document, "目  录")
    toc_para = document.add_paragraph()
    add_toc(toc_para)

    body_section = document.add_section(WD_SECTION.NEW_PAGE)
    configure_body_section(body_section)

    all_text_parts.extend([zh_abstract, en_abstract])

    for chapter_index, chapter in enumerate(manuscript, start=1):
        chapter_heading = f"{chapter_index} {chapter['title']}"
        add_chapter_heading(document, chapter_heading)
        all_text_parts.append(chapter_heading)
        for section_index, section in enumerate(chapter["sections"], start=1):
            section_heading = f"{chapter_index}.{section_index} {section['title']}"
            add_section_heading(document, section_heading)
            all_text_parts.append(section_heading)
            subtitles = SECTION_SUBTITLES.get(section["title"], [])
            for paragraph_index, paragraph in enumerate(section["paragraphs"], start=1):
                if subtitles:
                    subtitle_index = min(paragraph_index - 1, len(subtitles) - 1)
                    subtitle = f"{chapter_index}.{section_index}.{paragraph_index} {subtitles[subtitle_index]}"
                    add_subsection_heading(document, subtitle)
                    all_text_parts.append(subtitle)
                add_body_paragraph(document, paragraph)
                all_text_parts.append(paragraph)
            if "figure" in section:
                add_figure(document, *section["figure"])
                all_text_parts.append(section["figure"][1])
            if "figure_2" in section:
                add_figure(document, *section["figure_2"])
                all_text_parts.append(section["figure_2"][1])
            if "table" in section:
                add_table(document, section["table"]["caption"], section["table"]["headers"], section["table"]["rows"])
                all_text_parts.append(section["table"]["caption"])
                all_text_parts.extend("".join(row) for row in section["table"]["rows"])

    add_center_title(document, "参考文献")
    for index, item in enumerate(references, start=1):
        paragraph = document.add_paragraph()
        set_paragraph_text(paragraph, f"[{index}] {item}", first_line_indent=False)
        all_text_parts.append(item)

    add_chapter_heading(document, "附  录")
    add_section_heading(document, "附录A 主要接口与部署说明")
    appendix_text = (
        "本系统前端页面主要包括登录页、仪表盘、员工管理页、部门管理页、人脸注册页、考勤终端页、考勤记录页、统计报表页和系统设置页。"
        "后端核心接口包括 /auth/login、/employees、/faces/register、/attendance/recognize、/attendance/check-in、/attendance/records、/reports/monthly、/reports/export 与 /settings。"
        "部署时需要保证前端、后端和 AI 服务的地址配置一致，其中前端默认访问 http://127.0.0.1:8000/api/v1，AI 服务默认运行在 http://127.0.0.1:8001/v1。模型文件目录默认位于 D:/office-attendance-models。"
    )
    add_body_paragraph(document, appendix_text)
    add_table(
        document,
        "表A-1 核心部署路径说明",
        ["项目", "默认位置或地址", "说明"],
        [
            ["前端服务", "http://127.0.0.1:5173", "管理后台与公开终端页面"],
            ["后端服务", "http://127.0.0.1:8000/api/v1", "业务接口与统计服务"],
            ["AI 服务", "http://127.0.0.1:8001/v1", "人脸检测与特征提取接口"],
            ["数据库文件", "backend/attendance.db", "SQLite 持久化存储"],
            ["模型目录", "D:/office-attendance-models", "YuNet 与 SFace ONNX 文件目录"]
        ],
    )
    all_text_parts.append(appendix_text)

    add_center_title(document, "致  谢")
    acknowledgement = (
        "在本系统的设计、实现与论文整理过程中，我进一步体会到工程实践与理论学习相互促进的重要性。"
        "本课题的完成离不开学校提供的学习环境、课程训练和实验条件，也离不开老师在系统设计思路、论文结构安排和写作规范方面给予的耐心指导。"
        "同时，项目从代码实现到功能联调的每一步，也让我对软件工程方法、深度学习应用和系统化思维有了更加扎实的理解。"
        "在此，谨向所有在学习和实践过程中给予帮助与支持的老师、同学和家人表示诚挚感谢。"
    )
    add_body_paragraph(document, acknowledgement)
    all_text_parts.append(acknowledgement)

    return len(re.sub(r"\s+", "", "".join(all_text_parts)))


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    metadata = load_student_metadata()
    references = load_report_references()
    template_path = find_template_path()
    document = Document(str(template_path))

    set_cover_fields(document, metadata)
    remove_content_after_paragraph(document, 49)
    total_chars = add_body_content(document, references)
    document.save(str(OUTPUT_DOCX))

    stats = {
        "student_name": metadata["student_name"],
        "student_id": metadata["student_id"],
        "major_class": metadata["major_class"],
        "college": COLLEGE_NAME,
        "title": THESIS_TITLE,
        "reference_count": len(references),
        "body_char_count": total_chars,
        "template": template_path.name,
        "report": find_report_path().name,
        "chart_source": CHART_SOURCE_PATH.name,
        "output_docx": OUTPUT_DOCX.name,
    }
    WORD_STATS.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
