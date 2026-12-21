from __future__ import annotations

import re
from pathlib import Path

from PIL import Image
from docx import Document
from docx.table import Table
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "RoomBridge_Final_Year_Project_Report_Ahtasham_Ali_Mustafa_IEEE.docx"
SOURCE_MARKDOWN = ROOT / "SRS_RoomBridge_Complete.md"
SOURCE_IMAGE = Path(r"C:\Users\Sohail Shabbir\Downloads\images (1).png")
LOGO = ROOT / "report_tools" / "iub_emblem.png"

STUDENT = "Ahtasham Ali Mustafa"
REGISTRATION = "S23bINFY1E02034"
SUPERVISOR = "Sara Fareed"
UNIVERSITY = "The Islamia University of Bahawalpur"
IEEE_BODY_MODE = False
IEEE_COLUMN_WIDTH = 3.48


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=100, start=120, bottom=100, end=120) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    margins = tc_pr.first_child_found_in("w:tcMar")
    if margins is None:
        margins = OxmlElement("w:tcMar")
        tc_pr.append(margins)
    for side, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = margins.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
            margins.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_cell_border(cell, color="D9D9D9", size="8") -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = borders.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            borders.append(node)
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), size)
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), color)


def add_page_number(paragraph) -> None:
    field_begin = OxmlElement("w:fldChar")
    field_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    field_sep = OxmlElement("w:fldChar")
    field_sep.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    field_end = OxmlElement("w:fldChar")
    field_end.set(qn("w:fldCharType"), "end")
    field_run = paragraph.add_run()
    field_run._r.append(field_begin)
    field_run._r.append(instr)
    field_run._r.append(field_sep)
    field_run._r.append(text)
    field_run._r.append(field_end)


