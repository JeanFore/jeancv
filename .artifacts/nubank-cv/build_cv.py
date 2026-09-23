from pathlib import Path
import sys
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'output' / 'Jean_Forero_CV_Nubank_EN.docx'
PORTFOLIO = sys.argv[1] if len(sys.argv) > 1 else ''
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
sec.top_margin = sec.bottom_margin = Inches(.62)
sec.left_margin = sec.right_margin = Inches(.72)
normal = doc.styles['Normal']
normal.font.name = 'Calibri'
normal.font.size = Pt(10.5)
normal.font.color.rgb = RGBColor.from_string('172033')
normal.paragraph_format.line_spacing = 1.06
normal.paragraph_format.space_after = Pt(5)
for name in ['Title','Subtitle','Heading 1','Heading 2']:
    st = doc.styles[name]
    st.font.name = 'Calibri'
    st.font.color.rgb = RGBColor.from_string('000000')
    st.paragraph_format.keep_with_next = True
doc.styles['Title'].font.size = Pt(27)
doc.styles['Title'].font.bold = True
doc.styles['Title'].paragraph_format.space_after = Pt(3)
doc.styles['Heading 1'].font.size = Pt(12)
doc.styles['Heading 1'].font.bold = True
doc.styles['Heading 1'].paragraph_format.space_before = Pt(12)
doc.styles['Heading 1'].paragraph_format.space_after = Pt(6)
doc.styles['Heading 2'].font.size = Pt(10.5)
doc.styles['Heading 2'].font.bold = True
doc.styles['Heading 2'].paragraph_format.space_before = Pt(6)
doc.styles['Heading 2'].paragraph_format.space_after = Pt(2)
doc.styles['List Bullet'].paragraph_format.space_after = Pt(3)
doc.styles['List Bullet'].paragraph_format.line_spacing = 1.04
doc.styles['List Bullet'].paragraph_format.left_indent = Inches(.13)
doc.styles['List Bullet'].paragraph_format.first_line_indent = Inches(-.13)

def p(text='', style=None):
    return doc.add_paragraph(text, style)

def link(paragraph, label, url):
    h = OxmlElement('w:hyperlink')
    h.set(qn('r:id'), paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True))
    r = OxmlElement('w:r'); props = OxmlElement('w:rPr')
    c = OxmlElement('w:color'); c.set(qn('w:val'),'663399'); props.append(c)
    r.append(props); t = OxmlElement('w:t'); t.text = label; r.append(t); h.append(r)
    paragraph._p.append(h)

def heading(text):
    x = p(text, 'Heading 1')
    x.runs[0].font.color.rgb = RGBColor.from_string('663399')

def role(title, company, dates, description=None, bullets=None):
    p(title, 'Heading 2')
    x = p(f'{company} | {dates}')
    x.paragraph_format.keep_with_next = bool(description or bullets)
    x.paragraph_format.space_after = Pt(3)
    x.runs[0].font.color.rgb = RGBColor.from_string('345985')
    if description: p(description)
    for text in bullets or []: p(text, 'List Bullet')

p('Jean Breiner Forero', 'Title')
x = p('Software Technical Lead', 'Subtitle')
x.runs[0].font.size = Pt(14)
x.runs[0].font.color.rgb = RGBColor.from_string('345985')
p('Application for Senior Software Engineer at Nubank')
p('Mosquera, Cundinamarca, Colombia | Bogotá metropolitan area')
x = p(); link(x, 'jebrfoal@gmail.com', 'mailto:jebrfoal@gmail.com')
x.add_run(' | +57 313 255 6327 | +57 310 300 3481')
x = p(); link(x, 'linkedin.com/in/jeanforero', 'https://www.linkedin.com/in/jeanforero/')
x.add_run(' | '); link(x, 'github.com/JeanFore', 'https://github.com/JeanFore')
if PORTFOLIO:
    x = p('Portfolio: '); link(x, PORTFOLIO, PORTFOLIO)

heading('Professional summary')
p('Technical Lead at Aspis Consulting, working with Credibanco on applications and services for loan origination and authorization processes. Hands-on experience with Java, APIs, database design, query optimization and AWS delivery pipelines. I combine software development with project coordination and financial management, connecting implementation decisions with business requirements. I am interested in contributing this experience to Nubank’s backend engineering team and learning Clojure.')

