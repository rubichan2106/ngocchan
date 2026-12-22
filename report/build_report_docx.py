import pathlib
from docx import Document
from docx.shared import Cm, Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

BASE_DIR = pathlib.Path(__file__).resolve().parent
FIG_DIR  = BASE_DIR / 'figures'
OUT_DOCX = BASE_DIR / 'Bao_cao_Mo_phong_Geant4_Phong_cach_ly_I131.docx'

NAVY_HEX   = '1B365D'
SUB_HEX    = '2B547E'
ZEBRA_HEX  = 'F4F7FA'
BORDER_HEX = 'CBD5E1'
NAVY_RGB   = RGBColor(0x1B, 0x36, 0x5D)
DARK_RGB   = RGBColor(0x1E, 0x29, 0x3B)
MUTED_RGB  = RGBColor(0x47, 0x55, 0x69)


# ==============================================================================
# XML Formatting Helpers
# ==============================================================================
def set_cell_shading(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)

def set_cell_margins(cell, top=60, bottom=60, left=90, right=90):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_table_academic_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="10" w:space="0" w:color="{NAVY_HEX}"/>
            <w:bottom w:val="single" w:sz="10" w:space="0" w:color="{NAVY_HEX}"/>
            <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>
            <w:left w:val="none"/>
            <w:right w:val="none"/>
            <w:insideV w:val="none"/>
        </w:tblBorders>
    ''')
    tblPr.append(borders)

def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement('w:cantSplit'))

def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement('w:tblHeader'))

def add_page_number_field(run):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w'))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w'))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w'))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w'))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)

def add_bottom_border_to_para(para, color_hex=NAVY_HEX, sz='8'):
    pPr = para._p.get_or_add_pPr()
    pBdr = parse_xml(f'''
        <w:pBdr {nsdecls("w")}>
            <w:bottom w:val="single" w:sz="{sz}" w:space="4" w:color="{color_hex}"/>
        </w:pBdr>
    ''')
    pPr.append(pBdr)


# ==============================================================================
# High-Level Document Builders
# ==============================================================================
def style_run(run, size=11, bold=False, italic=False, color=DARK_RGB, sup=False, sub=False):
    run.font.name = 'Times New Roman'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color
    if sup:
        run.font.superscript = True
    if sub:
        run.font.subscript = True
    return run

def add_body_para(doc, text, indent=True, space_after=5, bold_prefix=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.18
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.7)
    if bold_prefix:
        style_run(p.add_run(bold_prefix), size=11, bold=True)
    style_run(p.add_run(text), size=11)
    return p

def add_bullet_para(doc, bold_prefix, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(3.5)
    style_run(p.add_run('•  '), size=11, bold=True, color=NAVY_RGB)
    if bold_prefix:
        style_run(p.add_run(bold_prefix), size=11, bold=True)
    style_run(p.add_run(text), size=11)
    return p

def add_h1(doc, title):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(13)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    style_run(p.add_run(title), size=12.5, bold=True, color=NAVY_RGB)
    add_bottom_border_to_para(p, color_hex='CBD5E1', sz='4')
    return p

def add_h2(doc, title):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(3.5)
    p.paragraph_format.keep_with_next = True
    style_run(p.add_run(title), size=11.5, bold=True, color=RGBColor(0x1E, 0x40, 0xAF))
    return p

def add_equation(doc, formula_parts, eq_num):
    """Add centered numbered equation using a clean 2-column borderless table."""
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.columns[0].width = Cm(14.5)
    tbl.columns[1].width = Cm(2.0)

    c0, c1 = tbl.rows[0].cells[0], tbl.rows[0].cells[1]
    set_cell_margins(c0, top=40, bottom=40, left=40, right=40)
    set_cell_margins(c1, top=40, bottom=40, left=20, right=20)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_before = Pt(2)
    p0.paragraph_format.space_after = Pt(2)
    for part in formula_parts:
        # part is tuple: (text, italic, sub, sup)
        txt = part[0]
        it  = part[1] if len(part) > 1 else False
        sb  = part[2] if len(part) > 2 else False
        sp  = part[3] if len(part) > 3 else False
        style_run(p0.add_run(txt), size=11, italic=it, sub=sb, sup=sp)

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p1.paragraph_format.space_before = Pt(2)
    p1.paragraph_format.space_after = Pt(2)
    style_run(p1.add_run(f'({eq_num})'), size=11)

    sp_after = doc.add_paragraph()
    sp_after.paragraph_format.space_before = Pt(0)
    sp_after.paragraph_format.space_after = Pt(3)

def add_table_caption(doc, label, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    style_run(p.add_run(label + ' '), size=10, bold=True, color=NAVY_RGB)
    style_run(p.add_run(text), size=10, italic=True, color=DARK_RGB)

def add_academic_table(doc, headers, rows, col_widths_cm, col_aligns=None, font_size=9.0):
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_academic_borders(tbl)

    # Header row
    hdr_row = tbl.rows[0]
    set_row_header(hdr_row)
    set_row_cant_split(hdr_row)
    for j, htext in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.width = Cm(col_widths_cm[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, NAVY_HEX)
        set_cell_margins(cell, top=75, bottom=75, left=75, right=75)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.08
        style_run(p.add_run(htext), size=font_size, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

    # Data rows
    for i, rdata in enumerate(rows):
        row = tbl.rows[i + 1]
        set_row_cant_split(row)
        is_zebra = (i % 2 == 1)
        is_highlight = False
        if isinstance(rdata, dict):
            vals = rdata['cells']
            is_highlight = rdata.get('highlight', False)
        else:
            vals = rdata

        for j, val in enumerate(vals):
            cell = row.cells[j]
            cell.width = Cm(col_widths_cm[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if is_highlight:
                set_cell_shading(cell, 'E0ECFF')
            elif is_zebra:
                set_cell_shading(cell, ZEBRA_HEX)
            set_cell_margins(cell, top=50, bottom=50, left=75, right=75)
            p = cell.paragraphs[0]
            if col_aligns and j < len(col_aligns):
                p.alignment = col_aligns[j]
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.10
            style_run(p.add_run(str(val)), size=font_size, bold=is_highlight, color=DARK_RGB)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    return tbl

def add_figure(doc, img_filename, label, caption, width_cm=16.0):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(str(FIG_DIR / img_filename), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(8)
    p_cap.paragraph_format.line_spacing = 1.12
    style_run(p_cap.add_run(label + ' '), size=9.8, bold=True, color=NAVY_RGB)
    style_run(p_cap.add_run(caption), size=9.8, italic=True, color=DARK_RGB)


# ==============================================================================
# Build Full Academic Report Document
# ==============================================================================
def build_document():
    doc = Document()

    # Configure A4 page & margins
    sec = doc.sections[0]
    sec.page_width  = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin    = Cm(2.1)
    sec.bottom_margin = Cm(2.1)
    sec.left_margin   = Cm(2.4)
    sec.right_margin  = Cm(2.1)
    sec.different_first_page_header_footer = True

    # Running Header & Footer (pages 2+)
    hdr = sec.header
    p_hdr = hdr.paragraphs[0]
    p_hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    style_run(p_hdr.add_run('Mô phỏng Monte Carlo liều hiệu dụng phòng cách ly I-131 bằng Geant4'),
              size=9, italic=True, color=MUTED_RGB)
    add_bottom_border_to_para(p_hdr, color_hex='CBD5E1', sz='4')

    ftr = sec.footer
    p_ftr = ftr.paragraphs[0]
    p_ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    style_run(p_ftr.add_run('Trang '), size=9, color=MUTED_RGB)
    r_pg = p_ftr.add_run()
    style_run(r_pg, size=9, color=MUTED_RGB)
    add_page_number_field(r_pg)

    # First-page journal-style banner (modeled on Dương Thanh Tài et al. 2018)
    p_banner = doc.add_paragraph()
    p_banner.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_banner.paragraph_format.space_before = Pt(0)
    p_banner.paragraph_format.space_after = Pt(8)
    style_run(p_banner.add_run('BÁO CÁO KHOA HỌC – VẬT LÝ HẠT NHÂN VÀ AN TOÀN BỨC XẠ Y HỌC'),
              size=9.5, bold=True, color=NAVY_RGB)
    add_bottom_border_to_para(p_banner, color_hex=NAVY_HEX, sz='12')

    # Main Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(6)
    p_title.paragraph_format.space_after = Pt(6)
    p_title.paragraph_format.line_spacing = 1.2
    style_run(p_title.add_run(
        'MÔ PHỎNG MONTE CARLO LIỀU HIỆU DỤNG GIỮA HAI BỆNH NHÂN ĐIỀU TRỊ I-131 '
        'TRONG PHÒNG CÁCH LY HAI GIƯỜNG SỬ DỤNG CHƯƠNG TRÌNH GEANT4'
    ), size=14.5, bold=True, color=NAVY_RGB)

    # Author & Affiliation Block (template ready for user to fill)
    p_auth = doc.add_paragraph()
    p_auth.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_auth.paragraph_format.space_before = Pt(2)
    p_auth.paragraph_format.space_after = Pt(2)
    style_run(p_auth.add_run('[Họ và tên tác giả / Nhóm thực hiện]'), size=11, bold=True, color=DARK_RGB)

    p_aff = doc.add_paragraph()
    p_aff.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_aff.paragraph_format.space_before = Pt(0)
    p_aff.paragraph_format.space_after = Pt(10)
    style_run(p_aff.add_run('[Khoa / Bộ môn Vật lý Hạt nhân – Y học Hạt nhân, Trường Đại học / Cơ sở nghiên cứu]'),
              size=9.8, italic=True, color=MUTED_RGB)

    # ------------------------------------------------------------------
    # TÓM TẮT & TỪ KHÓA (modeled on Dương Thanh Tài et al. 2018, p. 103)
    # ------------------------------------------------------------------
    tbl_abs = doc.add_table(rows=1, cols=1)
    tbl_abs.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_abs.autofit = False
    c_abs = tbl_abs.rows[0].cells[0]
    c_abs.width = Cm(16.5)
    set_cell_shading(c_abs, 'F8FAFC')
    set_cell_margins(c_abs, top=110, bottom=110, left=140, right=140)
    tcPr = c_abs._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'''
        <w:tcBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="8" w:space="0" w:color="{NAVY_HEX}"/>
            <w:bottom w:val="single" w:sz="8" w:space="0" w:color="{NAVY_HEX}"/>
            <w:left w:val="none"/><w:right w:val="none"/>
        </w:tcBorders>
    '''))

    p_absh = c_abs.paragraphs[0]
    p_absh.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_absh.paragraph_format.line_spacing = 1.15
    p_absh.paragraph_format.space_after = Pt(4)
    style_run(p_absh.add_run('Tóm tắt: '), size=10.5, bold=True, color=NAVY_RGB)
    style_run(p_absh.add_run(
        'Trong điều trị ung thư tuyến giáp thể biệt hóa bằng đồng vị phóng xạ I-131 liều cao (5550 MBq = 150 mCi), '
        'việc bố trí hai bệnh nhân trong cùng phòng cách ly giúp giảm chi phí hạ tầng và hạn chế rối loạn tâm lý do cô lập, '
        'nhưng đòi hỏi đánh giá định lượng chính xác liều chiếu ngoài chéo giữa hai người bệnh. '
        'Nghiên cứu này sử dụng bộ công cụ mô phỏng Monte Carlo Geant4 phiên bản 11.4 (đa luồng, danh sách vật lý '
        'G4EmStandardPhysics_option4) để tính toán liều hiệu dụng theo khuyến cáo ICRP 103 mà mỗi bệnh nhân nhận được '
        'từ bệnh nhân còn lại trong 48 giờ lưu viện nội trú. Toàn bộ kết cấu tường bao và vách ngăn trung tâm phòng cách ly '
        '(kích thước 4770 × 4170 mm và nhà vệ sinh 1475 × 1470 mm) được mô phỏng bằng bê tông đặc dày 200 mm (ρ = 2,30 g/cm³) '
        'cao sát trần 3,0 m không để khe hở; nguồn phát xạ sử dụng đầy đủ phổ 23 vạch photon (gamma và tia X đặc trưng Xe) '
        'của I-131 theo ICRP 107 phân bố có trọng số theo cơ quan trên hình nộm Voxel giải phẫu ICRP 103 ba tư thế thực '
        '(nằm ngửa, ngồi gập gối, đứng). Quy trình kiểm chuẩn hằng số gamma (Kγ) tích hợp đạt độ chính xác cao với '
        'Γδ = 0,05192 ± 0,00002 µGy·m²/(MBq·h), sai lệch −0,01% so với giá trị giải tích ICRP 107 và −0,54% so với tài liệu '
        'chuẩn (0,05220 µGy·m²/(MBq·h)). Khi ghép nối suất liều của 14 cấu hình không gian với lịch sinh hoạt thời gian thực '
        '48 giờ (Phương án B) và đường cong thải trừ sinh học lâm sàng (Teff = 16,0 giờ), tổng liều hiệu dụng tích lũy đạt '
        '70,27 ± 3,45 µSv (chiều A → B) và 74,93 ± 8,12 µSv (chiều B → A), cao hơn khoảng 12–14% so với cách tính trung bình '
        'tĩnh (Phương án A: 61,60 và 67,07 µSv). Các giá trị này chỉ chiếm khoảng 25% ngưỡng ràng buộc liều điển hình '
        '(300 µSv/đợt) và khoảng 7,5% giới hạn liều công chúng hàng năm (1000 µSv/năm), khẳng định thiết kế phòng cách ly '
        'hai giường tường bê tông 200 mm cao kín trần đảm bảo an toàn bức xạ cao.'
    ), size=10.2)

    p_kw = c_abs.add_paragraph()
    p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw.paragraph_format.space_before = Pt(2)
    p_kw.paragraph_format.space_after = Pt(0)
    style_run(p_kw.add_run('Từ khóa: '), size=10.2, bold=True, color=NAVY_RGB)
    style_run(p_kw.add_run(
        'Geant4, Monte Carlo, I-131, phòng cách ly hai giường, liều hiệu dụng ICRP 103, hình nộm Voxel, '
        'hằng số gamma, động học thải trừ sinh học.'
    ), size=10.2, italic=True)

    # ==================================================================
    # SECTION 1: MỞ ĐẦU
    # ==================================================================
    add_h1(doc, '1. MỞ ĐẦU')

    add_body_para(doc,
        'I-ốt phóng xạ 131 (I-131) là dược chất phóng xạ đóng vai trò trụ cột trong điều trị bổ trợ sau phẫu thuật cắt tuyến '
        'giáp đối với ung thư tuyến giáp thể biệt hóa (Differentiated Thyroid Cancer – DTC), với hoạt độ chỉ định phổ biến '
        'từ 3700 đến 5550 MBq (100–150 mCi) [6, 7]. Do I-131 phát ra bức xạ gamma xuyên thấu mạnh (năng lượng chính 364,5 keV '
        'cùng các vạch năng lượng cao 637,0 keV và 722,9 keV) và có chu kỳ bán rã vật lý 8,02 ngày [3], bệnh nhân sau uống thuốc '
        'phải lưu viện trong buồng cách ly có che chắn bức xạ tối thiểu 48 giờ nhằm kiểm soát liều chiếu ngoài cho nhân viên y tế, '
        'người nhà và công chúng theo khuyến cáo của Cơ quan Năng lượng Nguyên tử Quốc tế (IAEA SRS No. 63 và SSG-46) [6, 7].'
    )

    add_body_para(doc,
        'Trong thực tiễn lâm sàng, việc lưu trú đơn độc nhiều ngày trong buồng cách ly kín có thể gây ra căng thẳng tâm lý, '
        'lo âu và trầm cảm ở khoảng 30% bệnh nhân, đồng thời tạo áp lực lớn về quỹ phòng điều trị tại các bệnh viện ung bướu '
        '[12, 13]. Vì vậy, mô hình phòng cách ly hai giường có vách ngăn che chắn giữa hai bệnh nhân đang được quan tâm áp dụng '
        'tại nhiều trung tâm y học hạt nhân [12]. Tuy nhiên, một vấn đề cốt lõi về an toàn bức xạ cần được định lượng chặt chẽ '
        'là tổng liều hiệu dụng mà bệnh nhân này phải gánh chịu do chiếu ngoài từ bệnh nhân kia trong suốt 48 giờ ở chung phòng, '
        'khi cả hai đều di chuyển giữa các khu vực sinh hoạt khác nhau (giường nằm, ghế sofa, bồn rửa, nhà vệ sinh chung và hành lang).'
    )

    add_body_para(doc,
        'Tương tự như trong bài toán tính liều xạ trị ngoài, các phương pháp ước lượng liều chiếu ngoài từ bệnh nhân mang nguồn '
        'phóng xạ hở hiện nay có thể chia thành ba nhóm chính [6, 12, 14, 15]: (i) nhóm phương pháp giải tích – nguồn điểm dựa '
        'trên định luật bình phương nghịch đảo và hệ số suy giảm chùm hẹp; phương pháp này đơn giản nhưng thường đánh giá quá cao '
        'liều ở khoảng cách gần (< 3 m) do bỏ qua sự tự hấp thụ trong cơ thể bệnh nhân nguồn và không xử lý được hình học che chắn '
        'phức tạp hay bức xạ tán xạ từ tường, sàn, trần [12, 15]; (ii) nhóm phương pháp bán thực nghiệm sử dụng nguồn hình trụ '
        'hoặc hình nộm toán học đơn giản (ORNL/MIRD), cho phép cải thiện hiệu ứng tự hấp thụ nhưng chưa phản ánh đầy đủ giải phẫu '
        'cơ quan và liều hiệu dụng theo chuẩn ICRP 103 [12, 15]; và (iii) nhóm phương pháp Monte Carlo dựa trên nguyên lý tương tác '
        'vật lý cơ bản (MCNP, EGSnrc, PENELOPE, Geant4/GAMOS), được xem là tiêu chuẩn vàng nhờ mô phỏng chính xác quá trình vận '
        'chuyển photon và electron thứ cấp qua tường bê tông dày, hiệu ứng tích lũy tán xạ (buildup) và phân bố liều hấp thụ đến '
        'từng cơ quan trên hình nộm Voxel người thực [5, 13, 14].'
    )

    add_body_para(doc,
        'Trong số các mã nguồn Monte Carlo hiện đại, Geant4 (Geometry and Tracking) do Tổ chức Nghiên cứu Hạt nhân Châu Âu (CERN) '
        'và cộng đồng quốc tế phát triển nổi bật nhờ tính mở, kiến trúc hướng đối tượng C++, khả năng chạy song song đa luồng hiệu '
        'quả cao và các gói vật lý điện từ năng lượng thấp đã được kiểm chứng chặt chẽ (G4EmStandardPhysics_option4 đạt sai lệch '
        '< 1% so với cơ sở dữ liệu NIST XCOM) [5]. Đặc biệt, Geant4 hỗ trợ trực tiếp cấu trúc tham số hóa lồng nhau '
        '(G4VNestedParameterisation) cho hình nộm Voxel giải phẫu chuẩn ICRP 110/103 [4, 5]. Trên cơ sở đó, nghiên cứu này xây '
        'dựng một quy trình mô phỏng Geant4 hoàn chỉnh cho bài toán phòng cách ly I-131 hai giường với bốn điểm cải tiến trọng tâm: '
        '(1) áp dụng toàn bộ tường bao và vách ngăn bê tông dày 200 mm cao sát trần 3,0 m không để khe hở; (2) đưa vào đầy đủ phổ '
        '23 vạch photon của I-131 theo ICRP 107 kèm phân bố hoạt độ có trọng số cơ quan trên hình nộm Voxel ba tư thế thực; '
        '(3) tích hợp bài toán kiểm chuẩn hằng số gamma (Kγ) tự động trước khi chạy phòng cách ly; và (4) ghép nối lịch sinh hoạt '
        'thời gian thực 48 giờ (Phương án B) với các mô hình động học thải trừ sinh học lâm sàng, đồng thời đối chiếu định lượng '
        'với kết quả MCNP tham khảo và các giới hạn an toàn bức xạ quốc tế.'
    )

    # ==================================================================
    # SECTION 2: VẬT LIỆU VÀ PHƯƠNG PHÁP
    # ==================================================================
    add_h1(doc, '2. VẬT LIỆU VÀ PHƯƠNG PHÁP')

    add_body_para(doc,
        'Toàn bộ bài toán được triển khai bằng ngôn ngữ C++ trên nền bộ công cụ Geant4 phiên bản 11.4-patch-03 chế độ đa luồng '
        '[MT] [5], kết hợp tập lệnh hậu xử lý Python để tích phân liều theo thời gian thực và phân tích độ nhạy động học sinh học. '
        'Nhằm đảm bảo tính minh bạch và khả năng tái lập khoa học, mọi thông số đầu vào về hình học, vật liệu, phổ nguồn, hình '
        'nộm, vật lý tương tác và động học thải trừ đều được liệt kê đầy đủ kèm cơ sở lựa chọn dưới đây.'
    )

    # --- 2.1 ---
    add_h2(doc, '2.1. Thiết kế hình học và vật liệu phòng cách ly hai giường')

    add_body_para(doc,
        'Cấu trúc không gian phòng cách ly được dựng trực tiếp từ bản vẽ mặt bằng kỹ thuật thực tế (Hình 1a) sang hệ tọa độ '
        'Đề-các Oxyz của Geant4 (Hình 1b), với gốc tọa độ O(0, 0, 0) đặt tại giao điểm tim tường trái và tim tường dưới của buồng '
        'chính, trục Z hướng thẳng đứng từ mặt sàn (Z = 0 mm) lên trần (Z = 3000 mm). Phòng chính có kích thước tim tường '
        '4770 × 4170 mm, chia thành khoang bệnh nhân A (rộng 2485 mm) và khoang bệnh nhân B (rộng 2285 mm) bởi vách ngăn trung '
        'tâm tại X = 2485 mm kéo dài từ Y = 1850 mm đến tường trên Y = 4070 mm, để lại khoảng hành lang đi lại chung thông thủy '
        'rộng 1750 mm (Y = 100–1850 mm). Khu vực nhà vệ sinh (WC) chung nằm ở góc dưới bên phải (1475 × 1470 mm) với cửa mở vào '
        'phía khoang B. Toàn bộ hình học đã được kiểm tra bằng lệnh nội bộ /geometry/test/run của Geant4 ở chế độ đơn luồng, '
        'xác nhận 0 lỗi chồng lấn thể tích (zero overlaps) trên tất cả 14 cấu hình.'
    )

    add_figure(doc, 'fig1_room_geometry.png', 'Hình 1.',
               '(a) Bản vẽ mặt bằng kỹ thuật gốc của phòng cách ly I-131 hai giường; '
               '(b) Mô hình hình học 2D trong Geant4 11.4 thể hiện hệ tường bê tông 200 mm cao 3 m, cửa chính 3 mm Pb, '
               'cửa WC gỗ 40 mm, nội thất và tọa độ chính xác các vị trí của hai bệnh nhân A và B.', width_cm=16.4)

    add_table_caption(doc, 'Bảng 1.', 'Thông số hình học, vật liệu cấu tạo và lý do lựa chọn cho các thành phần phòng cách ly trong Geant4.')
    t1_headers = ['Thành phần cấu trúc', 'Tọa độ / Kích thước (mm)', 'Vật liệu Geant4 (Mật độ)', 'Lý do lựa chọn / Cơ sở kỹ thuật']
    t1_rows = [
        ['Toàn bộ tường bao & tường WC\n(trên, trái, phải, dưới, 3 vách WC)',
         'Dày 200 mm; cao Z = 0–3000 mm\nPhòng chính: 4770 × 4170\nWC: 1475 × 1470',
         'G4_CONCRETE\n(ρ = 2,30 g/cm³)',
         'Theo yêu cầu thiết kế thực tế đồng bộ toàn bộ tường bê tông 200 mm (NIST/ICRU tiêu chuẩn), đảm bảo cả suy giảm chùm thẳng lẫn phản xạ tán xạ Compton từ tường biên.'],
        ['Vách ngăn trung tâm A–B\n(Wall_Partition_AB)',
         'X: [2385, 2585] (dày 200)\nY: [1850, 4070] (dài 2220)\nZ: [0, 3000] (kín trần)',
         'G4_CONCRETE\n(ρ = 2,30 g/cm³)',
         'Xây cao sát trần 3,0 m không để khe hở nhằm loại bỏ hoàn toàn đường truyền bức xạ trực tiếp và tán xạ góc nhỏ qua trần (ceiling-shine) giữa hai khoang giường.'],
        ['Sàn và trần phòng\n(FloorSlab, CeilingSlab)',
         'X: [−100, 4870]; Y: [−1570, 4270]\nSàn Z: [−200, 0]; Trần Z: [3000, 3200]',
         'G4_CONCRETE\n(ρ = 2,30 g/cm³)',
         'Tái hiện chính xác thành phần bức xạ tán xạ ngược từ sàn và trần (floor/ceiling scatter), vốn có thể đóng góp 5–15% liều tại các cấu hình bị che khuất trực tiếp.'],
        ['Cửa chính phòng cách ly\n(Door_Main_Pb + ô tường trên)',
         'X: [1950, 2850]; dày 3 mm Pb\nZ: [0, 2100] (trên 2100–3000 bê tông)',
         'G4_Pb (11,35 g/cm³)\nvà G4_CONCRETE',
         'Đáp ứng tiêu chuẩn che chắn cửa phòng điều trị I-131 (IAEA SRS 63 [6], tương đương ~2–3 mm chì để bảo vệ hành lang bệnh viện bên ngoài).'],
        ['Cửa nhà vệ sinh chung\n(Door_WC_Wood + ô tường trên)',
         'X: [3650, 4450]; dày 40 mm\nZ: [0, 2100] (trên 2100–3000 bê tông)',
         'G4_CELLULOSE_CELLOPHANE\n(ρ = 0,65 g/cm³)',
         'Cửa WC bên trong phòng cách ly dùng gỗ công nghiệp không bọc chì theo đúng thực tế bệnh viện; mô phỏng chính xác lối rò bức xạ giữa WC và khoang B.'],
        ['Giường bệnh A và B\n(Bed_A, Bed_B)',
         'Bed A: X[120,1020], Y[2050,4050]\nBed B: X[3750,4650], Y[2050,4050]\nCao Z = [0, 560]',
         'G4_POLYETHYLENE\n(ρ = 0,08 g/cm³, đệm mút)',
         'Mô phỏng vật liệu đệm mút tỷ trọng thấp không gây chồng lấn với hộp bao hình nộm nằm ngửa (đáy hình nộm đặt tại Z = 565 mm, tâm thân Z = 715 mm).'],
        ['Tủ bồn rửa chung\n(Sink_Counter)',
         'X: [120, 1500]; Y: [105, 620]\nCao Z = [0, 850]',
         'WoodDoor (0,65 g/cm³)',
         'Phản ánh đúng chiều cao thao tác bồn rửa (850 mm) và vật liệu che chắn nhẹ phía trước phần thân dưới bệnh nhân khi đứng rửa tay/bát đĩa.'],
        ['Không khí trong phòng & hộp thế giới (World)',
         'World: 12 × 12 × 8 m\nBao kín toàn bộ khối phòng',
         'G4_AIR\n(ρ = 1,205 × 10⁻³ g/cm³)',
         'Tính đến suy giảm và tán xạ trong không khí ở điều kiện chuẩn (20 °C, 1 atm), đồng thời đủ rộng để không cắt sớm photon tán xạ ở biên phòng.'],
    ]
    add_academic_table(doc, t1_headers, t1_rows, [3.3, 4.1, 3.1, 6.0],
                       [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
                       font_size=8.6)

    # --- 2.2 ---
    add_h2(doc, '2.2. Mô hình phổ phát xạ đầy đủ của I-131 và phân bố nguồn theo cơ quan')

    add_body_para(doc,
        'Đồng vị I-131 phân rã β⁻ về Xe-131 (98,82%) và trạng thái đồng phân Xe-131m (1,18%, T₁/₂ = 11,84 ngày) với chu kỳ bán rã '
        'vật lý T₁/₂ = 8,02070 ngày, năng lượng photon trung bình phát ra trên mỗi phân rã là 0,3828 MeV/nt [3]. Trong nhiều nghiên '
        'cứu sơ bộ, người ta thường đơn giản hóa nguồn I-131 thành một vạch đơn năng 364,5 keV. Tuy nhiên, đối với phòng cách ly có '
        'tường bê tông dày 200 mm, phép gần đúng đơn năng gây sai số hệ thống nghiêm trọng: hai vạch năng lượng cao 637,0 keV '
        '(7,16%) và 722,9 keV (1,77%) có hệ số suy giảm tuyến tính trong bê tông nhỏ hơn đáng kể so với vạch 364,5 keV, dẫn đến hệ '
        'số truyền qua lớn gấp 2,5–3 lần và đóng góp tới 20–30% tổng suất liều phía sau tường bê tông [6, 8]. Ngược lại, bức xạ '
        'β⁻ (Emax = 606 keV, Eavg = 191,8 keV) có quãng chạy tối đa chỉ ~2 mm trong mô mềm nên hoàn toàn bị hấp thụ bên trong chính '
        'cơ thể bệnh nhân nguồn (bức xạ hãm nội tạo đóng góp < 0,1% air kerma ngoài cơ thể) [3]. Do đó, mô phỏng sử dụng phương pháp '
        'lấy mẫu rời rạc chính xác theo hàm phân bố tích lũy (CDF) trên toàn bộ 23 vạch photon (17 vạch gamma + 6 vạch tia X đặc '
        'trưng Xe L/K) trích từ ICRP 107 / ENSDF [3] (Bảng 2 và Hình 2a), với tổng hiệu suất phát xạ Ytot = 1,05749 photon/phân rã. '
        'Cách tiếp cận này vừa tránh được bẫy thời gian phân rã của chuỗi con Xe-131m khi dùng G4RadioactiveDecay, vừa tập trung '
        '100% tài nguyên CPU cho bức xạ xuyên thấu gây liều ngoài.'
    )

    add_table_caption(doc, 'Bảng 2.', 'Phổ phát xạ photon đầy đủ 23 vạch của I-131 (ICRP 107 / ENSDF [3]) đưa vào chương trình Geant4.')
    t2_headers = ['TT', 'Ký hiệu vạch', 'Năng lượng (keV)', 'Hiệu suất Yi (photon/phân rã)', 'Tỷ trọng lấy mẫu (%)',
                  'TT', 'Ký hiệu vạch', 'Năng lượng (keV)', 'Hiệu suất Yi (photon/phân rã)', 'Tỷ trọng lấy mẫu (%)']
    spec_lines = [
        (1,  'Xe L X-ray',  4.110,  0.005100), (13, 'γ 302',  302.400, 0.000047),
        (2,  'Xe Kα2',     29.458,  0.013600), (14, 'γ 318',  318.088, 0.000776),
        (3,  'Xe Kα1',     29.779,  0.025200), (15, 'γ 325a', 324.651, 0.000212),
        (4,  'Xe Kβ3',     33.562,  0.002330), (16, 'γ 326',  325.789, 0.002740),
        (5,  'Xe Kβ1',     33.624,  0.004510), (17, 'γ 358',  358.400, 0.000160),
        (6,  'Xe Kβ2',     34.415,  0.001450), (18, 'γ 364*', 364.489, 0.815000),
        (7,  'γ 80',       80.185,  0.026200), (19, 'γ 405',  404.814, 0.000547),
        (8,  'γ 86',       85.900,  0.000009), (20, 'γ 503',  503.004, 0.003600),
        (9,  'γ 177',     177.214,  0.002700), (21, 'γ 637*', 636.989, 0.071600),
        (10, 'γ 232',     232.180,  0.000032), (22, 'γ 643',  642.719, 0.002170),
        (11, 'γ 272',     272.498,  0.000578), (23, 'γ 723*', 722.911, 0.017730),
        (12, 'γ 284*',    284.305,  0.061200), (None, 'TỔNG CỘNG', '23 vạch', 1.057491),
    ]
    ytot = 1.057491
    t2_rows = []
    for k in range(0, len(spec_lines), 2):
        L, R = spec_lines[k], spec_lines[k+1]
        l_row = [str(L[0]), L[1], f'{L[2]:.3f}', f'{L[3]:.6f}', f'{100*L[3]/ytot:.3f}%']
        if R[0] is not None:
            r_row = [str(R[0]), R[1], f'{R[2]:.3f}', f'{R[3]:.6f}', f'{100*R[3]/ytot:.3f}%']
        else:
            r_row = ['—', R[1], R[2], f'{R[3]:.6f}', '100,000%']
        t2_rows.append(l_row + r_row)
    add_academic_table(doc, t2_headers, t2_rows,
                       [0.75, 1.75, 1.65, 2.25, 1.85, 0.75, 1.75, 1.65, 2.25, 1.85],
                       [WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT]*2,
                       font_size=8.0)

    add_body_para(doc,
        'Về phân bố không gian của nguồn bên trong bệnh nhân, các nghiên cứu Monte Carlo bằng GAMOS/Geant4 của Rajkhan và cộng '
        'sự (2019) [15] và Thao và cộng sự (2019, 2020) [13, 14] đã chứng minh rằng mô hình nguồn điểm đánh giá quá cao liều tới '
        '27% trở lên do bỏ qua tự hấp thụ của mô cơ thể, trong khi phân bố hoạt độ giữa tuyến giáp, bàng quang và toàn thân làm '
        'thay đổi đáng kể phân bố liều trên cơ quan đích ở các tư thế tiếp xúc gần. Khác với bệnh nhân cường giáp (tuyến giáp còn '
        'nguyên vẹn bắt giữ 50–70% I-131), bệnh nhân DTC đã phẫu thuật cắt gần toàn bộ tuyến giáp chỉ còn mô giáp tồn dư rất nhỏ '
        '(thường hấp thu < 5–15% hoạt độ uống), phần lớn I-131 phân bố trong máu/mô mềm, dạ dày (giai đoạn hấp thu sớm), tuyến '
        'nước bọt và tập trung mạnh tại bàng quang trong quá trình đào thải qua đường tiểu [12, 16, 17]. Do đó, chương trình áp '
        'dụng mô hình nguồn thể tích có trọng số cơ quan trình bày tại Bảng 3, với photon phát đẳng hướng (4π) từ các voxel được '
        'chọn ngẫu nhiên đều trong từng vùng cơ quan nguồn (kèm dao động tọa độ liên tục trong lòng voxel để loại trừ sai số rời rạc lưới).'
    )

    add_table_caption(doc, 'Bảng 3.', 'Phân bố hoạt độ nguồn I-131 có trọng số theo cơ quan trong hình nộm bệnh nhân nguồn (DTC sau phẫu thuật).')
    t3_headers = ['Cơ quan nguồn', 'Trọng số hoạt độ', 'Vị trí giải phẫu đại diện', 'Cơ sở sinh học / Lâm sàng']
    t3_rows = [
        ['Mô tuyến giáp tồn dư (Thyroid)', '15%', 'Vùng cổ trước (Z cục bộ ~1450 mm)', 'Đại diện cho mô giáp tồn dư và di căn hạch cổ bắt giữ I-131 ở bệnh nhân DTC sau phẫu thuật [12, 17].'],
        ['Bàng quang chứa nước tiểu (Bladder)', '15%', 'Vùng tiểu khung trước', 'Đường đào thải chính (>80% I-131 thải qua thận – nước tiểu trong 48 giờ đầu) [16, 17].'],
        ['Dạ dày (Stomach)', '5%', 'Vùng thượng vị trái', 'Hấp thu I-131 đường uống và bài tiết lại qua niêm mạc dạ dày (đồng vận chuyển NIS) [4, 17].'],
        ['Tuyến nước bọt (Salivary glands)', '5%', 'Vùng mang tai / dưới hàm', 'Biểu hiện mạnh kênh NIS gây tập trung sinh lý I-131 tại vùng đầu cổ [17].'],
        ['Phần còn lại toàn thân (Whole-body)', '60%', 'Phân bố đều trong toàn bộ mô cơ thể', 'Hoạt độ lưu hành trong huyết tương, dịch ngoại bào và mô mềm toàn thân [12, 14].'],
    ]
    add_academic_table(doc, t3_headers, t3_rows, [4.2, 2.1, 4.0, 6.2],
                       [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
                       font_size=8.8)

    # --- 2.3 ---
    add_h2(doc, '2.3. Mô hình hình nộm Voxel giải phẫu (ICRP 110 / ICRP 103) và tính toán liều hiệu dụng')

    add_body_para(doc,
        'Chương trình xây dựng kiến trúc hình nộm Voxel sử dụng tham số hóa lồng nhau ba chiều (G4PVReplica theo trục Y và X, '
        'kết hợp G4PVParameterised với lớp kế thừa G4VNestedParameterisation theo trục Z) [5]. Kiến trúc này hỗ trợ nạp trực tiếp '
        'bộ dữ liệu hình nộm tham chiếu chuẩn ICRP 110 (Nam chuẩn AM 73 kg / Nữ chuẩn AF 60 kg) [4] khi có thư mục dữ liệu, đồng '
        'thời tích hợp sẵn hình nộm Voxel giải phẫu phân đoạn đầy đủ 15 nhóm cơ quan đích ICRP 103 với kích thước voxel '
        '12 × 12 × 15 mm³ và ba tư thế giải phẫu thực: nằm ngửa (supine, khối lượng 80,40 kg, dùng tại giường), ngồi gập gối '
        '(sitting, khối lượng 79,26 kg, chiều cao mặt ghế 450 mm, dùng tại sofa và bồn cầu WC), và đứng thẳng (standing, khối '
        'lượng 80,40 kg, dùng tại bồn rửa và hành lang). Lý do sử dụng mô hình hình nộm Voxel ba tư thế thay vì hình hộp chữ nhật '
        'đồng nhất là để tái hiện đúng hình học che chắn tự thân của các cơ quan nhạy bức xạ (phổi, tủy xương đỏ, đại tràng, dạ '
        'dày, tuyến sinh dục) và tránh lỗi xuyên tường khi bệnh nhân ngồi trên sofa sát vách ngăn hoặc trong buồng WC hẹp [14].'
    )

    add_table_caption(doc, 'Bảng 4.', 'Danh mục 15 nhóm cơ quan đích ICRP 103 [2], vật liệu mô sinh học và hệ số trọng số mô wT.')
    t4_headers = ['ID', 'Nhóm cơ quan / mô (ICRP 103)', 'Vật liệu mô Geant4', 'Mật độ (g/cm³)', 'Trọng số wT', 'Ghi chú giải phẫu – liều lượng']
    t4_rows = [
        ['1', 'Tủy xương đỏ (Red Bone Marrow)', 'ICRP110_Spongiosa', '1,180', '0,12', 'Mô xốp tủy – xương cột sống, xương chậu, xương sườn'],
        ['2', 'Đại tràng (Colon)', 'G4_TISSUE_SOFT_ICRP', '1,000', '0,12', 'Vùng bụng dưới; nhạy cao với tia chiếu ngang'],
        ['3', 'Phổi (Lungs)', 'ICRP110_Lung_Inflated', '0,382', '0,12', 'Điều chỉnh mật độ phổi chứa khí chuẩn ICRP 110 [4]'],
        ['4', 'Dạ dày (Stomach)', 'G4_TISSUE_SOFT_ICRP', '1,000', '0,12', 'Vùng thượng vị trái'],
        ['5', 'Tuyến vú (Breasts)', 'G4_ADIPOSE_TISSUE_ICRP', '0,920', '0,12', 'Mô mỡ – tuyến thành ngực trước'],
        ['6', 'Tuyến sinh dục (Gonads)', 'G4_TISSUE_SOFT_ICRP', '1,000', '0,08', 'Vùng đáy chậu / tiểu khung'],
        ['7', 'Bàng quang (Bladder)', 'G4_WATER', '1,000', '0,04', 'Bàng quang chứa nước tiểu vùng hạ vị'],
        ['8', 'Thực quản (Esophagus)', 'G4_TISSUE_SOFT_ICRP', '1,000', '0,04', 'Trung thất sau dọc theo cột sống ngực'],
        ['9', 'Gan (Liver)', 'G4_TISSUE_SOFT_ICRP', '1,000', '0,04', 'Vùng hạ sườn phải'],
        ['10', 'Tuyến giáp (Thyroid)', 'G4_TISSUE_SOFT_ICRP', '1,000', '0,04', 'Vùng cổ trước (nông, ít mô che chắn)'],
        ['11', 'Bề mặt xương (Bone Surface)', 'G4_BONE_COMPACT_ICRU', '1,850', '0,01', 'Xương vỏ đặc (hấp thụ quang điện mạnh ở năng lượng thấp)'],
        ['12', 'Não (Brain)', 'G4_BRAIN_ICRP', '1,030', '0,01', 'Trong hộp sọ vùng đầu'],
        ['13', 'Tuyến nước bọt (Salivary Glands)', 'G4_TISSUE_SOFT_ICRP', '1,000', '0,01', 'Vùng mang tai và dưới hàm'],
        ['14', 'Da (Skin)', 'G4_SKIN_ICRP', '1,100', '0,01', 'Lớp vỏ ngoài bao bọc toàn bộ cơ thể'],
        ['15', 'Các cơ quan còn lại (Remainder)', 'G4_MUSCLE_SKELETAL_ICRP', '1,040', '0,12', 'Trung bình 13 mô còn lại (tim, thận, tụy, cơ, ruột non...)'],
        {'cells': ['—', 'TỔNG CỘNG (15 nhóm cơ quan)', 'ICRP 103 Reference', '79,3–80,4 kg', '1,00', 'Thỏa mãn chuẩn hóa Σ wT = 1,00 theo ICRP 103 [2]'], 'highlight': True},
    ]
    add_academic_table(doc, t4_headers, t4_rows, [0.8, 4.3, 3.6, 1.6, 1.5, 4.7],
                       [WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT,
                        WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.LEFT],
                       font_size=8.3)

    add_body_para(doc,
        'Trong mỗi lần chạy mô phỏng Nγ lịch sử photon sơ cấp (tương đương Ndec = Nγ / Ytot phân rã hạt nhân I-131), năng lượng '
        'lắng đọng εT,n của sự kiện thứ n trong từng nhóm cơ quan đích T (khối lượng mT) được ghi nhận trực tiếp tại SteppingAction. '
        'Liều hấp thụ trung bình của cơ quan T trên một phân rã (DT), liều tương đương cơ quan (HT) và liều hiệu dụng trên một '
        'phân rã (e) được xác định theo ICRP 103 [2] qua các biểu thức (1)–(3):'
    )

    add_equation(doc, [
        ('D', True), ('T', True, True), (' = ', False),
        ('(1 / m', False), ('T', True, True), (') · (', False),
        ('Y', True), ('tot', False, True), (' / N', False), ('γ', False, True), (') · Σ', False),
        ('n=1..Nγ', False, True), (' ε', False), ('T,n', True, True),
        ('    [Gy / phân rã]', False)
    ], 1)

    add_equation(doc, [
        ('H', True), ('T', True, True), (' = ', False),
        ('w', True), ('R', True, True), (' · D', False), ('T', True, True),
        (' = D', False), ('T', True, True),
        ('    (với photon: w', False), ('R', True, True), (' = 1)', False)
    ], 2)

    add_equation(doc, [
        ('e = E / N', True), ('dec', False, True), (' = Σ', False), ('T', True, True),
        (' w', False), ('T', True, True), (' · H', False), ('T', True, True),
        ('    [Sv / (Bq·s)]', False)
    ], 3)

    add_body_para(doc,
        'Khác với cách cộng phương sai độc lập giữa các cơ quan (vốn bỏ qua tương quan khi cùng một photon Compton lắng đọng năng '
        'lượng ở hai cơ quan kề nhau), chương trình tính toán độ bất định chuẩn thống kê σe trực tiếp từ tổng bình phương đóng góp '
        'liều hiệu dụng của từng sự kiện En = ΣT wT (εT,n / mT) trong lớp SimRun::Merge() đa luồng theo công thức (4):'
    )

    add_equation(doc, [
        ('σ', False), ('e', True, True), (' = ', False),
        ('Y', True), ('tot', False, True), (' · √[ ( Σ E', False), ('n', True, True), ('2', False, False, True),
        (' − (Σ E', False), ('n', True, True), (')', False), ('2', False, False, True),
        (' / N', False), ('γ', False, True), (' ) / ( N', False), ('γ', False, True), (' · (N', False), ('γ', False, True), (' − 1) ) ]', False)
    ], 4)

    # --- 2.4 ---
    add_h2(doc, '2.4. Cấu hình vật lý điện từ và tối ưu hóa cắt năng lượng')

    add_body_para(doc,
        'Độ chính xác của mô phỏng Monte Carlo trong vùng năng lượng photon y học hạt nhân (4–723 keV) phụ thuộc trực tiếp vào '
        'mô hình tiết diện tương tác quang điện, tán xạ Compton có xét năng lượng liên kết electron (Doppler broadening) và tán xạ '
        'Rayleigh. Nghiên cứu lựa chọn gói vật lý G4EmStandardPhysics_option4 (EMZ) – gói vật lý điện từ có độ chính xác cao nhất '
        'của Geant4 dành cho y học và vật lý bức xạ, sử dụng mô hình tán xạ Compton năng lượng thấp G4LowEPComptonModel (sai lệch '
        '< 1% so với bảng chuẩn NIST XCOM [5]) cùng chế độ bật huỳnh quang nguyên tử (atomic de-excitation). Để cân bằng giữa độ '
        'chính xác liều cơ quan và thời gian tính toán qua tường bê tông 200 mm, kỹ thuật cắt quãng chạy theo vùng (G4Region) được '
        'áp dụng như tổng hợp tại Bảng 5.'
    )

    add_table_caption(doc, 'Bảng 5.', 'Thông số cấu hình vật lý và tối ưu tính toán Monte Carlo trong Geant4 11.4 [MT].')
    t5_headers = ['Thông số mô phỏng', 'Giá trị thiết lập', 'Lý do lựa chọn / Đánh giá ảnh hưởng vật lý']
    t5_rows = [
        ['Phiên bản & chế độ chạy', 'Geant4 11.4-patch-03 [MT]\n8 luồng song song (threads)', 'Khối lượng tính toán lớn (28 cấu hình phòng + bài toán Kγ); cơ chế G4MTRunManager chia sẻ hình học chỉ đọc, tăng tốc tuyến tính ~6–7 lần [5].'],
        ['Danh sách vật lý (Physics List)', 'G4EmStandardPhysics_option4\n(Fluorescence & Auger ON)', 'Chuẩn độ chính xác cao nhất cho dải 1 keV–1 MeV; mô hình Compton Livermore/LowEP đạt sai lệch < 1% so với NIST XCOM [5].'],
        ['Ngưỡng cắt vùng ghi nhận\n(G4Region "ScoringRegion")', 'γ, e⁻, e⁺: 0,1 mm\n(Hình nộm đích & vỏ CPE Kγ)', 'Đảm bảo cân bằng hạt mang điện (CPE) và độ phân giải lắng đọng năng lượng chính xác trong từng voxel mô mềm 12×12×15 mm³ và vỏ CPE dày 1 mm.'],
        ['Ngưỡng cắt mặc định toàn phòng\n(Tường bê tông, nội thất, nguồn)', 'e⁻, e⁺: 5,0 mm; γ: 0,5 mm', 'Electron thứ cấp mạnh nhất từ I-131 (~535 keV) có quãng chạy < 1 mm trong bê tông và ~2 mm trong mô; nâng cut lên 5 mm ở tường giảm ~5 lần thời gian theo dõi hạt vô ích với sai lệch liều < 0,3%.'],
        ['Số lịch sử hạt mô phỏng (Nγ)', 'Kiểm chuẩn Kγ: 5×10⁵ photon\nChuỗi phòng chuẩn: 5×10⁵ / cấu hình\n(Macro sản xuất sẵn: 10⁷ / cấu hình)', '5×10⁵ photon/cấu hình × 28 cấu hình (14 triệu photon) cho độ bất định tổng liều 48 h đạt 4,9% (A→B) và 10,8% (B→A); macro 10⁷ photon sẵn sàng để giảm sai số từng cấu hình che chắn sâu xuống < 5%.'],
    ]
    add_academic_table(doc, t5_headers, t5_rows, [3.8, 4.0, 8.7],
                       [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
                       font_size=8.6)

    # --- 2.5 ---
    add_h2(doc, '2.5. Phương pháp kiểm chuẩn hằng số gamma (Kγ / Γδ)')

    add_body_para(doc,
        'Trong mô phỏng liều lượng bức xạ bằng Monte Carlo, bước kiểm chuẩn nguồn độc lập trước khi tính toán trên hình học phức '
        'tạp là yêu cầu bắt buộc (tương đương phép kiểm chuẩn chỉ số Gamma trong mô phỏng máy gia tốc tuyến tính [1]). Nếu thiếu '
        'bước này, các sai sót tinh vi như bỏ quên hệ số nhân tổng hiệu suất phát xạ (Ytot = 1,05749), nhập nhầm năng lượng hoặc '
        'tỷ lệ phân nhánh vạch phổ, sai chuyển đổi đơn vị Sv/(Bq·s) sang µSv/h hay lỗi bảng tiết diện PhysicsList sẽ truyền thẳng '
        'vào kết quả cuối cùng mà không thể phát hiện bằng trực giác. Chương trình tích hợp sẵn chế độ kiểm chuẩn tự động '
        '(/sim/mode kgamma) đặt nguồn điểm I-131 đẳng hướng tại tâm hệ cầu chân không bán kính R = 1,000 m, thực hiện đồng thời '
        'ba phép kiểm chứng độc lập:'
    )

    add_bullet_para(doc, 'Phương pháp 1a – Hằng số suất Air Kerma Γδ (ngưỡng cắt δ = 20 keV): ',
        'Ghi nhận năng lượng E của mọi photon đi qua mặt cầu chân không R = 1,000 m và quy đổi bằng hệ số hấp thụ năng lượng '
        'khối không khí khô (μen/ρ) nội suy log-log từ NIST XCOM theo định nghĩa của ICRP 107 (Phương trình 9) [3]:')

    add_equation(doc, [
        ('Γ', False), ('δ', False, True), (' = ', False),
        ('( 1 / 4π ) · Σ', False), ('Ei ≥ δ', False, True),
        (' ( μ', False), ('en', False, True), (' / ρ )', False), ('air,i', False, True),
        (' · Y', False), ('i', True, True), (' · E', False), ('i', True, True),
        ('    [µGy·m', False), ('2', False, False, True), ('/(MBq·h)]', False)
    ], 5)

    add_bullet_para(doc, 'Phương pháp 1b – Hằng số suất liều tương đương môi trường ΓH*(10): ',
        'Nhân trọng số hệ số chuyển đổi H*(10)/Kair theo năng lượng trích từ ICRP 74 để kiểm tra suất liều tương đương môi trường '
        'ở khoảng cách 1 m (giá trị chuẩn tài liệu ~0,065–0,066 µSv·m²/(MBq·h) [6, 8]):')

    add_equation(doc, [
        ('Γ', False), ('H*(10)', False, True), (' = ', False),
        ('( 1 / 4π ) · Σ', False), ('Ei ≥ δ', False, True),
        (' ( μ', False), ('en', False, True), (' / ρ )', False), ('air,i', False, True),
        (' · [ H*(10) / K', False), ('air', False, True), (' ]', False), ('i', True, True),
        (' · Y', False), ('i', True, True), (' · E', False), ('i', True, True)
    ], 6)

    add_bullet_para(doc, 'Phương pháp 2 – Đo trực tiếp năng lượng lắng đọng Edep trong vỏ cầu mô mềm đạt cân bằng hạt mang điện (CPE): ',
        'Đặt một vỏ cầu mô mềm ICRP đồng tâm ngay sau mặt cầu thông lượng (bán kính trong 1,0050 m, lớp tích lũy trước dày 1,5 mm, '
        'lớp lõi ghi nhận dày 1,0 mm tại R = 1,007 m có khối lượng 13,1252 kg, lớp tán xạ ngược dày 1,5 mm). Do không sử dụng bất '
        'kỳ hệ số bảng μen/ρ nào, phương pháp này kiểm chứng toàn diện cả động cơ vận chuyển photon lẫn quá trình tạo và lắng đọng '
        'electron thứ cấp của PhysicsList; giá trị kỳ vọng đạt ~1,11 × Γδ ≈ 0,058 µGy·m²/(MBq·h). Tiêu chuẩn chấp nhận (PASS) '
        'được đặt tại sai lệch |ΔΓδ| < 3% so với giá trị chuẩn Smith & Stabin (2012) = 0,05220 µGy·m²/(MBq·h) [8].')

    # --- 2.6 ---
    add_h2(doc, '2.6. Mô hình động học thải trừ sinh học và lịch sinh hoạt thời gian thực 48 giờ (Phương án B)')

    add_body_para(doc,
        'Một sai lầm phổ biến trong tính toán liều phòng cách ly là chỉ dùng chu kỳ bán rã vật lý (T₁/₂ = 8,02 ngày) mà bỏ qua '
        'thải trừ sinh học qua nước tiểu [12], hoặc áp dụng trực tiếp mô hình động học của ICRP 128 [18]. Cần nhấn mạnh rằng '
        'chính tài liệu ICRP 128 (2015, tr. 13 và tr. 20) [18] khuyến cáo rõ ràng: bộ dữ liệu động học trong ICRP 128 được xây '
        'dựng cho mục đích chẩn đoán trên người khỏe mạnh có chức năng thận bình thường và không áp dụng cho bệnh nhân điều trị '
        'ung thư tuyến giáp (vốn đang ở trạng thái suy giáp sau ngưng hormone tuyến giáp THW nên độ thanh thải thận giảm, dẫn đến '
        'chu kỳ bán rã hiệu dụng Teff kéo dài từ ~10,5 giờ ở nhóm rhTSH lên ~16,0–16,5 giờ ở nhóm THW) [9, 10, 11, 17]. Vì vậy, '
        'nghiên cứu chọn mô hình lâm sàng DTC THW của Lee & Park (2010) [9] (Teff = 16,0 giờ) làm mô hình chuẩn chính, đồng thời '
        'so sánh độ nhạy với ba mô hình lâm sàng khác (Bảng 6 và Hình 2b).'
    )

    add_figure(doc, 'fig2_spectrum_biokinetics.png', 'Hình 2.',
               '(a) Phổ phát xạ đầy đủ 23 vạch photon của I-131 theo ICRP 107 (thang logarit); '
               '(b) Đường cong suy giảm hoạt độ toàn thân tương đối A(t)/A0 trong 48 giờ theo 4 mô hình động học lâm sàng '
               'so với phân rã vật lý thuần túy.', width_cm=16.4)

    add_table_caption(doc, 'Bảng 6.', 'Các mô hình động học thải trừ sinh học I-131 toàn thân được so sánh trong nghiên cứu.')
    t6_headers = ['Mô hình động học', 'Biểu thức A(t)/A0', 'Giờ tương đương ∫₀⁴⁸ (h)', 'Ã(48 h) tại 5550 MBq (Bq·s)', 'Cơ sở lựa chọn / Áp dụng lâm sàng']
    t6_rows = [
        {'cells': ['DTC THW chuẩn\n(Lee & Park 2010) [9]', 'exp(−ln2 · t / 16,0)', '20,198', '4,036 × 10¹⁴', 'MÔ HÌNH CHÍNH: Phản ánh sát nhất bệnh nhân DTC ngưng Levothyroxine (THW) nội trú tại Châu Á.'], 'highlight': True},
        ['DTC THW bảo thủ\n(Al Aamri 2019) [10]', 'exp(−ln2 · t / 16,5)', '20,635', '4,123 × 10¹⁴', 'Kiểm tra cận trên bảo thủ cho bệnh nhân suy giáp nặng / uống ít nước.'],
        ['DTC Hai hàm mũ\n(MEDIRAD / IAEA) [6, 17]', '0,85·e^(−ln2·t/11,5)\n+ 0,15·e^(−ln2·t/96)', '19,406', '3,877 × 10¹⁴', 'Tách riêng pha đào thải nhanh qua thận (85%) và pha lưu giữ chậm tại mô giáp tồn dư (15%).'],
        ['DTC kích thích rhTSH\n(Remy 2008) [11]', 'exp(−ln2 · t / 10,5)', '14,511', '2,899 × 10¹⁴', 'Dùng cho bệnh nhân tiêm rhTSH (chức năng thận bình thường, thải trừ nhanh hơn ~35%).'],
    ]
    add_academic_table(doc, t6_headers, t6_rows, [3.3, 3.1, 2.1, 2.7, 5.3],
                       [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.RIGHT,
                        WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.LEFT],
                       font_size=8.5)

    add_body_para(doc,
        'Để tích phân tổng liều trong 48 giờ, hai phương pháp ghép lịch sinh hoạt được đối chiếu song song: Phương án A (tĩnh) '
        'lấy trung bình suất liều theo tỷ trọng thời gian fi = ti / 48 rồi nhân với hoạt độ tích phân toàn khoảng Ã(0, 48 h) '
        '(công thức 7); Phương án B (thời gian thực) chia liên tục 48 giờ nội trú (t = 0 tại 09:00 Ngày 1 ngay sau uống thuốc đến '
        '09:00 Ngày 3) thành 48 khung giờ cụ thể [tk, tk+1] phản ánh đúng nhịp sinh học ăn uống, đi vệ sinh, nghỉ trưa, ngủ đêm '
        '(22:00–06:30) và ghép chính xác với hoạt độ tức thời A(t) tại từng khung giờ (công thức 8). Tổng thời lượng của 14 cấu '
        'hình không gian rời rạc trong cả hai phương án là hoàn toàn đồng nhất (48,00 giờ, Bảng 7) nhằm cô lập thuần túy hiệu ứng '
        'ghép nối thời gian thực.'
    )

    add_equation(doc, [
        ('E', True), ('48h', False, True), ('(A)', False, False, True), (' = Ã(0, 48 h) · Σ', False),
        ('i=1..14', False, True), (' ( t', False), ('i', True, True), (' / 48 ) · e', False), ('i', True, True)
    ], 7)

    add_equation(doc, [
        ('E', True), ('48h', False, True), ('(B)', False, False, True), (' = Σ', False),
        ('k=1..48', False, True), (' [ ∫', False), ('tk..tk+1', True, True), (' A(t) dt ] · e', False), ('c(k)', True, True),
        (' = Σ', False), ('k=1..48', False, True), (' Ã', False), ('k', True, True), (' · e', False), ('c(k)', True, True)
    ], 8)

    add_table_caption(doc, 'Bảng 7.', 'Tổng hợp 14 cấu hình không gian mô phỏng, tư thế hình nộm và tổng thời lượng trong lịch sinh hoạt 48 giờ.')
    t7_headers = ['Cấu hình (A_B)', 'Vị trí & Tư thế BN A', 'Vị trí & Tư thế BN B', 'Tổng t (h)', 'Đặc điểm che chắn hình học giữa A và B']
    t7_rows = [
        ['Bed_Bed',        'Giường A (nằm ngửa)',  'Giường B (nằm ngửa)',  '26,75', 'Khoảng cách xa (3,63 m), bị chắn hoàn toàn bởi vách bê tông 200 mm cao 3 m'],
        ['Sofa_Bed',       'Sofa A (ngồi)',        'Giường B (nằm ngửa)',  '5,00',  'Chắn xuyên góc qua vách bê tông 200 mm'],
        ['Bed_Sofa',       'Giường A (nằm ngửa)',  'Sofa B (ngồi)',        '5,00',  'Chắn xuyên góc qua vách bê tông 200 mm'],
        ['Sofa_Sofa',      'Sofa A (ngồi)',        'Sofa B (ngồi)',        '4,00',  'Ngồi đấu lưng cách nhau chỉ ~0,91 m qua đúng 200 mm bê tông (ăn uống, trò chuyện)'],
        ['WC_Bed',         'WC (ngồi)',            'Giường B (nằm ngửa)',  '1,80',  'Đường tia đi qua cửa gỗ WC 40 mm (không chì), khoảng cách ~4,09 m'],
        ['Bed_WC',         'Giường A (nằm ngửa)',  'WC (ngồi)',            '1,60',  'Bị chắn xuyên chéo qua tường bê tông WC 200 mm + khoảng cách xa (~5,14 m)'],
        ['Sink_Bed',       'Bồn rửa (đứng)',       'Giường B (nằm ngửa)',  '1,00',  'Đường tia dài (~4,00 m), bị chắn một phần góc tường ngăn'],
        ['Bed_Sink',       'Giường A (nằm ngửa)',  'Bồn rửa (đứng)',       '1,00',  'Cùng phía khoang A, không có tường ngăn trực tiếp (~2,28 m)'],
        ['WC_Sofa',        'WC (ngồi)',            'Sofa B (ngồi)',        '0,75',  'Đường tia đi qua cửa gỗ WC 40 mm hướng về sofa B (~3,45 m)'],
        ['Sofa_WC',        'Sofa A (ngồi)',        'WC (ngồi)',            '0,40',  'Bị chắn qua vách bê tông WC 200 mm (~3,76 m)'],
        ['CorridorB_Bed',  'Hành lang B (đứng)',   'Giường B (nằm ngửa)',  '0,20',  'BN A đi ngang cửa WC qua khoang B, không che chắn (~1,95 m)'],
        ['CorridorB_Sofa', 'Hành lang B (đứng)',   'Sofa B (ngồi)',        '0,20',  'BN A đi qua rất gần BN B đang ngồi sofa (~1,21 m), không che chắn'],
        ['Sofa_CorridorA', 'Sofa A (ngồi)',        'Hành lang A (đứng)',   '0,20',  'BN B đi qua khoang A tới bồn rửa rất gần sofa A (~1,16 m), không che chắn'],
        ['Bed_CorridorA',  'Giường A (nằm ngửa)',  'Hành lang A (đứng)',   '0,10',  'BN B đi qua khoang A khi A nằm giường (~2,10 m), không che chắn'],
        {'cells': ['TỔNG CỘNG', '14 trạng thái', '28 mô phỏng (A→B & B→A)', '48,00', 'Ghép thành 48 khung giờ liên tục từ 09:00 Ngày 1 đến 09:00 Ngày 3'], 'highlight': True},
    ]
    add_academic_table(doc, t7_headers, t7_rows, [2.7, 3.0, 3.0, 1.4, 6.4],
                       [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT,
                        WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.LEFT],
                       font_size=8.3)

    # ==================================================================
    # SECTION 3: KẾT QUẢ VÀ THẢO LUẬN
    # ==================================================================
    add_h1(doc, '3. KẾT QUẢ VÀ THẢO LUẬN')

    # --- 3.1 ---
    add_h2(doc, '3.1. Kết quả kiểm chuẩn hằng số gamma (Kγ)')

    add_body_para(doc,
        'Trước khi chạy chuỗi mô phỏng phòng cách ly, bài toán kiểm chuẩn Kγ được thực hiện với 500.000 photon sơ cấp (tương đương '
        '472.817,3 phân rã hạt nhân I-131; ghi nhận 497.498 lượt xuyên qua mặt cầu R = 1,000 m, phần nhỏ ~0,5% bị cắt bỏ là tia X '
        'Xe L năng lượng 4,11 keV nằm dưới ngưỡng δ = 20 keV). Kết quả đối chiếu cả ba phương pháp trình bày tại Bảng 8.'
    )

    add_table_caption(doc, 'Bảng 8.', 'Kết quả kiểm chuẩn hằng số gamma (Kγ) của nguồn I-131 23 vạch trong Geant4 11.4.')
    t8_headers = ['Đại lượng kiểm chuẩn', 'Geant4 11.4 mô phỏng', 'Giá trị giải tích / Chuẩn tài liệu', 'Sai lệch tương đối', 'Đánh giá']
    t8_rows = [
        ['Γδ (Air Kerma, δ = 20 keV)\n[µGy·m²/(MBq·h)]', '0,05192 ± 0,00002\n(± 0,04%)', '0,05193 (giải tích ICRP 107)\n0,05220 (Smith & Stabin 2012 [8])', '−0,01% (vs giải tích)\n−0,54% (vs tài liệu)', 'ĐẠT\n(PASS)'],
        ['ΓH*(10) (Liều môi trường)\n[µSv·m²/(MBq·h)]', '0,06579', '0,06580 (ICRP 74)\n~0,065–0,066 (IAEA SRS 63 [6])', '−0,02%', 'ĐẠT\n(PASS)'],
        ['Γtissue (Edep trực tiếp vỏ CPE)\n[µGy·m²/(MBq·h)]', '0,05933 ± 0,00092\n(± 1,56%)', '~0,0580 (~1,11 × Γδ)', '+2,29% (trong ±1,5σ)', 'ĐẠT\n(PASS)'],
    ]
    add_academic_table(doc, t8_headers, t8_rows, [4.2, 3.3, 4.3, 2.9, 1.8],
                       [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                        WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER],
                       font_size=8.6)

    add_body_para(doc,
        'Giá trị Γδ mô phỏng trùng khớp gần như tuyệt đối với tính toán giải tích từ phổ ICRP 107 (−0,01%) và sai lệch chỉ −0,54% '
        'so với giá trị công bố của Smith & Stabin (2012) [8] (sự khác biệt nhỏ 0,5% xuất phát từ cách chọn ngưỡng cắt tia X năng '
        'lượng thấp và bộ số liệu ENSDF cập nhật). Đồng thời, phép đo trực tiếp năng lượng lắng đọng trong vỏ mô mềm CPE cho kết quả '
        '0,05933 ± 0,00092 µGy·m²/(MBq·h), phù hợp chặt chẽ với tỷ số (μen/ρ)mô/(μen/ρ)khí ≈ 1,11. Kết quả này xác nhận rằng phổ '
        '23 vạch I-131, hệ số chuẩn hóa tổng hiệu suất phát xạ, đơn vị quy đổi và vật lý vận chuyển G4EmStandardPhysics_option4 đều '
        'hoàn toàn chính xác.'
    )

    # --- 3.2 ---
    add_h2(doc, '3.2. Phân bố suất liều hiệu dụng tức thời theo 14 cấu hình không gian')

    add_body_para(doc,
        'Bảng 9 và Hình 3 trình bày suất liều hiệu dụng tức thời tại hoạt độ ban đầu A0 = 5550 MBq (150 mCi) của toàn bộ 14 cấu '
        'hình không gian cho cả hai chiều chiếu xạ A → B (bệnh nhân A là nguồn, B là đích) và B → A (bệnh nhân B là nguồn, A là đích).'
    )

    add_table_caption(doc, 'Bảng 9.', 'Suất liều hiệu dụng tức thời tại A0 = 5550 MBq và độ bất định thống kê của 14 cấu hình không gian (500.000 photon/cấu hình).')
    t9_headers = ['Cấu hình (A_B)', 'e (A→B)\n[Sv/(Bq·s)]', 'Suất liều A→B\n(µSv/h)', 'Sai số\nA→B', 'Hits\nA→B',
                  'e (B→A)\n[Sv/(Bq·s)]', 'Suất liều B→A\n(µSv/h)', 'Sai số\nB→A', 'Hits\nB→A']
    t9_rows = [
        ['CorridorB_Sofa', '4,403×10⁻¹⁸', '87,97', '5,9%',  '10.159', '5,305×10⁻¹⁸', '106,00', '8,5%',  '11.849'],
        ['Sofa_CorridorA', '4,295×10⁻¹⁸', '85,82', '6,7%',  '11.271', '4,083×10⁻¹⁸', '81,58',  '7,3%',  '9.518'],
        ['CorridorB_Bed',  '9,133×10⁻¹⁹', '18,25', '13,8%', '4.526',  '1,155×10⁻¹⁸', '23,07',  '8,6%',  '3.935'],
        ['Bed_Sink',       '9,736×10⁻¹⁹', '19,45', '7,7%',  '3.562',  '8,642×10⁻¹⁹', '17,27',  '12,7%', '4.048'],
        ['Bed_CorridorA',  '9,707×10⁻¹⁹', '19,40', '6,4%',  '3.898',  '7,494×10⁻¹⁹', '14,97',  '7,5%',  '4.287'],
        ['Sofa_Sofa',      '5,664×10⁻¹⁹', '11,32', '9,4%',  '1.320',  '5,125×10⁻¹⁹', '10,24',  '8,5%',  '1.318'],
        ['WC_Bed',         '1,797×10⁻¹⁹', '3,59',  '15,1%', '811',    '2,204×10⁻¹⁹', '4,40',   '22,8%', '554'],
        ['WC_Sofa',        '1,614×10⁻¹⁹', '3,22',  '26,4%', '631',    '1,717×10⁻¹⁹', '3,43',   '32,8%', '658'],
        ['Sink_Bed',       '8,720×10⁻²⁰', '1,74',  '11,2%', '775',    '1,986×10⁻¹⁹', '3,97',   '34,4%', '652'],
        ['Sofa_Bed',       '6,756×10⁻²⁰', '1,35',  '28,0%', '338',    '5,465×10⁻²⁰', '1,09',   '20,9%', '286'],
        ['Bed_Sofa',       '6,230×10⁻²⁰', '1,24',  '27,5%', '249',    '2,465×10⁻²⁰', '0,49',   '14,6%', '324'],
        ['Bed_Bed',        '3,205×10⁻²⁰', '0,64',  '32,2%', '171',    '6,544×10⁻²⁰', '1,31',   '57,9%', '152'],
        ['Bed_WC',         '1,490×10⁻²⁰', '0,30',  '48,5%', '58',     '3,509×10⁻²¹', '0,07',   '18,6%', '68'],
        ['Sofa_WC',        '1,492×10⁻²⁰', '0,30',  '49,7%', '71',     '6,971×10⁻²¹', '0,14',   '37,0%', '77'],
    ]
    add_academic_table(doc, t9_headers, t9_rows, [2.7, 2.0, 1.6, 1.2, 1.3, 2.0, 1.6, 1.2, 1.3],
                       [WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.RIGHT]*8, font_size=8.0)

    add_figure(doc, 'fig3_dose_rates_14configs.png', 'Hình 3.',
               'Phân bố suất liều hiệu dụng tức thời tại A0 = 5550 MBq (µSv/h) cho 14 cấu hình không gian ở hai chiều '
               'A → B và B → A: (a) nhóm cấu hình suất liều cao/không che chắn; (b) nhóm cấu hình có che chắn bê tông/khoảng cách xa.',
               width_cm=16.4)

    add_body_para(doc,
        'Phân tích cơ chế vật lý từ Bảng 9 và Hình 3 rút ra bốn quy luật nổi bật:'
    )
    add_bullet_para(doc, 'Điểm nóng bức xạ tại hành lang mở chung (81,6–106,0 µSv/h): ',
        'Hai cấu hình CorridorB_Sofa và Sofa_CorridorA có suất liều cao vượt trội (gấp ~100 lần so với trạng thái ngủ Bed_Bed) '
        'do khoảng cách giữa hai bệnh nhân rút xuống chỉ ~1,16–1,21 m và hoàn toàn không có vách ngăn che chắn. Tương tự, khi '
        'bệnh nhân B đứng tại bồn rửa (Bed_Sink: 17,3–19,5 µSv/h) hoặc đi qua hành lang gần giường (15,0–23,1 µSv/h), tia gamma '
        'chiếu thẳng không qua bê tông tạo suất liều cao thứ hai.')
    add_bullet_para(doc, 'Hiệu ứng truyền qua chùm rộng tại cấu hình Sofa_Sofa (10,24–11,32 µSv/h): ',
        'Mặc dù bị ngăn bởi tường bê tông 200 mm, do hai ghế sofa đặt sát hai mặt vách ngăn (tâm cách tâm ~0,91 m), suất liều '
        'không che chắn tại cự ly này đạt ~110–140 µSv/h. Bức xạ truyền qua tường bê tông 200 mm kết hợp hệ số tích lũy tán xạ '
        '(broad-beam buildup) và sự làm cứng phổ (hardening) của hai vạch 637 keV và 723 keV cho hệ số truyền qua hiệu dụng '
        'khoảng 8–10%, hoàn toàn phù hợp với đường cong truyền qua bê tông chùm rộng của IAEA SRS 63 [6].')
    add_bullet_para(doc, 'Tính bất đối xứng mạnh ở khu vực nhà vệ sinh (WC_Bed vs Bed_WC): ',
        'Do cửa WC gỗ dày 40 mm không bọc chì mở thẳng về phía khoang B, cấu hình WC_Bed (A trong WC, B nằm giường B) có suất '
        'liều 3,59–4,40 µSv/h — cao gấp 12 đến 60 lần so với cấu hình Bed_WC (A nằm giường A, B trong WC: chỉ 0,07–0,30 µSv/h) '
        'vì tia từ WC sang giường A bị chắn xuyên chéo qua tường bê tông WC dày > 250 mm hiệu dụng.')
    add_bullet_para(doc, 'Hiệu quả che chắn vượt trội của tường bê tông 200 mm cao kín trần 3 m (Bed_Bed: 0,64–1,31 µSv/h): ',
        'Trạng thái chiếm phần lớn thời gian nằm viện (26,75/48 giờ ≈ 55,7%) được giảm xuống mức suất liều rất thấp (~1 µSv/h '
        'ngay cả ở hoạt độ cực đại 5550 MBq), khẳng định vai trò quyết định của việc xây vách ngăn kín trần không để khe hở.')

    # --- 3.3 ---
    add_h2(doc, '3.3. Tổng liều hiệu dụng tích lũy 48 giờ – So sánh Phương án B, Phương án A và 4 mô hình động học')

    add_body_para(doc,
        'Kết quả tích phân tổng liều hiệu dụng trong 48 giờ theo 4 mô hình động học sinh học và hai phương pháp ghép lịch sinh '
        'hoạt (Phương án B thời gian thực so với Phương án A tĩnh) được tổng hợp trong Bảng 10 và minh họa ở Hình 4.'
    )

    add_table_caption(doc, 'Bảng 10.', 'Tổng liều hiệu dụng tích lũy trong 48 giờ (µSv) theo 4 mô hình động học, so sánh Phương án B (thời gian thực) và Phương án A (tĩnh).')
    t10_headers = ['Mô hình động học thải trừ', 'Chiều chiếu', 'Phương án B: Thời gian thực (µSv)', 'Phương án A: Tĩnh fi=ti/48 (µSv)', 'Chênh lệch (B vs A)', '% so với 300 µSv/đợt']
    t10_rows = [
        {'cells': ['DTC THW chuẩn (Lee & Park 2010)\nTeff = 16,0 h [CHÍNH]', 'A → B', '70,27 ± 3,45', '61,60 ± 3,30', '+14,1%', '23,4%'], 'highlight': True},
        {'cells': ['DTC THW chuẩn (Lee & Park 2010)\nTeff = 16,0 h [CHÍNH]', 'B → A', '74,93 ± 8,12', '67,07 ± 8,82', '+11,7%', '25,0%'], 'highlight': True},
        ['DTC THW bảo thủ (Al Aamri 2019)\nTeff = 16,5 h', 'A → B', '71,53 ± 3,52', '62,93 ± 3,37', '+13,7%', '23,8%'],
        ['DTC THW bảo thủ (Al Aamri 2019)\nTeff = 16,5 h', 'B → A', '76,31 ± 8,32', '68,52 ± 9,01', '+11,4%', '25,4%'],
        ['DTC Hai hàm mũ (85% 11,5 h + 15% 96 h)\nMEDIRAD / IAEA', 'A → B', '67,41 ± 3,31', '59,18 ± 3,17', '+13,9%', '22,5%'],
        ['DTC Hai hàm mũ (85% 11,5 h + 15% 96 h)\nMEDIRAD / IAEA', 'B → A', '71,95 ± 7,84', '64,44 ± 8,47', '+11,7%', '24,0%'],
        ['DTC rhTSH (Remy 2008)\nTeff = 10,5 h', 'A → B', '53,48 ± 2,54', '44,26 ± 2,37', '+20,8%', '17,8%'],
        ['DTC rhTSH (Remy 2008)\nTeff = 10,5 h', 'B → A', '56,63 ± 5,67', '48,19 ± 6,33', '+17,5%', '18,9%'],
    ]
    add_academic_table(doc, t10_headers, t10_rows, [4.6, 1.5, 3.0, 2.9, 2.1, 2.4],
                       [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.RIGHT,
                        WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT],
                       font_size=8.4)

    add_figure(doc, 'fig4_48h_total_and_breakdown.png', 'Hình 4.',
               '(a) So sánh tổng liều hiệu dụng 48 giờ theo 4 mô hình động học giữa Phương án B (thời gian thực) và Phương án A (tĩnh); '
               '(b) Tỷ trọng đóng góp của từng nhóm hoạt động vào tổng liều 48 giờ (mô hình chính Lee & Park 2010, Phương án B).',
               width_cm=16.4)

    add_body_para(doc,
        'Ba nhận xét quan trọng có ý nghĩa thực tiễn cao được rút ra từ Hình 4 và Bảng 10: '
        'Thứ nhất, Phương án B (lịch thời gian thực) luôn cho tổng liều cao hơn Phương án A (tính tĩnh) từ +11,4% đến +14,1% ở '
        'nhóm bệnh nhân THW (và tới +20,8% ở nhóm rhTSH thải trừ nhanh). Nguyên nhân vật lý hoàn toàn rõ ràng: các hoạt động '
        'suất liều cao ban ngày (ăn trưa/ăn tối trên sofa, đi vệ sinh do uống nhiều nước, rửa tay tại bồn rửa) tập trung dày đặc '
        'trong 13 giờ đầu sau uống thuốc khi hoạt độ còn tới 57–100% A0, trong khi các khoảng ngủ đêm kéo dài (Bed_Bed) lại rơi '
        'vào giai đoạn hoạt độ đã suy giảm mạnh. Điều này chứng minh việc sử dụng Phương án B là cần thiết để không đánh giá thấp '
        'liều thực tế. '
        'Thứ hai, cơ cấu đóng góp liều (Hình 4b) cho thấy Sofa_Sofa (4 giờ) là nguồn đóng góp đơn lẻ lớn nhất (32,0% chiều A → B '
        'và 27,2% chiều B → A), ngay sau đó là nhóm đi qua hành lang mở chung — chỉ chiếm vỏn vẹn 0,7 giờ (42 phút, tức 1,46% tổng '
        'thời gian nằm viện) nhưng gây ra tới 27,9–28,4% tổng liều tích lũy 48 giờ! Trong khi đó, 26,75 giờ ngủ trên giường (55,7% '
        'thời gian) chỉ đóng góp 9,2–17,7% tổng liều. '
        'Thứ ba, kết quả nhạy cảm rõ rệt với phác đồ chuẩn bị bệnh nhân: nhóm tiêm rhTSH (Teff = 10,5 h) giảm được tới ~24% tổng '
        'liều chéo so với nhóm ngưng hormone tuyến giáp THW (53,5–56,6 µSv so với 70,3–74,9 µSv), trong khi mô hình hai hàm mũ cho '
        'kết quả sai khác dưới 4% so với mô hình một hàm mũ chuẩn Lee & Park (2010).'
    )

    # --- 3.4 ---
    add_h2(doc, '3.4. Đối chiếu với kết quả MCNP tham khảo, đánh giá an toàn bức xạ và hạn chế')

    add_body_para(doc,
        'Khi đối chiếu với kết quả mô phỏng MCNP tham khảo cho cùng mặt bằng phòng (A → B: 182 µSv; B → A: 230 µSv), kết quả '
        'Geant4 thực tế của nghiên cứu này (70,27 ± 3,45 µSv và 74,93 ± 8,12 µSv) thấp hơn khoảng 2,6–3,1 lần nhưng giữ nguyên '
        'quy luật bất đối xứng cùng chiều (B → A cao hơn A → B do khoang B hẹp hơn và cửa WC mở trực tiếp về phía B). Bảng 11 '
        'và Hình 5 phân rã định lượng bốn nguyên nhân vật lý tạo nên khoảng cách này.'
    )

    add_table_caption(doc, 'Bảng 11.', 'Phân tích đối chiếu định lượng giữa mô phỏng Geant4 trong nghiên cứu này và bài toán MCNP tham khảo / tài liệu công bố.')
    t11_headers = ['Yếu tố mô hình hóa', 'Mô hình MCNP tham khảo / Bảo thủ (Jang 2016 [12])', 'Mô hình Geant4 11.4 (Nghiên cứu này)', 'Hệ số giảm liều định lượng']
    t11_rows = [
        ['1. Động học thải trừ sinh học', 'Chỉ tính phân rã vật lý (T1/2 = 8,02 ngày; ∫₀⁴⁸ = 44,1 h) hoặc giữ hoạt độ cố định', 'Thải trừ sinh học lâm sàng DTC THW (Teff = 16,0 h; ∫₀⁴⁸ = 20,2 h) [9]', '÷ 2,18 lần\n(Yếu tố chi phối lớn nhất)'],
        ['2. Mô hình nguồn & tự hấp thụ cơ thể', 'Nguồn điểm / phân bố đơn giản trong hình trụ', 'Nguồn thể tích phân bố có trọng số cơ quan trong hình nộm Voxel 80 kg [13, 15]', '÷ 1,25 – 1,40 lần'],
        ['3. Chiều cao vách ngăn trung tâm', 'Vách ngăn thấp / có khe hở trên trần cho phép tán xạ góc nhỏ (ceiling-shine)', 'Toàn bộ tường & vách ngăn bê tông 200 mm cao sát trần 3,0 m không khe hở', '÷ 1,05 – 1,15 lần\n(giảm mạnh ở Bed_Bed)'],
        ['4. Đại lượng đo liều', 'Liều tương đương môi trường H*(10) hoặc liều toàn thân đơn giản', 'Liều hiệu dụng E = Σ wT HT trên 15 cơ quan đích chuẩn ICRP 103 [2]', '÷ 1,05 – 1,12 lần\n(E/H*(10) ≈ 0,88–0,95)'],
        {'cells': ['TỔNG HỢP KẾT QUẢ 48 GIỜ', 'A → B: 182 µSv | B → A: 230 µSv', 'A → B: 70,27 ± 3,45 µSv | B → A: 74,93 ± 8,12 µSv', 'Nhất quán vật lý hoàn toàn\n(tích các hệ số ≈ 2,9–3,3×)'], 'highlight': True},
    ]
    add_academic_table(doc, t11_headers, t11_rows, [3.2, 4.7, 5.1, 3.5],
                       [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER],
                       font_size=8.4)

    add_figure(doc, 'fig5_comparison_mcnp_and_safety.png', 'Hình 5.',
               '(a) Đối chiếu tổng liều 48 giờ giữa Geant4 (Phương án A và B), MCNP tham khảo và ngưỡng ràng buộc an toàn IAEA SSG-46; '
               '(b) Sơ đồ phân rã từng yếu tố vật lý giải thích sự chuyển dịch từ giá trị MCNP bảo thủ (trung bình 206 µSv) về Geant4 thực tế (72,6 µSv).',
               width_cm=16.4)

    add_body_para(doc,
        'Về mặt an toàn bức xạ, theo khuyến cáo của ICRP 103 [2] và IAEA SSG-46 [7], giới hạn liều hiệu dụng đối với công chúng '
        'là 1000 µSv/năm (1 mSv/năm) và ngưỡng ràng buộc liều điển hình cho mỗi đợt tiếp xúc/điều trị là 300 µSv/đợt (riêng người '
        'chăm sóc được phép tới 5000 µSv/đợt). Mức liều chiếu chéo nhận được trong phòng cách ly hai giường tường bê tông 200 mm '
        'cao kín trần (70,3–74,9 µSv, ngay cả trong kịch bản bảo thủ Al Aamri 2019 cũng chỉ đạt 76,3 µSv) chỉ tương đương khoảng '
        '25% ngưỡng ràng buộc 300 µSv/đợt và ~7,5% giới hạn công chúng hàng năm — đồng thời nhỏ hơn hàng chục nghìn lần so với liều '
        'điều trị nội chiếu bản thân bệnh nhân đang nhận. Kết quả này tương đồng về mặt kết luận an toàn với nghiên cứu phòng hai '
        'giường tại Hàn Quốc của Jang và cộng sự (2016) [12].'
    )

    add_body_para(doc,
        'Từ phân tích định lượng các điểm nóng liều, nghiên cứu đề xuất ba biện pháp tối ưu hóa thực hành lâm sàng theo nguyên lý '
        'ALARA (không tốn thêm chi phí xây dựng): (1) khuyến khích hai bệnh nhân ngồi ăn hoặc nghỉ trên ghế sofa lệch giờ nhau '
        'trong 24 giờ đầu (chuyển Sofa_Sofa sang Sofa_Bed giúp giảm tới ~25–30% tổng liều); (2) hạn chế đứng trò chuyện hoặc dừng '
        'lại tại hành lang mở chung (rút ngắn thời gian đi qua khu vực không che chắn xuống mức tối thiểu); và (3) hướng dẫn bệnh '
        'nhân uống đủ nước, xả nước bồn cầu hai lần sau mỗi lượt sử dụng WC chung nhằm giảm tồn lưu hoạt độ bề mặt và phơi nhiễm '
        'chéo tại nhà vệ sinh như khuyến nghị của Ejeh và cộng sự (2014) [16].'
    )

    add_body_para(doc,
        'Về hạn chế và hướng phát triển, trong đợt chạy chuẩn 500.000 photon/cấu hình, độ bất định thống kê của tổng liều 48 giờ đã '
        'đạt mức tốt (4,9% cho chiều A → B và 10,8% cho chiều B → A), tuy nhiên một số cấu hình che chắn sâu qua tường bê tông dày '
        'có số lượt va chạm thấp (như Bed_Bed: 152–171 hits; Bed_WC: 58–68 hits) vẫn còn sai số tương đối cao (32–58%). Bộ mã nguồn '
        'Geant4 đã tích hợp sẵn tập lệnh sản xuất (run_all_configs.mac với 10⁷ photon/cấu hình) cùng khả năng nạp trực tiếp bộ '
        'dữ liệu voxel chính thức ICRP 110 AM/AF (độ phân giải 2,137 × 2,137 × 8,0 mm³) và mở rộng thêm biến thiên mật độ bê tông '
        '(2,20–2,40 g/cm³) cho các nghiên cứu hoàn thiện tiếp theo.'
    )

    # ==================================================================
    # SECTION 4: KẾT LUẬN
    # ==================================================================
    add_h1(doc, '4. KẾT LUẬN')

    add_body_para(doc,
        'Nghiên cứu đã xây dựng, kiểm chuẩn và vận hành thành công mô hình mô phỏng Monte Carlo bằng chương trình Geant4 11.4 [MT] '
        'để đánh giá liều hiệu dụng chiếu ngoài giữa hai bệnh nhân điều trị I-131 (5550 MBq/người) trong phòng cách ly hai giường '
        'trong thời gian 48 giờ. Các kết quả chính đạt được bao gồm:'
    )
    add_bullet_para(doc, '1. Hoàn thiện mô hình vật lý và hình học chuẩn xác: ',
        'Toàn bộ tường bao và vách ngăn bê tông dày 200 mm (ρ = 2,30 g/cm³) cao kín trần 3,0 m, cửa chính 3 mm Pb, cửa WC gỗ '
        '40 mm cùng 14 cấu hình không gian của hai hình nộm Voxel ICRP 103 ba tư thế (nằm ngửa, ngồi, đứng) đã được kiểm tra '
        '0 lỗi chồng lấn. Nguồn phát xạ sử dụng đầy đủ phổ 23 vạch photon I-131 theo ICRP 107 phân bố có trọng số theo 5 vùng cơ '
        'quan phù hợp bệnh cảnh ung thư tuyến giáp sau phẫu thuật.')
    add_bullet_para(doc, '2. Kiểm chuẩn thành công hằng số gamma (Kγ): ',
        'Hằng số Air Kerma đạt Γδ = 0,05192 ± 0,00002 µGy·m²/(MBq·h) (sai lệch −0,01% so với giải tích ICRP 107 và −0,54% so với '
        'chuẩn Smith & Stabin 2012), hằng số ΓH*(10) = 0,06579 µSv·m²/(MBq·h) và phép đo lắng đọng trực tiếp trong vỏ mô mềm CPE '
        'đạt 0,05933 ± 0,00092 µGy·m²/(MBq·h), khẳng định độ tin cậy của toàn bộ chuỗi mô phỏng.')
    add_bullet_para(doc, '3. Định lượng chính xác liều hiệu dụng 48 giờ theo thời gian thực: ',
        'Với mô hình động học thải trừ sinh học lâm sàng DTC THW (Teff = 16,0 giờ) ghép lịch sinh hoạt thời gian thực (Phương án B), '
        'tổng liều hiệu dụng tích lũy đạt 70,27 ± 3,45 µSv (A → B) và 74,93 ± 8,12 µSv (B → A), cao hơn 11,7–14,1% so với cách '
        'tính tĩnh (Phương án A). Hai nguồn đóng góp chi phối là cấu hình Sofa_Sofa (27–32%) và việc đi qua hành lang mở chung '
        '(27,9–28,4% dù chỉ chiếm 42 phút).')
    add_bullet_para(doc, '4. Khẳng định tính an toàn bức xạ của phòng cách ly hai giường: ',
        'Liều chiếu chéo chỉ chiếm ~25% ngưỡng ràng buộc 300 µSv/đợt và ~7,5% giới hạn liều công chúng 1000 µSv/năm theo IAEA SSG-46 '
        'và ICRP 103, hoàn toàn khả thi để triển khai lâm sàng kết hợp hướng dẫn sinh hoạt lệch giờ tại sofa và hành lang.')

    # ==================================================================
    # TÀI LIỆU THAM KHẢO
    # ==================================================================
    add_h1(doc, 'TÀI LIỆU THAM KHẢO')

    refs = [
        '[1] Dương Thanh Tài, Hoàng Đức Tuân, Lương Thị Oanh, Trương Thị Hồng Loan, Nguyễn Đông Sơn, "Mô phỏng máy gia tốc tuyến tính bằng phương pháp Monte Carlo dùng chương trình EGSnrc," Tạp chí Phát triển Khoa học & Công nghệ: Chuyên san Khoa học Tự nhiên, tập 2, số 4, tr. 103–111, 2018.',
        '[2] ICRP, "The 2007 Recommendations of the International Commission on Radiological Protection," ICRP Publication 103, Ann. ICRP, vol. 37, no. 2–4, pp. 1–332, 2007.',
        '[3] ICRP, "Nuclear Decay Data for Dosimetric Calculations," ICRP Publication 107, Ann. ICRP, vol. 38, no. 3, pp. 1–96, 2008.',
        '[4] ICRP, "Adult Reference Computational Phantoms," ICRP Publication 110, Ann. ICRP, vol. 39, no. 2, pp. 1–165, 2009.',
        '[5] J. Allison et al., "Recent developments in Geant4," Nuclear Instruments and Methods in Physics Research Section A, vol. 835, pp. 186–225, 2016.',
        '[6] IAEA, "Release of Patients After Radionuclide Therapy," Safety Reports Series No. 63, International Atomic Energy Agency, Vienna, 2009.',
        '[7] IAEA, "Radiation Protection and Safety in Medical Uses of Ionizing Radiation," Specific Safety Guide No. SSG-46, International Atomic Energy Agency, Vienna, 2018.',
        '[8] D. S. Smith and M. G. Stabin, "Exposure rate constants and lead shielding values for over 1,100 radionuclides," Health Physics, vol. 102, no. 3, pp. 271–291, 2012.',
        '[9] J.-I. Lee and S.-Y. Park, "Effective half-life of I-131 in patients with differentiated thyroid cancer after thyroid hormone withdrawal," Nuclear Medicine and Molecular Imaging, vol. 44, pp. 253–258, 2010.',
        '[10] M. Al Aamri, R. Ravichandran, J. P. Binukumar, and N. Al Balushi, "Therapeutic applications of radioactive 131Iodine: Procedures and incidents with emphasis on radiation safety," World Journal of Nuclear Medicine, vol. 18, no. 1, pp. 42–48, 2019.',
        '[11] H. Remy, I. Borget, S. Leboulleux, N. Guilabert, F. Lavielle, J. Garsi, et al., "131I effective half-life and dosimetry in thyroid cancer patients," Journal of Nuclear Medicine, vol. 49, no. 9, pp. 1445–1450, 2008.',
        '[12] D.-G. Jang, S.-J. Ko, C.-S. Kim, and J.-H. Kim, "Evaluation of stability using Monte Carlo simulation in 2 people isolation treatment room of radiation iodine," Journal of Radiological Science and Technology, vol. 39, no. 3, pp. 385–390, 2016.',
        '[13] N. T. P. Thao, N. T. Trung, and N. D. Son, "Merging of two voxel phantoms in Monte Carlo simulation for radiation protection," Physica Medica, vol. 68, pp. 41–46, 2019.',
        '[14] N. T. P. Thao, N. T. Trung, and N. D. Son, "Monte Carlo simulation of external effective dose for a family member in close contact with a 131I thyroid cancer patient," Radiation Protection Dosimetry, vol. 190, no. 4, pp. 412–418, 2020.',
        '[15] A. Rajkhan, M. A. Al-Ghamdi, et al., "GAMOS/DICOM simulation on occupational effective dose due to 131I administration," Journal of King Abdulaziz University: Engineering Sciences, vol. 30, no. 1, pp. 65–78, 2019.',
        '[16] J. E. Ejeh, K. S. Adedapo, A. A. Adebayo, et al., "Radiation monitoring of nuclear medicine toilet facilities following 131I therapy," Molecular Imaging and Radionuclide Therapy, vol. 23, no. 2, pp. 60–63, 2014.',
        '[17] MEDIRAD Consortium, "Deliverable D3.7: Biokinetic Model for Treatment Planning in Differentiated Thyroid Cancer," Horizon 2020 Euratom Project No. 755523, 2021.',
        '[18] ICRP, "Radiation Dose to Patients from Radiopharmaceuticals: A Compendium of Current Information Related to Frequently Used Substances," ICRP Publication 128, Ann. ICRP, vol. 44, no. 2S, pp. 1–321, 2015.',
    ]
    for r in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.75)
        p.paragraph_format.first_line_indent = Cm(-0.75)
        p.paragraph_format.line_spacing = 1.12
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2.5)
        style_run(p.add_run(r), size=9.5)

    # ==================================================================
    # ENGLISH TITLE + ABSTRACT + KEYWORDS (modeled on Page 9 of Dương Thanh Tài et al. 2018)
    # ==================================================================
    p_sep = doc.add_paragraph()
    p_sep.paragraph_format.space_before = Pt(12)
    p_sep.paragraph_format.space_after = Pt(6)
    add_bottom_border_to_para(p_sep, color_hex=NAVY_HEX, sz='8')

    p_etitle = doc.add_paragraph()
    p_etitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_etitle.paragraph_format.space_before = Pt(4)
    p_etitle.paragraph_format.space_after = Pt(6)
    style_run(p_etitle.add_run(
        'MONTE CARLO SIMULATION OF CROSS-PATIENT EFFECTIVE DOSE IN A TWO-BED '
        'I-131 ISOLATION ROOM USING GEANT4'
    ), size=12, bold=True, color=NAVY_RGB)

    p_eabs = doc.add_paragraph()
    p_eabs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_eabs.paragraph_format.line_spacing = 1.15
    p_eabs.paragraph_format.space_after = Pt(4)
    style_run(p_eabs.add_run('Abstract: '), size=10.2, bold=True, color=NAVY_RGB)
    style_run(p_eabs.add_run(
        'In high-activity radioiodine (I-131, 5550 MBq = 150 mCi) therapy for differentiated thyroid cancer, '
        'accommodating two patients in a shared isolation room alleviates isolation-induced psychological distress '
        'and hospital capacity bottlenecks, yet requires accurate quantification of external cross-patient effective dose. '
        'This study employs the Geant4 11.4 multi-threaded Monte Carlo toolkit (G4EmStandardPhysics_option4) to evaluate '
        'ICRP 103 effective doses accumulated over 48 hours of inpatient isolation. All room perimeter walls and the central '
        'partition wall (main room 4770 × 4170 mm, shared WC 1475 × 1470 mm) are modeled as 200 mm solid concrete '
        '(ρ = 2.30 g/cm³) extending full height to the 3.0 m ceiling with zero gap. The radiation source incorporates the '
        'complete 23-line I-131 photon spectrum (ICRP 107) sampled with organ-weighted volumetric activity inside three-posture '
        'anatomical ICRP 103 voxel phantoms (supine, bent-leg sitting, and standing). Built-in specific gamma-ray constant '
        'benchmarking confirms Γδ = 0.05192 ± 0.00002 µGy·m²/(MBq·h), agreeing within −0.01% of the analytical ICRP 107 value '
        'and −0.54% of the reference literature (0.05220 µGy·m²/(MBq·h)). Coupling 14 spatial room configurations with a '
        'real-time 48-hour inpatient schedule (Option B) and clinical biokinetic clearance (Teff = 16.0 h) yields total '
        'effective doses of 70.27 ± 3.45 µSv (A → B) and 74.93 ± 8.12 µSv (B → A), exceeding static time-averaged estimates '
        '(Option A: 61.60 and 67.07 µSv) by 11.7–14.1%. These doses represent only ~25% of the typical 300 µSv per-episode '
        'dose constraint and ~7.5% of the 1000 µSv annual public limit, confirming the radiological safety of the 200 mm '
        'full-height concrete two-bed isolation room design.'
    ), size=10.0)

    p_ekw = doc.add_paragraph()
    p_ekw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    style_run(p_ekw.add_run('Keywords: '), size=10.0, bold=True, color=NAVY_RGB)
    style_run(p_ekw.add_run(
        'Geant4, Monte Carlo simulation, I-131 therapy, two-bed isolation room, ICRP 103 effective dose, '
        'voxel phantom, gamma constant validation, biokinetic clearance.'
    ), size=10.0, italic=True)

    doc.save(str(OUT_DOCX))
    print(f'Successfully generated Word report: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)')


if __name__ == '__main__':
    build_document()