def set_font(run, name="Times New Roman", size=12, bold=None, italic=None) -> None:
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:ascii"), name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), name)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def normalise_text(text: str) -> str:
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = text.replace("**", "").replace("`", "")
    text = text.replace("—", "-").replace("–", "-").replace("≤", "less than or equal to")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def configure_document(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Inches(0.9)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    section.different_first_page_header_footer = True

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(7)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for style_name, size, before, after in (
        ("Title", 18, 0, 12),
        ("Heading 1", 15, 18, 8),
        ("Heading 2", 13, 12, 6),
        ("Heading 3", 12, 10, 4),
    ):
        style = styles[style_name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    for name in ("List Bullet", "List Number"):
        style = styles[name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
        style.font.size = Pt(12)
        style.paragraph_format.line_spacing = 1.25
        style.paragraph_format.space_after = Pt(3)

    footer = section.footer
    footer_p = footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    footer_p.paragraph_format.space_before = Pt(0)
    footer_p.paragraph_format.space_after = Pt(0)
    run = footer_p.add_run("RoomBridge Final Year Project")
    set_font(run, size=9)
    tab = OxmlElement("w:ptab")
    for attr, value in (("alignment", "right"), ("relativeTo", "margin"), ("leader", "none")):
        tab.set(qn(f"w:{attr}"), value)
    footer_p.add_run()._r.append(tab)
    add_page_number(footer_p)

    props = doc.core_properties
    props.title = "RoomBridge Final Year Project Report"
    props.subject = "Final Year Project Report"
    props.author = STUDENT
    props.comments = "Prepared for the Department of Information Security"


def add_body(doc: Document, text: str, first_line=False) -> None:
    p = doc.add_paragraph(style="Normal")
    if first_line:
        p.paragraph_format.first_line_indent = Inches(0.16 if IEEE_BODY_MODE else 0.28)
    if IEEE_BODY_MODE:
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(normalise_text(text))
    set_font(run, size=10 if IEEE_BODY_MODE else 12)


def add_heading(doc: Document, text: str, level=1) -> None:
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.keep_with_next = True
    if IEEE_BODY_MODE:
        p.paragraph_format.space_before = Pt(6 if level == 1 else 4)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.0
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if level == 1 else WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(normalise_text(text))
    size = ({1: 10, 2: 9.5, 3: 9}.get(level, 9) if IEEE_BODY_MODE else {1: 15, 2: 13, 3: 12}.get(level, 12))
    set_font(run, size=size, bold=True, italic=IEEE_BODY_MODE and level >= 2)


def add_bullet(doc: Document, text: str, numbered=False) -> None:
    p = doc.add_paragraph(style="List Number" if numbered else "List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if IEEE_BODY_MODE:
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = Pt(2)
    run = p.add_run(normalise_text(text))
    set_font(run, size=9.5 if IEEE_BODY_MODE else 11)


def add_compact_table(doc: Document, headers: list[str], rows: list[list[str]], widths=None) -> None:
    if IEEE_BODY_MODE:
        if widths:
            scale = min(1.0, IEEE_COLUMN_WIDTH / sum(widths))
            widths = [width * scale for width in widths]
        else:
            weights = []
            for idx, header in enumerate(headers):
                longest = max([len(header)] + [len(str(row[idx])) for row in rows if idx < len(row)])
                weights.append(max(1.0, longest ** 0.55))
            total = sum(weights) or 1
            widths = [IEEE_COLUMN_WIDTH * weight / total for weight in weights]

    table = doc.add_table(rows=1, cols=len(headers))
    table.autofit = False
    table.style = "Table Grid"
    header_cells = table.rows[0].cells
    for idx, header in enumerate(headers):
        cell = header_cells[idx]
        cell.text = ""
        if not IEEE_BODY_MODE:
            set_cell_shading(cell, "1F4E78")
        set_cell_border(cell, color="555555", size="4" if IEEE_BODY_MODE else "8")
        set_cell_margins(cell)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(normalise_text(header))
        set_font(r, size=8 if IEEE_BODY_MODE else 10, bold=True)
        if not IEEE_BODY_MODE:
            r.font.color.rgb = RGBColor(255, 255, 255)
        if widths:
            table.columns[idx].width = Inches(widths[idx])
            cell.width = Inches(widths[idx])
    for row_index, row in enumerate(rows):
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            cell = cells[idx]
            cell.text = ""
            set_cell_border(cell, color="555555", size="4" if IEEE_BODY_MODE else "8")
            set_cell_margins(cell)
            if row_index % 2 == 1 and not IEEE_BODY_MODE:
                set_cell_shading(cell, "F2F6F9")
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP if IEEE_BODY_MODE else WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if len(normalise_text(value)) < 28 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            if IEEE_BODY_MODE:
                p.paragraph_format.line_spacing = 1.0
            r = p.add_run(normalise_text(value))
            set_font(r, size=8 if IEEE_BODY_MODE else 9)
            if widths:
                table.columns[idx].width = Inches(widths[idx])
                cell.width = Inches(widths[idx])
    if IEEE_BODY_MODE:
        header_properties = table.rows[0]._tr.get_or_add_trPr()
        repeat_header = OxmlElement("w:tblHeader")
        repeat_header.set(qn("w:val"), "true")
        header_properties.append(repeat_header)
    doc.add_paragraph()


def add_caption(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8 if not IEEE_BODY_MODE else 3)
    p.paragraph_format.keep_with_next = IEEE_BODY_MODE
    if IEEE_BODY_MODE:
        p.paragraph_format.line_spacing = 1.0
    r = p.add_run(normalise_text(text))
    set_font(r, size=8 if IEEE_BODY_MODE else 10, italic=True)


def add_page_break(doc: Document) -> None:
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def make_logo() -> None:
    LOGO.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(SOURCE_IMAGE) as image:
        # The supplied reference places the university emblem centrally in this crop.
        logo = image.crop((105, 95, 278, 258))
        logo.save(LOGO)


def add_cover(doc: Document) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(18)
    r = p.add_run("FINAL YEAR PROJECT REPORT")
    set_font(r, size=19, bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    shape = p.add_run().add_picture(str(LOGO), width=Inches(1.55))
    shape._inline.docPr.set("descr", "University emblem from the supplied cover-page reference")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run("ROOMBRIDGE")
    set_font(r, size=22, bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(26)
    r = p.add_run("A Smart Room Rental and Roommate Matching Portal")
    set_font(r, size=13, italic=True)

    cover_lines = [
        ("Submitted by", 12, False),
        (STUDENT, 14, True),
        ("Registration No.", 12, False),
        (REGISTRATION, 13, True),
        ("Department of Information Security", 12, False),
        ("Submitted to", 12, False),
        (SUPERVISOR, 13, True),
    ]
    for text, size, bold in cover_lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(3 if not bold else 9)
        r = p.add_run(text)
        set_font(r, size=size, bold=bold)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(20)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(UNIVERSITY)
    set_font(r, size=15, bold=True)


def add_front_matter(doc: Document) -> None:
    add_page_break(doc)
    add_heading(doc, "Project Approval Certificate", 1)
    add_body(doc, f"This is to certify that the final year project entitled RoomBridge A Smart Room Rental and Roommate Matching Portal has been completed by {STUDENT}, Registration No. {REGISTRATION}, in partial fulfillment of the academic requirements of the Department of Information Security. The project work presented in this report has been carried out under the supervision of {SUPERVISOR}.")
    doc.add_paragraph()
    for label in ("Supervisor", "Project Student", "Departmental Review Committee"):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(18)
        r = p.add_run("______________________________")
        set_font(r, size=12)
        p.add_run("\n")
        r = p.add_run(label)
        set_font(r, size=11)

    add_page_break(doc)
    add_heading(doc, "Student Declaration", 1)
    add_body(doc, f"I, {STUDENT}, declare that this report is my final year project work on RoomBridge. The project has been prepared for academic assessment in the Department of Information Security. The report explains the design, implementation decisions, validation approach, and limitations of the RoomBridge application. Any technical ideas from standard software engineering practice are incorporated to explain the system clearly, while the implementation-specific facts in this report are based on the project source code and its current configuration.")
    add_body(doc, "I understand that academic work must be submitted honestly. I have therefore presented the system as implemented, including areas that still require production configuration, such as environment variables, hosted database credentials, SMTP access, and cloud-media credentials. I have not represented a local build check as a live deployment or a database-backed acceptance test.")
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(28)
    r = p.add_run("Student Signature: ______________________________")
    set_font(r, size=12)
    p = doc.add_paragraph()
    r = p.add_run("Date: ______________________________")
    set_font(r, size=12)

    add_page_break(doc)
    add_heading(doc, "Acknowledgement", 1)
    add_body(doc, f"I am grateful to Allah Almighty for giving me the strength and patience to complete this final year project. I sincerely thank my supervisor, {SUPERVISOR}, for guidance, review, and encouragement throughout the project. Her feedback helped me convert an everyday accommodation problem into a structured web application with clearly defined user roles, validation rules, and security controls.")
    add_body(doc, "I also acknowledge the teachers of the Department of Information Security for providing the academic foundation required to understand secure web development, data protection, and risk-aware system design. I am thankful to my family and friends for their support during the planning, coding, debugging, and documentation phases of this work.")

    add_page_break(doc)
    add_heading(doc, "Table of Contents", 1)
    contents = [
        "Project Approval Certificate",
        "Student Declaration",
        "Acknowledgement",
        "Abstract",
        "Index Terms",
        "List of Abbreviations",
        "I. Introduction",
        "II. Literature Review and Feasibility",
        "III. Overall Description",
        "IV. Functional Requirements",
        "V. External Interface Requirements",
        "VI. Non-Functional Requirements",
        "VII. System Architecture",
        "VIII. Data Design",
        "IX. Use Cases",
        "X. API Reference",
        "XI. Compatibility Matching Engine",
        "XII. Security Model",
        "XIII. Deployment Architecture",
        "XIV. Testing Strategy",
        "XV. Future Enhancements",
        "XVI. Conclusion and Future Work",
        "Appendix A Validation and Test Evidence",
        "Appendix B User Journey Guide",
        "Appendix C Deployment Checklist",
        "Appendix D Selected API Contract",
        "References",
    ]
    for item in contents:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.18)
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(item)
        set_font(r, size=11)

    add_page_break(doc)
    add_heading(doc, "List of Abbreviations", 1)
    add_compact_table(doc, ["Abbreviation", "Meaning"], [
        ["API", "Application Programming Interface"],
        ["CORS", "Cross-Origin Resource Sharing"],
        ["CRUD", "Create, Read, Update and Delete"],
        ["JWT", "JSON Web Token"],
        ["MERN", "MongoDB, Express, React and Node.js"],
        ["RBAC", "Role-Based Access Control"],
        ["SMTP", "Simple Mail Transfer Protocol"],
        ["SPA", "Single-Page Application"],
        ["XSS", "Cross-Site Scripting"],
    ], widths=[1.35, 5.1])
    add_caption(doc, "Table 1 RoomBridge abbreviations")


def set_section_columns(section, count: int, spacing_inches=0.24) -> None:
    sect_pr = section._sectPr
    columns = sect_pr.xpath("./w:cols")
    if columns:
        cols = columns[0]
    else:
        cols = OxmlElement("w:cols")
        sect_pr.append(cols)
    cols.set(qn("w:num"), str(count))
    cols.set(qn("w:space"), str(round(spacing_inches * 1440)))


def set_ieee_page_geometry(section) -> None:
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(0.625)
    section.right_margin = Inches(0.625)


def add_ieee_article_front(doc: Document) -> None:
    global IEEE_BODY_MODE
    title_section = doc.add_section(WD_SECTION.NEW_PAGE)
    set_ieee_page_geometry(title_section)
    set_section_columns(title_section, 1)
    title_section.different_first_page_header_footer = False

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(14)
    r = p.add_run("RoomBridge: A Smart Room Rental and Roommate Matching Portal")
    set_font(r, size=20, bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(5)
    r = p.add_run(STUDENT)
    set_font(r, size=12, bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("Department of Information Security, The Islamia University of Bahawalpur")
    set_font(r, size=10)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run(f"Registration No. {REGISTRATION}; Supervisor: {SUPERVISOR}")
    set_font(r, size=9)

    body_section = doc.add_section(WD_SECTION.CONTINUOUS)
    set_ieee_page_geometry(body_section)
    set_section_columns(body_section, 2)
    body_section.different_first_page_header_footer = False

    IEEE_BODY_MODE = True
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run("Abstract— ")
    set_font(r, size=9, bold=True, italic=True)
    r = p.add_run("RoomBridge is a web-based platform for room discovery, booking requests, owner communication, and roommate compatibility. It combines a browser client with a server API and document database. The platform supports seekers, property owners, and administrators through role-specific workflows. Seekers search listings, save rooms, request bookings, manage lifestyle preferences, compare compatibility scores, exchange messages, and report concerns. Owners manage listings and booking decisions, while administrators review users, content, and reports. The system applies server-side authorization, validated inputs, protected authentication cookies, rate limits, image-upload controls, and real-time messaging. Its matching engine uses an explicit weighted score to make compatibility results understandable. This report describes the requirements, architecture, data model, interfaces, security controls, deployment approach, and validation limits. Local lint, production build, and protected-route smoke checks succeeded; authenticated database workflows still require configured services and user acceptance testing.")
    set_font(r, size=9, italic=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("Index Terms— ")
    set_font(r, size=9, bold=True, italic=True)
    r = p.add_run("Accommodation, compatibility matching, room rental, role-based access control, web application.")
    set_font(r, size=9, italic=True)


def add_literature_and_feasibility(doc: Document) -> None:
    add_page_break(doc)
    add_heading(doc, "Chapter Two Literature Review and Feasibility", 1)
    add_heading(doc, "Accommodation Search Context", 2)
    add_body(doc, "Accommodation search in urban areas is often handled through informal posts, messages, and small groups. These channels can be convenient, but they rarely provide a consistent way to state rent, location, gender suitability, availability date, amenities, or ownership information. A prospective tenant must repeatedly ask the same questions, compare incomplete replies, and decide whether a post is trustworthy. For students moving to another city, the lack of a structured process can increase both time cost and exposure to misleading listings.", True)
    add_body(doc, "The security review uses the OWASP API Security Top 10 to organize risks such as broken object-level authorization, broken authentication, excessive resource use, and security misconfiguration [1]. MongoDB guidance on modeling around application access patterns informs the collection discussion [2]. OWASP authentication guidance and the JSON Web Token specification provide additional reference points for the access and session model [3], [4].")
    add_body(doc, "RoomBridge treats this issue as an information-quality and trust problem rather than only a search problem. Each listing uses a defined record containing title, description, rent, city, address, room type, gender preference, availability date, photos, features, nearby places, and owner reference. The application makes comparable information visible before a booking request is sent. This reduces ambiguity and gives later moderation and support actions a clear record to examine.")
    add_heading(doc, "Review of Comparable Approaches", 2)
    add_body(doc, "Conventional classified listings focus mainly on publishing an advertisement. They may support categories and photographs, but they commonly leave contact, verification, request tracking, and conflict handling outside the platform. Social-media groups add rapid reach but provide limited data validation and make it difficult to preserve a reliable history once conversations move into private messages. A dedicated portal can combine listing discovery with authenticated identities, controlled workflows, and role-specific dashboards.")
    add_body(doc, "RoomBridge also extends the usual listing model with roommate compatibility. The system does not claim to predict a successful household through machine learning. Instead, it uses a transparent weighted score based on declared lifestyle attributes. Transparency is valuable in a student project because a user and evaluator can understand how the score is formed, inspect the breakdown, and identify which preference requires correction. The score is presented as a decision aid rather than as a guarantee.")
    add_heading(doc, "Technical Feasibility", 2)
    add_body(doc, "The project is technically feasible because it relies on a well-supported JavaScript web stack. React supports responsive views and state-driven interaction. Express provides route middleware and controller organization for the API. MongoDB and Mongoose suit documents such as listings and nested feature arrays while still allowing indexes, references, validation, and aggregation. Cloudinary provides an external media store for images, and Socket.IO provides bidirectional events for chat presence and message delivery.")
    add_body(doc, "The architecture separates browser concerns from server enforcement. The frontend improves usability by validating forms and controlling navigation, while the backend remains the authority for authentication, authorization, ownership checks, validation, and database updates. This separation makes it possible to add a mobile client or a different frontend later without moving security-sensitive rules into the user interface.")
    add_heading(doc, "Operational and Economic Feasibility", 2)
    add_body(doc, "The system can be operated incrementally. A development deployment only needs a frontend host, Node.js API host, MongoDB database, and configured media and email services. Free or entry-level managed services are sufficient for demonstration data and university review. In production, the same design can be scaled by introducing managed database capacity, monitoring, backup policy, domain configuration, and a Redis adapter for multi-instance Socket.IO coordination.")
    add_body(doc, "The main operational responsibility is content moderation. RoomBridge provides the administrator with listings, reports, user-status controls, contact messages, and booking data, but these controls require a defined human process. An operator must review reports consistently, protect personal data, and respond to malicious listings without treating the platform as a substitute for legal tenancy verification.")
    add_heading(doc, "Development Methodology", 2)
    add_body(doc, "The project follows an iterative implementation approach. The early iterations establish the data model, registration flow, listing catalog, and role boundaries. Later iterations add booking decisions, saved listings, messaging, reporting, and compatibility matching. This order is useful because dependent features are built on stable identity and listing records. For example, a booking request is meaningless until an active listing and authenticated seeker exist; a report is only useful when its target and audit trail can be stored reliably.")
    add_body(doc, "Each iteration should include code review, route-level validation, and a client build check. The repair work performed for the current report followed the same principle: confirm a failure, repair the contract that caused it, and verify that the affected build or route behaves as expected. This approach is more reliable than visual-only changes because the actual API paths, socket initialization, and route registration are tested as a connected system.")


def add_custom_appendices(doc: Document) -> None:
    add_page_break(doc)
    add_heading(doc, "Appendix A Validation and Test Evidence", 1)
    add_body(doc, "The final verification process distinguishes static checks from environment-dependent checks. Static checks confirm that JavaScript files meet the configured lint rules, that the frontend compiles into a production bundle, and that the backend application registers the expected route middleware. Environment-dependent checks require valid MongoDB, Cloudinary, SMTP, and client-origin configuration; they cannot be truthfully claimed without those credentials and a deployed or local service environment.")
    add_compact_table(doc, ["Verification", "Result", "Evidence"], [
        ["Backend lint", "Passed", "ESLint completed after route and dependency changes."],
        ["Frontend lint", "Passed", "ESLint completed with core hook rules retained."],
        ["Frontend production build", "Passed", "Vite generated the production bundle successfully."],
        ["Health endpoint", "Passed", "GET /api/health returned HTTP 200."],
        ["Message route guard", "Passed", "GET /api/v1/messages/conversations returned HTTP 401 when unauthenticated."],
        ["Preference route guard", "Passed", "GET /api/v1/preferences/me returned HTTP 401 when unauthenticated."],
        ["Production dependency audit", "Passed", "No known production package vulnerabilities remained after updates."],
    ], widths=[1.45, 1.0, 4.0])
    add_caption(doc, "Table A1 Validation evidence collected from the current workspace")
    add_body(doc, "The route checks deliberately use an unauthenticated request. A 401 response confirms that the message and preference routers are registered and that their protect middleware executes; a 404 response would indicate a missing route, while a 200 response would indicate an access-control failure. Full create, update, upload, email, and Socket.IO acceptance tests remain dependent on a configured test database and service credentials.")

    add_page_break(doc)
    add_heading(doc, "Appendix B User Journey Guide", 1)
    add_heading(doc, "Seeker Journey", 2)
    seeker_steps = [
        "Open the public listings page and apply city, price, room-type, and search filters to narrow the results.",
        "Create a seeker account, verify the email address when configured, and sign in so protected actions can use the HTTP-only session cookie.",
        "Open a listing, inspect photos, availability, amenities, location details, and owner information, then save it if it should be compared later.",
        "Write a booking message of at least ten characters, select a valid future move-in date, and submit the request.",
        "Complete the roommate preference profile to receive transparent compatibility results. Use the result as a conversation starter rather than an automatic selection.",
        "Use the messages area to communicate with owners or matched seekers and use the report form when a user or listing appears unsafe or misleading.",
    ]
    for step in seeker_steps:
        add_bullet(doc, step, numbered=True)
    add_heading(doc, "Owner Journey", 2)
    owner_steps = [
        "Register as an owner and use the owner dashboard to create a listing with required descriptive fields, availability, amenities, and at least one supported image.",
        "Review the listing after publication and use the edit screen to correct data, replace images, or update availability without exceeding the image limit.",
        "Open booking requests, read each seeker message, and choose an accepted or rejected outcome. A rejection must contain a clear note for the seeker.",
        "Use messages to arrange legitimate next steps while keeping sensitive payment or identity details outside unverified conversations.",
        "Monitor listing status. If an accepted booking later cancels, the system can reactivate the listing when no other active flow blocks it.",
    ]
    for step in owner_steps:
        add_bullet(doc, step, numbered=True)
    add_heading(doc, "Administrator Journey", 2)
    admin_steps = [
        "Use the dashboard for platform totals and recent activity, then review users, listings, bookings, contact messages, and reports through protected routes.",
        "Investigate a report by checking its reporter, target, reason, description, timeline, and supporting listing or user information.",
        "Set a report to reviewed, resolved, or dismissed with a concise administrative note. Apply user or listing moderation only after reviewing the evidence.",
        "Use status changes and deletion endpoints carefully because administrator actions affect user trust and the availability of public listings.",
    ]
    for step in admin_steps:
        add_bullet(doc, step, numbered=True)

    add_page_break(doc)
    add_heading(doc, "Appendix C Deployment Checklist", 1)
    add_body(doc, "A deployable RoomBridge environment requires a frontend host, backend host, MongoDB connection string, strong JWT secret, allowed frontend URL, Cloudinary credentials, and SMTP settings. The development values used in source comments must not be treated as production secrets. Each hosted environment should keep the backend .env file outside version control and use the production host's secret-management mechanism.")
    deployment = [
        ["Database", "Set MONGO_URI and verify the database user has the least privileges required by the application."],
        ["Authentication", "Set a long random JWT_SECRET, secure cookie policy, production NODE_ENV, and final CLIENT_URL."],
        ["Media", "Set Cloudinary cloud name, API key, and API secret. Confirm upload limits match the expected hosting plan."],
        ["Email", "Set SMTP host, port, account, password, and sender. Test reset and booking email flows in a controlled account."],
        ["Frontend", "Set VITE_API_URL to the production API version path and rebuild the client bundle."],
        ["Monitoring", "Monitor server errors, database connectivity, upload failures, rate-limit events, and moderation queues."],
        ["Backups", "Enable database backups and document restore ownership before accepting real tenant data."],
    ]
    add_compact_table(doc, ["Area", "Deployment action"], deployment, widths=[1.35, 5.1])
    add_caption(doc, "Table C1 Practical deployment checklist")

    add_page_break(doc)
    add_heading(doc, "Appendix D Selected API Contract", 1)
    add_body(doc, "The API uses a versioned base path, /api/v1. Successful responses return a consistent success envelope and error middleware returns a message suitable for the client while retaining server-side diagnostics. The following selected operations represent the core user journeys; the complete route set includes administrative management and account-maintenance actions.")
    add_compact_table(doc, ["Method", "Endpoint", "Purpose"], [
        ["POST", "/auth/register", "Create a seeker or owner account."],
        ["POST", "/auth/login", "Authenticate and set the HTTP-only cookie."],
        ["GET", "/listings", "Browse active listings with filters and pagination."],
        ["POST", "/listings", "Create a room listing as an owner."],
        ["POST", "/bookings", "Submit a booking request as a seeker."],
        ["PUT", "/bookings/:id/status", "Accept or reject an owner booking request."],
        ["GET", "/preferences/matches", "Return ranked seeker compatibility matches."],
        ["POST", "/messages", "Persist a text or image message and emit live events."],
        ["POST", "/reports", "Submit a report against one user or one listing."],
        ["GET", "/admin/stats", "Return administrative dashboard statistics."],
    ], widths=[0.8, 2.2, 3.45])
    add_caption(doc, "Table D1 Selected RoomBridge API operations")


def roman_numeral(number: int) -> str:
    values = (
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
    )
    result = []
    for value, symbol in values:
        while number >= value:
            result.append(symbol)
            number -= value
    return "".join(result)


def replace_paragraph_text(paragraph, text: str) -> None:
    runs = paragraph.runs
    if runs:
        runs[0].text = text
        for run in runs[1:]:
            paragraph._p.remove(run._r)
    else:
        paragraph.add_run(text)


def format_ieee_headings(doc: Document) -> None:
    in_report = False
    section_number = 0
    subsection_number = 0
    tertiary_number = 0

    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if text == "Chapter One Introduction":
            in_report = True
        if not in_report or not paragraph.style.name.startswith("Heading"):
            continue

        level = int(paragraph.style.name[-1])
        if level == 1:
            chapter_match = re.match(
                r"^Chapter\s+(?:One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten|Eleven|Twelve|Thirteen|Fourteen|Fifteen|Sixteen|\d+)\s+(.*)$",
                text,
                re.IGNORECASE,
            )
            appendix_match = re.match(r"^Appendix\s+([A-D])\s+(.*)$", text, re.IGNORECASE)
            if chapter_match:
                section_number += 1
                heading_text = f"{roman_numeral(section_number)}. {chapter_match.group(1).upper()}"
            elif appendix_match:
                heading_text = f"APPENDIX {appendix_match.group(1).upper()}. {appendix_match.group(2).upper()}"
            elif text.lower() == "references":
                heading_text = "REFERENCES"
            else:
                heading_text = text.upper()
            subsection_number = 0
            tertiary_number = 0
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.space_before = Pt(7)
            paragraph.paragraph_format.space_after = Pt(4)
            paragraph.paragraph_format.keep_with_next = True
            paragraph.paragraph_format.line_spacing = 1.0
            replace_paragraph_text(paragraph, heading_text)
            for run in paragraph.runs:
                set_font(run, size=10, bold=True)
        elif level == 2:
            subsection_number += 1
            tertiary_number = 0
            heading_text = re.sub(r"^\d+(?:\.\d+)*\s*[.)]?\s*", "", text)
            letter = chr(64 + min(subsection_number, 26))
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            paragraph.paragraph_format.left_indent = Inches(0)
            paragraph.paragraph_format.space_before = Pt(5)
            paragraph.paragraph_format.space_after = Pt(2)
            paragraph.paragraph_format.keep_with_next = True
            paragraph.paragraph_format.line_spacing = 1.0
            replace_paragraph_text(paragraph, f"{letter}. {heading_text}")
            for run in paragraph.runs:
                set_font(run, size=9.5, bold=True, italic=True)
        elif level == 3:
            tertiary_number += 1
            heading_text = re.sub(r"^\d+(?:\.\d+)*\s*[.)]?\s*", "", text)
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            paragraph.paragraph_format.left_indent = Inches(0.14)
            paragraph.paragraph_format.space_before = Pt(3)
            paragraph.paragraph_format.space_after = Pt(1)
            paragraph.paragraph_format.keep_with_next = True
            paragraph.paragraph_format.line_spacing = 1.0
            replace_paragraph_text(paragraph, f"{tertiary_number}) {heading_text}")
            for run in paragraph.runs:
                set_font(run, size=9, italic=True)


def format_ieee_tables(doc: Document) -> None:
    body = doc._element.body
    captions = [
        paragraph for paragraph in doc.paragraphs
        if re.match(r"^Table\s+(?:[A-Z]?\d+)\b", paragraph.text.strip(), re.IGNORECASE)
    ]
    table_number = 0
    for caption in captions:
        node = caption._p.getprevious()
        empty_nodes = []
        while node is not None and node.tag != qn("w:tbl"):
            if node.tag == qn("w:p") and not "".join(node.itertext()).strip():
                empty_nodes.append(node)
                node = node.getprevious()
            else:
                break
        if node is None or node.tag != qn("w:tbl"):
            continue

        table_number += 1
        title = re.sub(r"^Table\s+(?:[A-Z]?\d+)\s*", "", caption.text.strip(), flags=re.IGNORECASE)
        node.addprevious(caption._p)
        for empty in empty_nodes:
            if empty.getparent() is body:
                body.remove(empty)
        replace_paragraph_text(caption, f"TABLE {roman_numeral(table_number)}. {title.upper()}")
        reference_element = OxmlElement("w:p")
        caption._p.addprevious(reference_element)
        reference_paragraph = Paragraph(reference_element, caption._parent)
        reference_paragraph.paragraph_format.space_before = Pt(2)
        reference_paragraph.paragraph_format.space_after = Pt(1)
        reference_paragraph.paragraph_format.line_spacing = 1.0
        reference_paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        reference_run = reference_paragraph.add_run(
            f"Table {roman_numeral(table_number)} presents {title.rstrip('.').lower()}."
        )
        set_font(reference_run, size=9)
        caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
        caption.paragraph_format.space_before = Pt(3)
        caption.paragraph_format.space_after = Pt(2)
        caption.paragraph_format.keep_with_next = True
        caption.paragraph_format.line_spacing = 1.0
        for run in caption.runs:
            set_font(run, size=8, bold=True)

    for table in doc.tables:
        table.autofit = False
        for row_index, row in enumerate(table.rows):
            tr_pr = row._tr.get_or_add_trPr()
            cant_split = OxmlElement("w:cantSplit")
            tr_pr.append(cant_split)
            if row_index == 0:
                repeat_header = OxmlElement("w:tblHeader")
                repeat_header.set(qn("w:val"), "true")
                tr_pr.append(repeat_header)
            for cell in row.cells:
                tc_pr = cell._tc.get_or_add_tcPr()
                shading = tc_pr.find(qn("w:shd"))
                if shading is not None:
                    tc_pr.remove(shading)
                set_cell_margins(cell, top=50, start=65, bottom=50, end=65)
                set_cell_border(cell, color="666666", size="4")
                borders = tc_pr.find(qn("w:tcBorders"))
                for edge in ("left", "right", "insideV"):
                    edge_node = borders.find(qn(f"w:{edge}"))
                    if edge_node is not None:
                        edge_node.set(qn("w:val"), "nil")
                cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
                for paragraph in cell.paragraphs:
                    paragraph.paragraph_format.space_before = Pt(0)
                    paragraph.paragraph_format.space_after = Pt(0)
                    paragraph.paragraph_format.line_spacing = 1.0
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER if row_index == 0 else WD_ALIGN_PARAGRAPH.LEFT
                    for run in paragraph.runs:
                        set_font(run, size=8, bold=row_index == 0)


def apply_ieee_format(doc: Document) -> None:
    format_ieee_headings(doc)
    format_ieee_tables(doc)


def parse_srs_into_report(doc: Document) -> None:
    lines = SOURCE_MARKDOWN.read_text(encoding="utf-8").splitlines()
    in_code = False
    code_language = ""
    code_lines: list[str] = []
    table_count = 0
    skip_section = False
    skip_subsection = False
    inserted_chapter_two = False
    first_report_heading = True
    in_report_body = False

    def flush_code() -> None:
        nonlocal code_lines, code_language
        if not code_lines:
            return
        if code_language.lower() == "mermaid":
            add_body(doc, "The corresponding architecture or workflow is described in the surrounding text. The implementation is organised around clear client, API, data, media, email, and real-time communication boundaries.")
        else:
            summary = " ".join(normalise_text(line) for line in code_lines[:7])
            if summary:
                add_body(doc, f"Implementation artifact: {summary}")
        code_lines = []
        code_language = ""

    i = 0
    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()
        if not in_report_body:
            if stripped == "## 1. Introduction":
                in_report_body = True
            else:
                i += 1
                continue
        if stripped.startswith("```"):
            if not in_code:
                in_code = True
                code_language = stripped[3:].strip()
                code_lines = []
            else:
                in_code = False
                flush_code()
            i += 1
            continue
        if in_code:
            code_lines.append(stripped)
            i += 1
            continue
        if stripped.startswith("## "):
            title = normalise_text(stripped[3:])
            if title.lower().startswith("revision history"):
                skip_section = True
                skip_subsection = False
                i += 1
                continue
            skip_section = False
            skip_subsection = False
            match = re.match(r"(\d+)\.\s*(.*)", title)
            if match:
                number = int(match.group(1))
                name = match.group(2)
                if number == 2 and not inserted_chapter_two:
                    add_literature_and_feasibility(doc)
                    inserted_chapter_two = True
                display_number = number if number == 1 else number + 1
                words = {
                    1: "One", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven",
                    8: "Eight", 9: "Nine", 10: "Ten", 11: "Eleven", 12: "Twelve", 13: "Thirteen", 14: "Fourteen", 15: "Fifteen",
                }
                if not first_report_heading:
                    add_page_break(doc)
                first_report_heading = False
                add_heading(doc, f"Chapter {words.get(display_number, str(display_number))} {name}", 1)
                if number == 6:
                    add_body(doc, "The system architecture is explained using the documented responsibilities of React components, Express routing and middleware, Mongoose schema and validation features, and Socket.IO's event-based client-server communication [5], [6], [7], [8]. Implementation details were checked against the RoomBridge backend and frontend source repositories [9], [10].")
                elif number == 7:
                    add_body(doc, "The data model is reviewed with reference to MongoDB's data-modeling principles and Mongoose's schema, validation, and index guidance [2], [7].")
                elif number == 9:
                    add_body(doc, "Express documents request parsing and routing as explicit API responsibilities; the RoomBridge API applies these mechanisms together with application-specific validation and authorization [6].")
                elif number == 11:
                    add_body(doc, "Authentication and API controls are discussed with reference to OWASP's authentication and API-security guidance. JWT terminology is grounded in the IETF specification, while the application's actual session policy is determined by its source code [1], [3], [4].")
                elif number == 12:
                    add_body(doc, "RoomBridge stores listing images through the Cloudinary Node.js integration documented for the platform [11].")
            else:
                add_heading(doc, title, 1)
            i += 1
            continue
        if skip_section:
            i += 1
            continue
        if skip_subsection and not stripped.startswith("### "):
            i += 1
            continue
        if stripped.startswith("### "):
            subsection = normalise_text(stripped[4:])
            if subsection.lower().startswith("1.4 references"):
                skip_subsection = True
                i += 1
                continue
            skip_subsection = False
            if subsection in {
                "3.5 Real-Time Messaging",
                "7.2 Collection Schemas",
                "9.5 Sample Request & Response",
                "11.2 Authentication Flow Security",
            }:
                add_page_break(doc)
            add_heading(doc, subsection, 2)
            i += 1
            continue
        if stripped.startswith("#### "):
            add_heading(doc, stripped[5:], 3)
            i += 1
            continue
        if not stripped or stripped.startswith("---") or stripped.startswith("*") and "End of" in stripped:
            i += 1
            continue
        if stripped.startswith("|") and i + 1 < len(lines) and "|" in lines[i + 1]:
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            parsed = []
            for row in table_lines:
                cells = [normalise_text(c) for c in row.strip("|").split("|")]
                if all(re.fullmatch(r"[:\-\s]+", c) for c in cells):
                    continue
                parsed.append(cells)
            if len(parsed) >= 2:
                table_count += 1
                headers, rows = parsed[0], parsed[1:]
                if table_count <= 7 and len(headers) <= 5 and len(rows) <= 12:
                    add_compact_table(doc, headers, rows)
                    add_caption(doc, f"Table {table_count} Summary derived from the RoomBridge specification")
                else:
                    for row in rows:
                        fragments = [f"{headers[idx]}: {value}" for idx, value in enumerate(row) if value]
                        if fragments:
                            add_bullet(doc, "; ".join(fragments))
            continue
        if re.match(r"^[-*+]\s+", stripped):
            add_bullet(doc, re.sub(r"^[-*+]\s+", "", stripped))
            i += 1
            continue
        if re.match(r"^\d+\.\s+", stripped):
            add_bullet(doc, re.sub(r"^\d+\.\s+", "", stripped), numbered=True)
            i += 1
            continue
        if stripped.startswith(">"):
            add_body(doc, stripped.lstrip("> "))
            i += 1
            continue
        if stripped.startswith("#"):
            i += 1
            continue
        add_body(doc, stripped, first_line=True)
        i += 1
    if not inserted_chapter_two:
        add_literature_and_feasibility(doc)


def add_references(doc: Document) -> None:
    add_page_break(doc)
    add_heading(doc, "References", 1)
    references = [
        "OWASP Foundation, \"OWASP API Security Top 10, 2023,\" [Online]. Available: https://owasp.org/API-Security/editions/2023/en/0x00-header/.",
        "MongoDB, Inc., \"Data Modeling in MongoDB,\" MongoDB Manual. [Online]. Available: https://www.mongodb.com/docs/manual/data-modeling/.",
        "OWASP Foundation, \"Authentication Cheat Sheet.\" [Online]. Available: https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html.",
        "M. Jones, J. Bradley, and N. Sakimura, \"JSON Web Token (JWT),\" RFC 7519, Internet Engineering Task Force, May 2015. [Online]. Available: https://www.rfc-editor.org/rfc/rfc7519.",
        "React Team, \"Quick Start,\" React documentation. [Online]. Available: https://react.dev/learn.",
        "OpenJS Foundation, \"Express 5.x API Reference.\" [Online]. Available: https://expressjs.com/en/5x/api/.",
        "Automattic, \"Mongoose Guides.\" [Online]. Available: https://mongoosejs.com/docs/guides.html.",
        "Socket.IO contributors, \"Socket.IO v4 documentation.\" [Online]. Available: https://socket.io/docs/v4/.",
        "RoomBridge, \"Backend source code: routes, controllers, models, middleware, utilities, and configuration,\" project repository, reviewed Dec. 2026.",
        "RoomBridge, \"Frontend source code: React pages, components, state management, API services, routes, and Vite configuration,\" project repository, reviewed Dec. 2026.",
        "Cloudinary, \"Node.js SDK documentation.\" [Online]. Available: https://cloudinary.com/documentation/node_integration.",
    ]
    for index, reference in enumerate(references, start=1):
        p = doc.add_paragraph(style="Normal")
        p.paragraph_format.left_indent = Inches(0.24)
        p.paragraph_format.first_line_indent = Inches(-0.24)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = Pt(2)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(f"[{index}] {reference}")
        set_font(r, size=8.5)


def add_conclusion(doc: Document) -> None:
    add_page_break(doc)
    add_heading(doc, "Chapter Sixteen Conclusion and Future Work", 1)
    add_heading(doc, "Conclusion", 2)
    add_body(doc, "RoomBridge demonstrates a complete role-oriented approach to the room-rental and roommate-search problem. Instead of leaving discovery, requests, communication, and moderation across separate informal channels, the application brings them into one authenticated portal. The database structure, route middleware, frontend pages, and dashboard separation show a consistent responsibility model: seekers find and request rooms, owners manage supply and decisions, and administrators protect platform quality.", True)
    add_body(doc, "The project also demonstrates why implementation integrity matters in a final year system. Features are not complete merely because a page is visible. A messaging screen requires the API router, Socket.IO server, client provider, and route registration to agree. A reporting screen requires a validated database target, owner-independent moderation route, and clear administrative view. The repair and validation work documented in this report restored those interfaces, repaired a production build blocker, and updated dependencies while retaining the system's original architecture.")
    add_heading(doc, "Future Work", 2)
    future = [
        "Add a payment and deposit workflow only after a formal legal, privacy, fraud, and refund design has been approved.",
        "Add map-based search using verified geographic coordinates and privacy-aware location precision.",
        "Introduce browser push notifications and an offline-tolerant mobile client for messages, booking updates, and moderation outcomes.",
        "Use outcome feedback to research a more advanced matching model, while keeping the present transparent rules as an understandable baseline.",
        "Add reviews, tenancy-completion feedback, audit reports, and retention rules so platform trust can be measured without exposing unnecessary personal data.",
        "Use Redis and a Socket.IO adapter when horizontal API scaling makes single-process online-user tracking insufficient.",
    ]
    for item in future:
        add_bullet(doc, item)
    add_body(doc, "The current project is therefore a strong academic prototype and a sound base for future production work. Its next phase should prioritize authenticated user testing, deployment configuration, observability, and documented moderation operations before expanding the feature set.")


def build() -> None:
    make_logo()
    doc = Document()
    configure_document(doc)
    add_cover(doc)
    add_front_matter(doc)
    add_ieee_article_front(doc)
    parse_srs_into_report(doc)
    add_conclusion(doc)
    add_custom_appendices(doc)
    add_references(doc)
    apply_ieee_format(doc)
    doc.save(OUTPUT)
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    build()