heading('Technical skills')
for label, text in [
 ('Backend and data', 'Java, NestJS, Node.js, .NET, Python, C++, SQL, MySQL, API development'),
 ('Frontend and mobile', 'React, Angular, Next.js, TypeScript, Flutter, HTML, CSS'),
 ('Cloud and delivery', 'AWS, Red Hat OpenShift, GitHub, GitHub Actions, CI/CD'),
 ('Business domains', 'Loan origination, authorization processes, budgeting, cost control, project coordination')
]:
    x = p(); x.add_run(label + ': ').bold = True; x.add_run(text)

heading('Software and technical experience')
role('Technical Lead', 'Aspis Consulting SAS', 'Aug 2021 - Present',
     'Client work with Credibanco on applications and services, primarily supporting loan origination and authorization processes.', [
     'Implement APIs in collaboration with internal teams to address client requirements.',
     'Design database schemas and optimize retrieval queries.',
     'Work with AWS delivery pipelines and CI/CD pull requests.',
     'Optimize code and maintain Java repositories. Stack includes Java, NestJS, React, AWS and MySQL.'
])
role('Construction Project Coordinator', 'Construcorp Constructores Asociados', 'Jul 2013 - Oct 2018', bullets=[
     'Implemented ERP functionality and diagnostic tests using SQL routines and XML validation.',
     'Used C++ and VBA for platform configuration and macros while coordinating projects, technical teams and budgets.'
])
role('Web Designer', 'PSAH SAS', 'Apr 2016 - Aug 2016',
     'Adapted HTML and CSS templates and published the website using the company’s registered domain.')

doc.add_page_break()
heading('Additional professional experience')
role('Options Trader', 'Independent Professional', 'Oct 2022 - Present',
     'Manage a personal stock and ETF options portfolio through Interactive Brokers, using income and risk-hedging strategies.')
role('Budget Coordinator', 'Nodos Gerencia y Construcción', 'Jan 2022 - Aug 2022',
     'Coordinated construction budgets, financial viability reviews and budget tracking.')
role('Budgeting Planning and Control Engineer', 'La Mansión Inversiones y Construcciones', 'Jun 2019 - Jan 2022',
     'Led budgeting, critical path planning, cost control and resource allocation analysis.')
role('Project Coordinator', 'SOMAPCO SAS', 'Nov 2012 - Jan 2022',
     'Managed administrative processes, accounting coordination, budgets, reports, taxes and supplier negotiations.')
role('Administrative Resident', 'genmco ltda', 'Aug 2012 - Jul 2013',
     'Supported procurement, contracts, logistics and S-curve progress tracking for a sulfonation plant construction project.')
role('Budget Coordinator', 'grupo 7', 'Jan 2011 - Jul 2012',
     'Prepared budgets and cost controls and verified project purchases and progress valuations.')
role('Project Coordinator', 'Ingepreco ltda', 'Oct 2008 - Jan 2011',
     'Prepared budgets, coordinated purchasing and site controls, and supported project closeout.')
role('Editor', 'LEGIS', 'Jan 2008 - Jul 2008',
     'Edited Construdata magazine cost tables and coordinated advertising production.')

heading('Education')
for degree, institution, dates in [
 ('Master Software Development Methodologies', 'Universidad Industrial de Santander', 'Feb 2022 - Dec 2022'),
 ('Master in Finance specializing in Corporate Finance', 'EUDE Business School', '2018 - 2019'),
 ('Master of Business Administration MBA', 'EUDE Business School', '2015 - 2016'),
 ('Administrator and Architectural Constructor', 'Universidad Colegio Mayor de Cundinamarca', '2004 - 2008')
]:
    x = p(); x.add_run(degree).bold = True; x.add_run(f'\n{institution} | {dates}')

heading('Continuing development')
p('Independent study in Terraform, clean architecture, unit testing and TDD, and cloud deployments.')

heading('Explore my professional portfolio')
p('My bilingual website presents my software and financial background, technical skills, career history and education, with a presentation tailored to Nubank. It provides additional context on my work with Credibanco and my interest in building financial services.')
if PORTFOLIO:
    x = p(); link(x, PORTFOLIO, PORTFOLIO)

doc.core_properties.author = 'Jean Breiner Forero'
doc.core_properties.title = 'Jean Breiner Forero CV for Nubank'
doc.core_properties.subject = 'Senior Software Engineer application'
doc.core_properties.keywords = 'Java, Credibanco, AWS, backend, Nubank'
for element in (doc.styles.element, doc.element):
    for border in list(element.iter(qn('w:pBdr'))):
        border.getparent().remove(border)
OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print(OUT)
