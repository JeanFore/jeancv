"""Render the existing resume content with a reusable, two-page PDF layout.

Usage: python .artifacts/resume-design/build_resume.py
Requires ReportLab. The existing DOCX builder remains the content source.
"""

from __future__ import annotations

import argparse
import ast
import json
from datetime import datetime
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Flowable,
    Frame,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / '.artifacts/nubank-cv/build_cv.py'
WIDTH, HEIGHT = A4
MARGIN = 43
CONTENT_WIDTH = WIDTH - MARGIN * 2
INK = colors.HexColor('#17243A')
BODY = colors.HexColor('#344258')
MUTED = colors.HexColor('#627086')
RULE = colors.HexColor('#DFE5EC')
PAPER = colors.HexColor('#F4F6F9')
CV_URL = 'https://jeanforero.wasd-game.com'


def source_content():
    """Read only literal resume data; never execute the legacy DOCX builder."""
    tree = ast.parse(SOURCE.read_text(encoding='utf-8-sig'))
    roles = []
    sections = []
    summary = None
    skills = []
    education = []
    current_heading = ''
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            call = node.value
            if not isinstance(call.func, ast.Name):
                continue
            if call.func.id == 'heading':
                current_heading = ast.literal_eval(call.args[0])
                sections.append(current_heading)
            elif call.func.id == 'p' and current_heading == 'Professional summary':
                summary = ast.literal_eval(call.args[0])
            elif call.func.id == 'role':
                args = [ast.literal_eval(value) for value in call.args]
                kwargs = {item.arg: ast.literal_eval(item.value) for item in call.keywords}
                roles.append({
                    'title': args[0],
                    'company': args[1],
                    'dates': args[2],
                    'description': args[3] if len(args) > 3 else kwargs.get('description'),
                    'bullets': args[4] if len(args) > 4 else kwargs.get('bullets', []),
                })
        if isinstance(node, ast.For) and isinstance(node.iter, ast.List):
            values = ast.literal_eval(node.iter)
            if values and len(values[0]) == 2:
                skills = values
            elif values and len(values[0]) == 3:
                education = values
    if summary is None or len(roles) != 11 or len(education) != 4 or len(skills) != 4:
        raise ValueError('Legacy resume content changed; review the source data before rendering.')
    return {'summary': summary, 'roles': roles, 'skills': skills, 'education': education}


def fonts():
    directory = Path('C:/Windows/Fonts')
    for name, filename in [
        ('Resume', 'segoeui.ttf'),
        ('ResumeBold', 'segoeuib.ttf'),
        ('ResumeLight', 'segoeuil.ttf'),
        ('ResumeItalic', 'segoeuii.ttf'),
    ]:
        pdfmetrics.registerFont(TTFont(name, str(directory / filename)))
    pdfmetrics.registerFontFamily(
        'Resume', normal='Resume', bold='ResumeBold', italic='ResumeItalic', boldItalic='ResumeBold'
    )


def styles(accent):
    base = dict(fontName='Resume', textColor=BODY, fontSize=9.35, leading=13.2)
    return {
        'body': ParagraphStyle('Body', **base, spaceAfter=5),
        'summary': ParagraphStyle('Summary', **{**base, 'fontSize': 10, 'leading': 14.7}),
        'job': ParagraphStyle('Job', fontName='ResumeBold', fontSize=10.4, leading=14, textColor=INK),
        'date': ParagraphStyle('Date', fontName='Resume', fontSize=8.5, leading=14, textColor=MUTED, alignment=TA_RIGHT),
        'company': ParagraphStyle('Company', fontName='Resume', fontSize=9.25, leading=13, textColor=accent, spaceAfter=4),
        'bullet': ParagraphStyle('Bullet', **base, leftIndent=10, firstLineIndent=0, bulletIndent=0, spaceAfter=3),
        'skill_label': ParagraphStyle('SkillLabel', fontName='ResumeBold', fontSize=9.15, leading=13, textColor=INK, spaceAfter=3),
        'skill': ParagraphStyle('Skill', fontName='Resume', fontSize=8.85, leading=12.5, textColor=BODY),
        'degree': ParagraphStyle('Degree', fontName='ResumeBold', fontSize=9.1, leading=12.7, textColor=INK, spaceAfter=4),
        'school': ParagraphStyle('School', fontName='Resume', fontSize=8.65, leading=12, textColor=BODY, spaceAfter=2),
        'year': ParagraphStyle('Year', fontName='Resume', fontSize=8.3, leading=11, textColor=MUTED),
        'small': ParagraphStyle('Small', fontName='Resume', fontSize=8.5, leading=12, textColor=BODY),
    }


