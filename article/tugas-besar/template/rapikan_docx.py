"""Pascaproses DOCX: tabel selebar halaman, sel tanpa indentasi, gambar di tengah."""
import sys
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
p = sys.argv[1]
d = Document(p)
for t in d.tables:
    tblPr = t._tbl.tblPr
    w = tblPr.find(qn('w:tblW'))
    if w is None:
        w = OxmlElement('w:tblW'); tblPr.append(w)
    w.set(qn('w:type'), 'pct'); w.set(qn('w:w'), '5000')
    lay = tblPr.find(qn('w:tblLayout'))
    if lay is None:
        lay = OxmlElement('w:tblLayout'); tblPr.append(lay)
    lay.set(qn('w:type'), 'autofit')
    for row in t.rows:
        for cell in row.cells:
            tcw = cell._tc.tcPr.find(qn('w:tcW')) if cell._tc.tcPr is not None else None
            if tcw is not None:
                tcw.set(qn('w:type'), 'auto'); tcw.set(qn('w:w'), '0')
            for para in cell.paragraphs:
                para.paragraph_format.first_line_indent = Cm(0)
for para in d.paragraphs:
    if para._p.xpath('.//w:drawing'):
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.first_line_indent = Cm(0)
d.save(p)