class SectionHeading(Flowable):
    def __init__(self, label, accent):
        super().__init__()
        self.label, self.accent = label.upper(), accent
        self.height = 29

    def wrap(self, available_width, available_height):
        self.width = available_width
        return available_width, self.height

    def draw(self):
        canvas = self.canv
        canvas.setFont('ResumeBold', 9)
        canvas.setFillColor(self.accent)
        text = canvas.beginText(0, 10)
        text.setCharSpace(1.15)
        text.textOut(self.label)
        canvas.drawText(text)
        label_width = pdfmetrics.stringWidth(self.label, 'ResumeBold', 9) + len(self.label) * 1.15
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.65)
        canvas.line(label_width + 12, 13.4, self.width, 13.4)


def paragraph(text, style):
    return Paragraph(escape(text), style)


def link(canvas, text, url, x, y, size=8.6, color=MUTED):
    canvas.setFont('Resume', size)
    canvas.setFillColor(color)
    canvas.drawString(x, y, text)
    width = pdfmetrics.stringWidth(text, 'Resume', size)
    canvas.linkURL(url, (x, y - 2, x + width, y + size + 1), relative=0, thickness=0)


def page_decoration(canvas, doc, target, accent):
    canvas.saveState()
    canvas.setFillColor(accent)
    canvas.rect(MARGIN, HEIGHT - 34, 35, 3, fill=1, stroke=0)
    canvas.setFillColor(INK)
    if doc.page == 1:
        canvas.setFont('ResumeBold', 27)
        canvas.drawString(MARGIN, HEIGHT - 73, 'Jean Breiner Forero')
        canvas.setFont('Resume', 12)
        canvas.setFillColor(MUTED)
        canvas.drawString(MARGIN, HEIGHT - 95, 'Software Technical Lead')
        canvas.setFillColor(accent)
        canvas.setFont('ResumeBold', 9.25)
        canvas.drawString(MARGIN, HEIGHT - 117, target['application'])

        left = MARGIN
        right = MARGIN + 267
        canvas.setFillColor(MUTED)
        canvas.setFont('Resume', 8.5)
        canvas.drawString(left, HEIGHT - 144, 'Mosquera, Cundinamarca, Colombia')
        canvas.drawString(left, HEIGHT - 157, 'Bogotá metropolitan area')
        link(canvas, 'jebrfoal@gmail.com', 'mailto:jebrfoal@gmail.com', right, HEIGHT - 144)
        canvas.setFont('Resume', 8.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(right, HEIGHT - 157, '+57 313 255 6327  /  +57 310 300 3481')

        link(canvas, 'linkedin.com/in/jeanforero', 'https://www.linkedin.com/in/jeanforero/', left, HEIGHT - 179, color=accent)
        link(canvas, 'github.com/JeanFore', 'https://github.com/JeanFore', left + 171, HEIGHT - 179, color=accent)
        link(canvas, 'jeanforero.wasd-game.com', CV_URL, left + 309, HEIGHT - 179, color=accent)
        canvas.setStrokeColor(RULE)
        canvas.line(MARGIN, HEIGHT - 194, WIDTH - MARGIN, HEIGHT - 194)
    else:
        canvas.setFont('ResumeBold', 12)
        canvas.drawString(MARGIN, HEIGHT - 60, 'Jean Breiner Forero')
        canvas.setFont('Resume', 9)
        canvas.setFillColor(MUTED)
        canvas.drawRightString(WIDTH - MARGIN, HEIGHT - 60, 'Experience and education')
        canvas.setStrokeColor(RULE)
        canvas.line(MARGIN, HEIGHT - 76, WIDTH - MARGIN, HEIGHT - 76)

    canvas.setStrokeColor(RULE)
    canvas.line(MARGIN, 39, WIDTH - MARGIN, 39)
    canvas.setFont('Resume', 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(MARGIN, 24, 'Jean Breiner Forero')
    canvas.drawRightString(WIDTH - MARGIN, 24, f'{doc.page:02d} / 02')
    canvas.restoreState()


def job(role, style, compact=False):
    title = Table(
        [[paragraph(role['title'], style['job']), paragraph(role['dates'], style['date'])]],
        colWidths=[CONTENT_WIDTH - 119, 119],
    )
    title.setStyle(TableStyle([
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    content = [title, paragraph(role['company'], style['company'])]
    if role['description']:
        content.append(paragraph(role['description'], style['body']))
    for bullet in role['bullets']:
        content.append(Paragraph(escape(bullet), style['bullet'], bulletText='•'))
    content.append(Spacer(1, 6 if compact else 11))
    return KeepTogether(content)


def skills_grid(data, style):
    cards = []
    for label, details in data:
        cards.append([paragraph(label, style['skill_label']), paragraph(details, style['skill'])])
    grid = Table([[cards[0], cards[2]], [cards[1], cards[3]]], colWidths=[CONTENT_WIDTH / 2] * 2)
    grid.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), PAPER),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('LINEBELOW', (0, 0), (-1, 0), 0.65, colors.white),
        ('LINEAFTER', (0, 0), (0, -1), 6, colors.white),
    ]))
    return grid


def education_grid(data, style):
    cards = []
    for degree, school, dates in data:
        cards.append([
            paragraph(degree, style['degree']),
            paragraph(school, style['school']),
            paragraph(dates, style['year']),
        ])
    grid = Table([[cards[0], cards[1]], [cards[2], cards[3]]], colWidths=[CONTENT_WIDTH / 2] * 2)
    grid.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 17),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
    ]))
    return grid


def build(output=None):
    fonts()
    data = source_content()
    target = {
        'application': 'Target roles: AI Reviewer, AI Evaluator and Quality Reviewer',
        'accent': '#087E83',
        'filename': 'Jean_Forero_CV_AI_Reviewer_EN.pdf',
    }
    data['summary'] = (
        'Software Technical Lead with experience in financial services, ERP diagnostic testing, '
        'data validation and project and budget control. At Aspis Consulting, I develop applications '
        'and services with Credibanco using Java, APIs, databases and AWS delivery pipelines. Earlier '
        'work includes SQL diagnostic routines, XML validation and editing cost tables for Construdata '
        'magazine at LEGIS. I am seeking AI review and evaluation opportunities where I can apply '
        'this technical and analytical background to assess response accuracy, relevance, clarity '
        'and numerical consistency, investigate discrepancies and document feedback supported by evidence.'
    )
    data['skills'] = [
        ('Validation and testing', 'SQL diagnostic routines, XML validation, ERP implementation, database schemas and queries'),
        ('Quantitative analysis', 'Budgeting, cost control, resource allocation, financial management and financial services'),
        ('Software and tools', 'Java, Python, TypeScript, NestJS, React, SQL, MySQL, APIs, AWS, GitHub and CI/CD'),
        ('Content and context', 'Cost-table editing, report preparation, client requirements, project coordination and Colombian business context'),
    ]
    # Bring the most relevant testing, technical and editorial evidence forward.
    relevant_roles = [data['roles'][0], data['roles'][1], data['roles'][10]]
    additional_roles = sorted(
        [role for index, role in enumerate(data['roles']) if index not in (0, 1, 10)],
        key=lambda role: datetime.strptime(role['dates'].split(' - ')[0], '%b %Y'),
        reverse=True,
    )
    accent = colors.HexColor(target['accent'])
    style = styles(accent)
    out = Path(output) if output else ROOT / 'output/pdf' / target['filename']
    out.parent.mkdir(parents=True, exist_ok=True)
    doc = BaseDocTemplate(
        str(out), pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=0, bottomMargin=51,
        title='Jean Breiner Forero - AI Review and Quality Evaluation Resume',
        author='Jean Breiner Forero', subject=target['application'],
        creator='Jean Forero resume design', pageCompression=1,
    )
    first = Frame(MARGIN, 51, CONTENT_WIDTH, HEIGHT - 51 - 204, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    second = Frame(MARGIN, 51, CONTENT_WIDTH, HEIGHT - 51 - 86, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    decorate = lambda canvas, document: page_decoration(canvas, document, target, accent)
    doc.addPageTemplates([
        PageTemplate(id='first', frames=first, onPage=decorate),
        PageTemplate(id='continuation', frames=second, onPage=decorate),
    ])
    story = [SectionHeading('Professional summary', accent), paragraph(data['summary'], style['summary'])]
    story.extend([Spacer(1, 7), SectionHeading('Relevant strengths', accent), skills_grid(data['skills'], style), Spacer(1, 7)])
    story.append(SectionHeading('Relevant professional experience', accent))
    for role in relevant_roles:
        story.append(job(role, style))
    story.extend([NextPageTemplate('continuation'), PageBreak(), SectionHeading('Additional professional experience', accent)])
    for role in additional_roles:
        story.append(job(role, style, compact=True))
    story.extend([SectionHeading('Education', accent), education_grid(data['education'], style)])
    story.extend([
        SectionHeading('Continuing development', accent),
        paragraph('Independent study in Terraform, clean architecture, unit testing and TDD, and cloud deployments.', style['small']),
        Spacer(1, 10),
        Paragraph(
            f'<b>Explore my online CV</b><br/>Professional experience, technical skills and education in English and Spanish.<br/>'
            f'<link href="{CV_URL}" color="{target["accent"]}">{CV_URL}</link>',
            style['small'],
        ),
    ])
    doc.build(story)
    print(json.dumps({'output': str(out), 'roles': len(data['roles']), 'education': len(data['education']), 'target': 'general AI review'}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    arguments = parser.parse_args()
    build(arguments.output)
