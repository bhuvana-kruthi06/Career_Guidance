from pathlib import Path
import textwrap
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.style import WD_STYLE_TYPE
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'AI_Powered_Personalised_Career_Guidance_Project_Report.docx'
ASSETS = ROOT / 'figures'
ASSETS.mkdir(exist_ok=True)

NAVY = '17365D'
BLUE = '2F5597'
PALE = 'EAF0F7'
GRAY = '666666'

def set_cell_shading(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd'); shd.set(qn('w:fill'), fill); tcPr.append(shd)

def set_cell_margins(cell, top=90, start=100, bottom=90, end=100):
    tc = cell._tc; tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in('w:tcMar')
    if tcMar is None:
        tcMar = OxmlElement('w:tcMar'); tcPr.append(tcMar)
    for m,v in [('top',top),('start',start),('bottom',bottom),('end',end)]:
        el = tcMar.find(qn('w:'+m))
        if el is None: el = OxmlElement('w:'+m); tcMar.append(el)
        el.set(qn('w:w'),str(v)); el.set(qn('w:type'),'dxa')

def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr(); el=OxmlElement('w:tblHeader'); el.set(qn('w:val'),'true'); trPr.append(el)

def field(paragraph, code, shown='1'):
    r=paragraph.add_run(); begin=OxmlElement('w:fldChar'); begin.set(qn('w:fldCharType'),'begin')
    ins=OxmlElement('w:instrText'); ins.set(qn('xml:space'),'preserve'); ins.text=code
    sep=OxmlElement('w:fldChar'); sep.set(qn('w:fldCharType'),'separate')
    txt=OxmlElement('w:t'); txt.text=shown
    end=OxmlElement('w:fldChar'); end.set(qn('w:fldCharType'),'end')
    for e in (begin,ins,sep,txt,end): r._r.append(e)

def make_diagram(filename, title, boxes, arrows, width=1500, height=670):
    img=Image.new('RGB',(width,height),'white'); d=ImageDraw.Draw(img)
    try:
        font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24)
        small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
        bold=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',22)
    except Exception:
        font=small=bold=ImageFont.load_default()
    d.text((width//2,28),title,fill='#17365D',font=bold,anchor='mt')
    centers=[]
    for label,x,y,w,h,kind in boxes:
        fill='#EAF0F7' if kind!='store' else '#F1F5EA'
        d.rounded_rectangle((x,y,x+w,y+h),radius=18,fill=fill,outline='#2F5597',width=3)
        lines=label.split('\n'); total=len(lines)*31
        yy=y+(h-total)//2
        for line in lines:
            d.text((x+w//2,yy),line,fill='#18314F',font=small,anchor='mm'); yy+=31
        centers.append((x+w//2,y+h//2))
    for a,b,label in arrows:
        x1,y1=centers[a]; x2,y2=centers[b]
        d.line((x1+70 if x2>x1 else x1-70,y1,x2-70 if x2>x1 else x2+70,y2),fill='#506B88',width=4)
        ex=x2-70 if x2>x1 else x2+70; ey=y2
        d.polygon([(ex,ey),(ex-15,ey-10),(ex-15,ey+10)] if x2>x1 else [(ex,ey),(ex+15,ey-10),(ex+15,ey+10)],fill='#506B88')
        if label: d.text(((x1+x2)//2,(y1+y2)//2-24),label,fill='#555555',font=font,anchor='mm')
    img.save(ASSETS/filename)

make_diagram('architecture.png','Verified application architecture',[
 ('Student\nBrowser',35,220,190,130,'box'),('React 19\nVite workspace',300,220,230,130,'box'),
 ('Spring Boot 3\nREST API',620,220,230,130,'box'),('Python matcher\nsubprocess',940,220,230,130,'box'),
 ('O*NET skill map\nlocal CSV catalog',1260,220,210,130,'store'),('MySQL 8\noptional account data',690,460,250,120,'store'),
 ('Optional AI provider\nmentor / interview only',1000,460,290,120,'box')],[(0,1,'HTTPS/HTTP'),(1,2,'/api'),(2,3,'JSON'),(3,4,'read'),(2,5,'auth mode'),(2,6,'configured')],1500,650)
make_diagram('workflow.png','Profile to career development workflow',[
 ('Profile and\ninterest inputs',50,250,230,130,'box'),('Skill ratings\nand RIASEC',350,250,230,130,'box'),
 ('Weighted skill\ncoverage scoring',650,250,250,130,'box'),('Ranked roles\nand explanations',980,250,230,130,'box'),
 ('Skill gaps and\nlearning roadmap',1270,250,210,130,'box'),('Optional tools\nresume / interview / jobs',650,480,300,110,'box')],[(0,1,''),(1,2,''),(2,3,''),(3,4,''),(3,5,'optional')],1500,650)
make_diagram('data_pipeline.png','Occupational data preparation workflow',[
 ('Licensed O*NET\nsource files',50,240,240,140,'store'),('Inspect and clean\nsource workbooks',360,240,260,140,'box'),
 ('Normalize skill\nlabels',700,240,230,140,'box'),('Join skills, occupations,\ninterests and job zones',1010,240,300,140,'box'),
 ('Generated CSV catalogs\nmatcher and frontend',1340,240,145,140,'store')],[(0,1,''),(1,2,''),(2,3,''),(3,4,'')],1500,600)

doc=Document()
sec=doc.sections[0]
sec.page_width=Inches(8.5); sec.page_height=Inches(11)
sec.top_margin=Inches(.8); sec.bottom_margin=Inches(.8); sec.left_margin=Inches(.9); sec.right_margin=Inches(.85)
sec.header_distance=Inches(.35); sec.footer_distance=Inches(.4)
sec.different_first_page_header_footer=True

styles=doc.styles
normal=styles['Normal']; normal.font.name='Times New Roman'; normal.font.size=Pt(11.5); normal.font.color.rgb=RGBColor(0,0,0)
normal._element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
normal.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
normal.paragraph_format.line_spacing=1.25; normal.paragraph_format.space_after=Pt(6)
for sty,size,color in [('Title',22,NAVY),('Heading 1',16,NAVY),('Heading 2',13,BLUE),('Heading 3',11.5,'000000')]:
 s=styles[sty]; s.font.name='Times New Roman'; s.font.size=Pt(size); s.font.bold=True; s.font.color.rgb=RGBColor.from_string(color)
 s._element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
 s.paragraph_format.keep_with_next=True; s.paragraph_format.space_before=Pt(10); s.paragraph_format.space_after=Pt(5)
 s.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.LEFT
caption=styles['Caption']; caption.font.name='Times New Roman'; caption.font.size=Pt(10); caption.font.italic=True; caption.font.color.rgb=RGBColor.from_string('333333')
caption.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER; caption.paragraph_format.space_after=Pt(8)

def p(text='',boldlead=None,align=None,italic=False):
    para=doc.add_paragraph()
    if boldlead and text.startswith(boldlead):
        para.add_run(boldlead).bold=True; para.add_run(text[len(boldlead):])
    else:
        run=para.add_run(text); run.italic=italic
    if align is not None: para.alignment=align
    return para

def center(text,size=12,bold=False,color='000000'):
    para=doc.add_paragraph(); para.alignment=WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_after=Pt(8)
    r=para.add_run(text); r.bold=bold; r.font.size=Pt(size); r.font.color.rgb=RGBColor.from_string(color)
    return para

def h(text,level=1): doc.add_heading(text,level)

def page(): doc.add_page_break()

def table(headers, rows, widths=None, font=10):
    t=doc.add_table(rows=1, cols=len(headers)); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    set_repeat_table_header(t.rows[0])
    for i,v in enumerate(headers):
        c=t.rows[0].cells[i]; c.text=str(v); set_cell_shading(c,NAVY); set_cell_margins(c)
        for r in c.paragraphs[0].runs: r.font.name='Times New Roman'; r.font.size=Pt(font); r.font.bold=True; r.font.color.rgb=RGBColor(255,255,255)
    for ridx,row in enumerate(rows):
        cells=t.add_row().cells
        for i,v in enumerate(row):
            cells[i].text=str(v); cells[i].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER; set_cell_margins(cells[i])
            if ridx%2==1: set_cell_shading(cells[i],'F3F6FA')
            for para in cells[i].paragraphs:
                para.paragraph_format.space_after=Pt(1); para.paragraph_format.line_spacing=1.05
                for r in para.runs: r.font.name='Times New Roman'; r.font.size=Pt(font)
    if widths:
        for row in t.rows:
            for i,w in enumerate(widths): row.cells[i].width=Inches(w)
    return t

def caption(label,text):
    para=doc.add_paragraph(style='Caption')
    para.add_run(label+' ').bold=True; para.add_run(text)
    return para

def figure(filename,label,text,width=6.2):
    para=doc.add_paragraph(); para.alignment=WD_ALIGN_PARAGRAPH.CENTER
    para.add_run().add_picture(str(ASSETS/filename),width=Inches(width))
    caption(label,text)

def toc_field(code):
    para=doc.add_paragraph(); field(para,code,'Open in Word to populate page numbers')

def add_page_number(sec):
    sec.footer.is_linked_to_previous=False
    f=sec.footer.paragraphs[0]; f.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=f.add_run(''); field(f,'PAGE')

# Cover
center('KAKATIYA INSTITUTE OF TECHNOLOGY & SCIENCE',14,True,NAVY)
center('WARANGAL, TELANGANA',12,True)
center('DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING',12,True)
for _ in range(2): doc.add_paragraph()
center('B TECH MAJOR PROJECT REPORT',15,True,BLUE)
center('AI Powered Personalised Career Guidance and Skill Gap Analysis Platform',22,True,NAVY)
center('A project report submitted in partial fulfilment of the requirements for the award of the degree of',11)
center('BACHELOR OF TECHNOLOGY',14,True)
center('in COMPUTER SCIENCE AND ENGINEERING',12,True)
for _ in range(2): doc.add_paragraph()
center('Submitted by',11,True)
center('CHALAMALLA BHUVANA KRUTHI',13,True)
center('Roll No. B23CS023',11)
center('Under the guidance of',11,True)
center('Dr. N. Jayashree',12,True)
center('Department of Computer Science and Engineering',11)
for _ in range(2): doc.add_paragraph()
center('[Academic Year]',11,True)
front=doc.add_section(WD_SECTION.NEW_PAGE)
front.page_width=Inches(8.5); front.page_height=Inches(11)
front.top_margin=Inches(.8); front.bottom_margin=Inches(.8); front.left_margin=Inches(.9); front.right_margin=Inches(.85)
front.footer_distance=Inches(.4)
pg=OxmlElement('w:pgNumType'); pg.set(qn('w:start'),'1'); pg.set(qn('w:fmt'),'lowerRoman'); front._sectPr.append(pg)

# Front matter
center('CERTIFICATE',16,True,NAVY)
p('This is to certify that the major project report entitled “AI-Powered Personalised Career Guidance and Skill Gap Analysis Platform” is a bona fide record of the work carried out by Chalamalla Bhuvana Kruthi (Roll No. B23CS023), a student of the Department of Computer Science and Engineering, Kakatiya Institute of Technology & Science, Warangal, under my guidance during the academic year [Academic Year].')
p('The report is submitted in partial fulfilment of the requirements for the award of the Bachelor of Technology degree in Computer Science and Engineering. The work presented here is based on the project implementation and its available technical documentation.')
for _ in range(3): doc.add_paragraph()
table(['Project Supervisor','Head of Department'],[['Dr. N. Jayashree\n[Designation]','[Head of Department Name]\nProfessor / Head']],font=10.5)
for _ in range(3): doc.add_paragraph()
center('External Examiner: ______________________________',11)
center('Date: __________________  Place: Warangal',11)
page()
center('DECLARATION',16,True,NAVY)
p('I, Chalamalla Bhuvana Kruthi (Roll No. B23CS023), declare that this report entitled “AI-Powered Personalised Career Guidance and Skill Gap Analysis Platform” has been prepared by me for academic submission. The technical description is based on the project source code, repository documentation, and the cited data and software references. Where a capability depends on optional configuration or generated local data, that condition is stated in the report.')
p('I have acknowledged the external datasets, standards, and software documentation used in preparing this report. The project source code has not been altered for the purpose of generating this document.')
for _ in range(4): doc.add_paragraph()
center('Signature of the Student',11,True)
center('Chalamalla Bhuvana Kruthi',11)
center('Roll No. B23CS023',11)
page()
center('ACKNOWLEDGEMENT',16,True,NAVY)
p('I express my sincere gratitude to my project supervisor, Dr. N. Jayashree, for her guidance and support during the development of this major project. Her direction helped me organize the work and present the system in a clear and technically grounded manner.')
p('I thank the Head of the Department and the faculty members of the Department of Computer Science and Engineering at Kakatiya Institute of Technology & Science, Warangal, for providing the academic environment and resources needed to complete this work.')
p('I also acknowledge the maintainers of the O*NET Database and the European Commission’s ESCO classification for making occupational information available under their published terms. Their data supports the platform’s local career and skill catalogs. I am grateful to the authors and maintainers of the open-source libraries and frameworks used in the application.')
p('Finally, I thank my family and friends for their encouragement throughout the project.')
center('Chalamalla Bhuvana Kruthi\nB23CS023',11,True)
page()
center('ABSTRACT',16,True,NAVY)
p('Choosing a career direction requires students to connect their current abilities and interests with the skills required across occupations. This project presents a web platform that supports that exploration through an explainable career-matching workflow. A student records skill ratings and optional RIASEC interests; the system compares this profile with locally prepared occupational skill requirements, ranks occupations, identifies the largest skill gaps, and connects those gaps to learning resources and roadmap tasks.')
p('The application uses a React 19 and Vite frontend, a Java 24 and Spring Boot 3 REST API, and a Python matching engine built with pandas and NumPy. The matcher reads generated O*NET occupation-skill and metadata CSV catalogs. It maps the student’s 1–5 self-rating to the O*NET Level scale, calculates importance-weighted skill coverage, adds a capped interest-overlap bonus, and returns ranked occupations with strong skills and prioritized gaps. Optional account mode adds MySQL persistence managed by Flyway migrations. The wider workspace includes resume analysis, role-aware skill-gap tracking, learning roadmaps, project recommendations, interview practice, job-description matching, and an application tracker. An external AI provider is optional and is limited to configured mentor and interview feedback flows; deterministic career matching and job-description comparison remain local.')
p('The repository documents implementation and test evidence, but does not establish a controlled user study or predictive accuracy benchmark. Match scores are profile-similarity indicators, not probabilities of employment or career success. The project therefore serves as a decision-support and learning-planning aid and requires user judgment when interpreting its recommendations.')
p('Keywords: career guidance, skill gap analysis, O*NET, ESCO, explainable matching, learning roadmap, React, Spring Boot, Python.')
page()

# TOC front matter section
center('CONTENTS',16,True,NAVY)
toc_field('TOC \\o "1-3" \\h \\z \\u')
page()
center('LIST OF FIGURES AND TABLES',16,True,NAVY)
h('List of Figures',2)
for x in ['Figure 3.1  Data preparation workflow','Figure 4.1  Verified application architecture','Figure 4.2  Profile to career development workflow','Figure 4.3  Account data model overview']:
    p(x)
h('List of Tables',2)
for x in ['Table 1.1  Project objectives and evidence','Table 2.1  Functional requirements','Table 2.2  Non-functional requirements','Table 3.1  Technology stack','Table 4.1  Core data entities','Table 5.1  Verification evidence and limits']:
    p(x)
page()

# Chapters
main=doc.add_section(WD_SECTION.NEW_PAGE)
main.page_width=Inches(8.5); main.page_height=Inches(11)
main.top_margin=Inches(.8); main.bottom_margin=Inches(.8); main.left_margin=Inches(.9); main.right_margin=Inches(.85)
main.footer_distance=Inches(.4)
pg=OxmlElement('w:pgNumType'); pg.set(qn('w:start'),'1'); pg.set(qn('w:fmt'),'decimal'); main._sectPr.append(pg)
h('CHAPTER 1 INTRODUCTION',1)
h('1.1 Background',2)
p('Students often approach career selection with incomplete information. They may know a set of subjects or tools they enjoy, yet lack a structured way to compare those abilities with the skill profiles of occupations. Occupational catalogs can provide a common vocabulary for that comparison, while a web application can make the results easier to explore and revisit.')
p('The project addresses this need with a profile-driven career exploration platform. It combines self-reported skills, optional interest codes, occupational skill requirements, and curated learning resources. The system is designed to show why a role appears in a recommendation list and what skill areas could be developed next, rather than presenting a role title without supporting information.')
h('1.2 Problem Statement',2)
p('A student who is exploring careers needs to connect personal strengths and interests to occupational requirements and identify practical next steps. General-purpose lists of occupations do not perform this comparison for an individual profile. A useful system must organize occupational data, compare it consistently with student inputs, explain its ranking, and preserve progress when the user wants an account-backed workspace.')
h('1.3 Aim and Objectives',2)
p('The aim is to develop a web-based decision-support platform that personalizes career exploration and skill development using occupational data and transparent profile matching.')
table(['Objective','Implemented evidence'],[
 ('Collect a concise profile of skills and interests','Profile and assessment flows; ratings and optional RIASEC codes'),
 ('Recommend relevant occupations','Python matcher returns ranked occupation results with component scores'),
 ('Explain strengths and gaps','Strong-skill lists and importance-ranked skill gaps'),
 ('Support learning actions','Curated resources, roadmap tasks, and progress tracking'),
 ('Support continued use','Optional account, match history, saved roles, and persistent roadmap'),
 ('Extend career preparation','Resume review, mock interviews, job-description matching, and application tracking')],font=9.5)
caption('Table 1.1','Project objectives and evidence in the implementation')
h('1.4 Scope',2)
p('The project covers the student-facing career exploration flow and related career-preparation tools available in the repository. Its core matching function uses locally generated occupational data and student-entered ratings. Guest matching can operate without MySQL. Account-backed profiles, sessions, saved careers, and roadmap progress depend on enabling authentication and database configuration. Optional AI feedback depends on a server-side provider configuration; local fallback logic is available for interview feedback.')
p('The platform does not make hiring decisions, certify skills, or guarantee career suitability. It is not a psychometric assessment instrument. It does not include a hosted deployment, telemetry service, independent security assessment, or formal accessibility audit in the verified project materials.')
h('1.5 Existing Practice and Motivation',2)
p('Career exploration commonly spans multiple disconnected activities: searching for occupations, comparing personal strengths, finding learning material, preparing for interviews, and tracking applications. The project motivation is to present these activities within a single workspace and link recommendations to skill gaps and development tasks. O*NET and ESCO provide structured occupation and skill concepts that can support this organization, subject to data version, vocabulary, and licensing constraints.')
h('1.6 Report Organization',2)
p('Chapter 2 defines system requirements and the project environment. Chapter 3 describes occupational data preparation and the matching method. Chapter 4 presents the architecture, modules, and persistence model. Chapter 5 describes implementation and verification evidence. Chapter 6 discusses limitations and future work, followed by the conclusion and references.')
page()

h('CHAPTER 2 REQUIREMENTS AND SYSTEM ANALYSIS',1)
h('2.1 Proposed System',2)
p('The proposed system accepts a profile containing skill ratings and optional interest selections, obtains occupation-skill requirements from a generated local catalog, computes a transparent similarity score, and displays ranked roles with explanations. The user can inspect role details, compare saved roles, review skill gaps, and use curated resources or roadmap tasks to plan learning. When account mode is enabled, selected records persist through the backend and MySQL.')
h('2.2 Functional Requirements',2)
table(['ID','Requirement','System behavior'],[
 ('FR1','Profile capture','Store guest preferences locally or synchronize account profile data when signed in.'),
 ('FR2','Skill assessment','Accept skill ratings and validate payload constraints before matching.'),
 ('FR3','Career matching','Return ranked occupations, score components, and skill evidence from the matcher.'),
 ('FR4','Career exploration','Search and filter occupation records and inspect role information.'),
 ('FR5','Skill-gap support','Compare profile ratings with selected-role requirements and prioritize gaps.'),
 ('FR6','Development planning','Provide curated learning resources and roadmap tasks with progress updates.'),
 ('FR7','Career tools','Support resume analysis, interview sessions, job-description comparison, and application records.'),
 ('FR8','Account persistence','When enabled, scope saved records to the authenticated account and permit account data management.')],font=9)
caption('Table 2.1','Functional requirements reflected in the available code and documentation')
h('2.3 Non-Functional Requirements',2)
table(['Quality area','Implementation consideration'],[
 ('Usability','React workspace groups exploration, planning, and career-preparation routes.'),
 ('Explainability','Matcher returns base score, interest bonus, assessed-skill counts, strong skills, and gaps.'),
 ('Privacy','Job-description analysis is deterministic and local; interview provider use is configurable.'),
 ('Security','Optional authentication uses access tokens and rotating refresh cookies; request limits are configured.'),
 ('Reliability','Health endpoint checks matcher data readiness; matcher concurrency and request sizes are bounded.'),
 ('Portability','Docker Compose definitions exist; generated licensed data must be mounted separately.'),
 ('Maintainability','Backend schema changes use versioned Flyway migrations; frontend and backend are separated.')],font=9.5)
caption('Table 2.2','Non-functional requirements and implementation notes')
h('2.4 Hardware and Software Requirements',2)
p('The repository setup specifies Python 3.15, Java 24 with Maven, Node.js with npm, and MySQL 8 when account persistence is enabled. Docker Desktop is an alternative for running the multi-service stack. No authoritative minimum processor, memory, or disk requirement is specified in the project documentation; therefore this report does not invent a minimum hardware configuration. A modern browser is required for the React interface.')
h('2.5 Technology Stack',2)
table(['Layer','Technology','Role'],[
 ('Frontend','React 19, Vite 7, JavaScript, CSS','Workspace pages, forms, charts, navigation, and client API calls'),
 ('REST backend','Java 24, Spring Boot 3.5.5','HTTP endpoints, validation, authentication, orchestration, and persistence'),
 ('Matching engine','Python, pandas, NumPy','Occupational data loading, weighted matching, score and gap computation'),
 ('Database','MySQL 8, Flyway','Optional account-scoped profile and career-tool persistence'),
 ('Data preparation','Python, pandas, NumPy','Inspection, cleaning, normalization, joining, and catalog export'),
 ('Optional AI feedback','OpenAI-compatible provider configuration','Mentor and interview feedback when configured; not core matching')],font=9.5)
caption('Table 2.3','Technology stack documented in the project repository')
page()

h('CHAPTER 3 DATA AND MATCHING METHODOLOGY',1)
h('3.1 Data Sources',2)
p('The project documentation identifies O*NET Database 31.0 and ESCO v1.2.1 as occupational data sources. O*NET provides occupation records and occupational descriptors with numeric ratings, including skill importance and level measures [1, 2]. ESCO provides a multilingual classification of occupations, skills, competences, and qualifications [3, 4]. The repository expects licensed raw source files to be placed locally; they are excluded from version control. This report does not reproduce the datasets or claim that a particular local release has been independently downloaded during report generation.')
h('3.2 Preparation Pipeline',2)
p('The data-processing scripts inspect expected source files, clean occupational and skill tables, normalize skill labels, and construct a career-skill map together with occupation metadata. The generated CSV files are consumed by the Python matcher and by the frontend skill catalog. On a fresh checkout, these derived files must be generated locally before matching and career search can operate. The data pipeline keeps original source workbooks and derived output in distinct directories.')
figure('data_pipeline.png','Figure 3.1','Data preparation workflow derived from the repository pipeline')
h('3.3 Skill Rating Conversion',2)
p('The interface accepts student ratings on a 1–5 scale. O*NET occupational descriptors use separate Importance and Level scales [2]. For matching, the engine clamps an incoming value to the student range and maps it linearly to the O*NET Level scale from 0 to 7:')
center('Lstudent = (r − 1) × 7 / 4',13,True,BLUE)
p('Here, r is the student rating and Lstudent is the converted level. The mapping preserves the endpoints: a rating of 1 maps to 0 and a rating of 5 maps to 7. The conversion is a project design choice for putting self-ratings on the same numeric range as occupation requirements; it does not validate the student’s actual proficiency.')
h('3.4 Importance-Weighted Skill Coverage',2)
p('For occupation o, the matcher iterates over its skill rows. Rows without a positive importance value or positive required level are skipped. For a skill j, coverage is the smaller of the student level and required level divided by the required level. The base match score is the importance-weighted mean of the included coverage values, multiplied by 100:')
center('BaseScore(o) = 100 × Σj [Importance(j,o) × min(Levelstudent(j), Levelrequired(j,o)) / Levelrequired(j,o)] / Σj Importance(j,o)',10.5,True,BLUE)
p('In quick-profile mode, only explicitly rated skills contribute. This means the score summarizes coverage among assessed skills; it should be interpreted alongside the count of assessed skills shown in the result. Unrated skills do not establish that a student has no competence. In full-profile mode, the engine uses the supplied profile map and treats absent skills as level zero, which can yield a broader set of gaps.')
h('3.5 Interest Bonus and Ranking',2)
p('The matcher reads up to three occupation RIASEC codes from career metadata. It counts overlaps between these codes and the student’s selected interest codes, applies the configured bonus per match, and caps the total bonus. The final score is the base score plus this bonus, capped at 100. Results below the minimum threshold are excluded; remaining occupations are sorted by final score and truncated to the requested result count.')
h('3.6 Skill-Gap Priority',2)
p('For any included skill whose required level exceeds the student level, the gap size is the positive difference between those levels. Gap priority is calculated as gap size multiplied by the occupation’s importance score. The matcher sorts gaps from highest to lowest priority and labels them using configured critical, moderate, or minor thresholds. The resulting order combines the magnitude of the gap with the occupational importance assigned to the skill.')
h('3.7 Algorithm',2)
table(['Step','Operation'],[
 ('1','Normalize skill names and clamp ratings to the supported input range.'),
 ('2','Convert each rating to the O*NET 0–7 level scale.'),
 ('3','For each occupation, select valid skill rows and compute importance-weighted coverage.'),
 ('4','Derive strong skills and calculate, label, and sort positive skill gaps.'),
 ('5','Compute the capped RIASEC overlap bonus and final score.'),
 ('6','Filter by minimum score, sort descending, assign ranks, and return top results.')],font=9.5)
caption('Table 3.1','Career matching algorithm implemented by the Python engine')
h('3.8 Privacy and Optional AI',2)
p('The project documentation states that job-description matching compares pasted text locally with saved profile, resume, and role data; it is not sent to an external provider. Interview feedback may use the configured server-side AI-compatible provider. A local rubric remains available when the provider is absent or fails. This optional path is separate from the deterministic occupation matching algorithm.')
page()

h('CHAPTER 4 SYSTEM ARCHITECTURE AND MODULES',1)
h('4.1 Architecture Overview',2)
p('The React client sends API requests to a Spring Boot service. The backend validates and coordinates requests and invokes the Python matching engine as a subprocess through a JSON bridge. The Python process reads the generated CSV catalog and returns matching results. In account mode, the backend persists user records in MySQL through Flyway-managed schema migrations. Career and resource catalogs remain local read-only inputs. Optional provider calls support selected mentor and interview feedback features.')
figure('architecture.png','Figure 4.1','Application architecture based on repository documentation and configuration')
h('4.2 Career Exploration Workflow',2)
p('The user begins with a profile and may select interests and rate skills. The client submits the assessment to the API, which forwards matching work to the Python engine. The result contains occupation metadata, rank, score components, strong skills, and gaps. The client can open an occupation, compare saved roles, and use a roadmap or resource to address a gap. Account-backed persistence is an optional configuration path.')
figure('workflow.png','Figure 4.2','Profile-to-development sequence represented in implemented features')
h('4.3 Frontend Modules',2)
table(['Module','Purpose'],[
 ('Profile and assessment','Collect profile details, skill ratings, and interest selections.'),
 ('Career match and results','Submit profile data, show ranked roles, explain scores, and compare scenarios.'),
 ('Career library','Search occupations, filter by interest, and inspect role descriptions and skills.'),
 ('Skill gaps and roadmap','Compare current and required levels, show learning resources, and track tasks.'),
 ('Resume analyzer','Accept text-based PDF resumes and display rule-based analysis and suggestions.'),
 ('Interview studio','Create role-specific practice sessions, collect answers, and present feedback.'),
 ('Job matcher and tracker','Compare a job description to profile skills and manage application records.'),
 ('Account and admin','Provide optional account settings and a protected administrative console.')],font=9.2)
h('4.4 Backend Modules',2)
p('The Spring Boot backend exposes REST APIs for matching, account operations, career tools, and administrative functions. The matcher bridge invokes a Python process, exchanges structured JSON, and applies concurrency and request-size limits. Optional authentication controls account-backed APIs. Refresh tokens are represented in the authentication design as rotating HTTP-only cookies, with CSRF protections for state-changing account requests. The backend also reads local catalogs and serves curated career resources.')
h('4.5 Persistence Model',2)
p('Guest profile state and preferences can remain in browser storage. When authentication is enabled, the relational database supports user identity and refresh-token records, profiles, match sessions and results, saved careers, roadmap items, assessments, resume analyses, skill-gap progress, job applications, and typed career-tool records. Administrative notes, audit logs, and extension content have separate tables. Versioned migrations define the account schema; the legacy standalone schema.sql file describes a broader draft schema and is not the runtime migration authority.')
table(['Entity group','Representative records','Purpose'],[
 ('Identity','users, refresh_tokens','Account identity and session renewal'),
 ('Profile and matching','student_profiles, match_sessions, match_results, saved_careers','Persist profile and recommendation history'),
 ('Growth','roadmap_items, skill_gap_progress','Store learning actions and progress'),
 ('Career tools','career_assessments, resume_analyses, career_tool_records, job_applications','Save preparation and application workflows'),
 ('Administration','admin_user_notes, admin_audit_logs, admin_content_items','Support protected administration and auditing')],font=9.5)
caption('Table 4.1','Core data entities represented in versioned database migrations')
page()

h('CHAPTER 5 IMPLEMENTATION AND VERIFICATION',1)
h('5.1 Frontend Implementation',2)
p('The frontend is a React single-page application built with Vite. Route-specific pages implement assessment, career results, career search, role details, comparison, roadmaps, resume analysis, interview practice, job matching, applications, and account settings. Shared components and API clients keep interaction patterns consistent. Guest state uses browser storage; authenticated flows communicate with account endpoints and maintain session state.')
h('5.2 Backend and Matcher Integration',2)
p('The backend provides the boundary between the browser, the Python engine, optional database storage, and configured feedback providers. It validates request bodies, constrains payload sizes, rate limits selected endpoints, and bounds concurrent matcher subprocesses. The Python engine loads its career skill map and metadata once per matcher instance, groups rows by occupation, scores each occupation, and serializes ranked results for the API.')
h('5.3 Resume, Interview, and Job Tools',2)
p('Resume analysis accepts a text-based PDF subject to a 5 MB file limit and a page limit enforced by the interface. The displayed analysis uses rule-based checks and suggestions; it should not be described as a machine-learning ATS predictor. Interview sessions comprise five questions and return feedback dimensions such as correctness, structure, communication, and improvement points. Provider use is conditional, and the local rubric cannot verify factual or technical correctness. Job-description analysis is deterministic and local, and its recommended learning tasks can be added to the roadmap. The application tracker supports create, update, delete, status movement, filters, summaries, and follow-up dates.')
h('5.4 Database and Deployment',2)
p('MySQL is optional for guest matching and is required for account-backed persistence. Flyway migrations are enabled when authentication configuration is active. Docker Compose definitions run a MySQL service, backend API, and frontend site; local generated data is mounted separately because source datasets and derived catalogs are not bundled into the repository. Production configuration expects explicit trusted origins and secure cookie configuration for HTTPS deployment.')
h('5.5 Verification Evidence',2)
p('The repository includes Python, Java, and frontend test suites, plus local smoke and end-to-end workflows. The available phase report dated 27 October 2026 records 32 passing frontend tests across two files and a successful Vite production build for the career-tools implementation phase. The same report states that Maven verification, Docker/live API, full authenticated end-to-end flow, and live MySQL persistence were not verified in that environment. These are repository-recorded results, not test runs performed while preparing this report.')
table(['Area','Evidence in repository','Limit'],[
 ('Frontend behavior','Phase 10 report: 32 tests passed across 2 files','Specific historical verification scope only'),
 ('Frontend build','Phase 10 report: Vite production build passed','Does not establish deployment readiness'),
 ('Backend Maven','Phase 10 report: not verified in that environment','No claim of successful current backend build'),
 ('Docker and live API','Phase 10 report: not verified','No live-stack result claimed'),
 ('MySQL persistence','Phase 10 report: not verified end to end','Migrations and code exist; live restart was not demonstrated'),
 ('Matching logic','Implementation and focused tests are present in repository','No accuracy benchmark or user study is documented')],font=9)
caption('Table 5.1','Verification evidence and its documented limits')
h('5.6 Results and Discussion',2)
p('The implemented system provides an end-to-end software path from profile input to ranked career suggestions and skill-gap actions, along with additional preparation tools. Its principal result is the integration of occupational data, deterministic scoring, explanatory output, and optional persistence in one application. The project materials do not provide labeled ground truth, a recruited user sample, comparative study, or validated prediction metrics. Consequently, no accuracy, effectiveness, or employment outcome is reported.')
p('The matching score can help prioritize exploration, but its meaning depends on self-reported ratings, the subset of skills assessed, the occupational data release, and the selected score configuration. A transparent formula makes the computation inspectable; it does not remove uncertainty in the input data or establish that the highest-ranked role is the best personal choice.')
page()

h('CHAPTER 6 LIMITATIONS AND FUTURE ENHANCEMENTS',1)
h('6.1 Limitations',2)
p('Student skill ratings are self-reported and have not been validated by a formal assessment instrument. A linear conversion to the O*NET Level scale is a convenient normalization rule, not a calibrated equivalence between personal ratings and occupational analyst scores. Match scores are similarity indicators and not hiring probabilities or forecasts of career success.')
p('The O*NET and ESCO vocabularies differ, and crosswalks between skill labels are approximate. Matching and occupation search depend on locally generated data, which is excluded from version control. The repository identifies clean-clone data delivery and licensing decisions as deployment constraints. Curated learning links can change and require users to confirm availability and terms.')
p('The account system and application have not had an independent penetration test or formal accessibility audit according to project documentation. Automated tests use H2 in MySQL mode; the available phase evidence does not verify live MySQL restart behavior or production-style Docker deployment. The repository does not include a hosted deployment, telemetry, or an external AI service as a required component.')
h('6.2 Future Enhancements',2)
p('Future work can evaluate recommendation quality with a clearly defined study involving student feedback and occupational guidance expertise. Such an evaluation should distinguish usability ratings from agreement with career professionals and should report sample size, protocol, and limitations. Skill self-ratings could be supplemented by evidence-based assessments or coursework records only with appropriate consent and privacy controls.')
p('The data pipeline could add explicit release manifests, reproducible checksums, dataset attribution metadata, and automated validation for missing occupations, skill scales, duplicate mappings, and stale resources. Vocabulary crosswalk confidence should be surfaced where O*NET and ESCO records are combined. A deployment bundle should describe how licensed datasets are acquired and regenerated without redistributing files outside their terms.')
p('Additional work could include accessibility testing, threat modeling and independent security review, browser and database integration testing, and a documented production deployment. User research can guide whether the current roadmap, interview, resume, and application features form a coherent flow. Any AI provider expansion should be accompanied by transparent data handling, consent, retention limits, and a clear local alternative.')
h('6.3 Conclusion',2)
p('The AI-Powered Personalised Career Guidance and Skill Gap Analysis Platform brings structured occupational information and a transparent matching method into a web-based student workspace. It connects profile skills and interests to ranked occupations, explains skill coverage and gaps, and links development opportunities to roadmaps and career-preparation tools. Its architecture separates the React interface, Spring Boot API, Python matcher, local catalogs, and optional MySQL account storage.')
p('The platform is best understood as a planning aid that makes career exploration more structured and explainable. Its recommendations depend on self-reported inputs and occupational data, and the project materials do not establish predictive accuracy or real-world career outcomes. Further validation, accessible deployment, and careful data governance are necessary before making stronger claims about effectiveness.')
page()

h('REFERENCES',1)
refs=[
 '[1] National Center for O*NET Development, “O*NET Database,” O*NET Resource Center. Available: https://www.onetcenter.org/database.html (accessed 3 November 2026).',
 '[2] National Center for O*NET Development, “Scales, Ratings, and Standardized Scores,” O*NET OnLine Help. Available: https://www.onetonline.org/help/online/scales (accessed 3 November 2026).',
 '[3] European Commission, “European Skills, Competences, Qualifications and Occupations (ESCO).” Available: https://employment-social-affairs.ec.europa.eu/policies-and-activities/skills-and-qualifications/skills-jobs/european-skillscompetences-qualifications-and-occupations-esco_en (accessed 3 November 2026).',
 '[4] European Commission, “Use ESCO,” ESCO Portal. Available: https://esco.europa.eu/en/use-esco (accessed 3 November 2026).',
 '[5] React Team, “React Documentation.” Available: https://react.dev/ (accessed 3 November 2026).',
 '[6] VMware Tanzu, “Spring Boot Reference Documentation.” Available: https://docs.spring.io/spring-boot/reference/ (accessed 3 November 2026).',
 '[7] Oracle, “MySQL 8.0 Reference Manual.” Available: https://dev.mysql.com/doc/refman/8.0/en/ (accessed 3 November 2026).',
 '[8] Redgate, “Flyway Documentation.” Available: https://documentation.red-gate.com/flyway (accessed 3 November 2026).',
 '[9] pandas Development Team, “pandas Documentation.” Available: https://pandas.pydata.org/docs/ (accessed 3 November 2026).',
 '[10] NumPy Developers, “NumPy Documentation.” Available: https://numpy.org/doc/ (accessed 3 November 2026).',
 '[11] U.S. Department of Labor, Employment and Training Administration, O*NET Database License and Attribution information. Available through the O*NET Resource Center at https://www.onetcenter.org/database.html (accessed 3 November 2026).',
 '[12] European Commission, ESCO use and download information. Available: https://esco.europa.eu/en/use-esco (accessed 3 November 2026).',
 '[13] AI-Powered Personalised Career Guidance and Skill Gap Analysis Platform, project repository README, architecture notes, matching documentation, limitations, source code, database migrations, and verification records, reviewed 3 November 2026.'
]
for x in refs:
    para=doc.add_paragraph(x); para.paragraph_format.left_indent=Inches(.28); para.paragraph_format.first_line_indent=Inches(-.28); para.paragraph_format.space_after=Pt(7)

page()
h('APPENDIX A SYSTEM REQUIREMENTS SUMMARY',1)
table(['Component','Requirement or configuration'],[
 ('Python data and matcher','Python 3.15; pandas and NumPy; generated local CSV data'),
 ('Backend','Java 24; Maven; Spring Boot 3.5.5'),
 ('Frontend','Node.js; npm; React 19; Vite 7'),
 ('Database','MySQL 8 when account persistence is enabled'),
 ('Data inputs','O*NET 31.0 and ESCO v1.2.1 source files acquired under their terms'),
 ('Optional AI','Server-side provider URL, model, and private key configuration'),
 ('Local deployment','Docker Desktop and Docker Compose, or separately started services'),
 ('Security settings','Private JWT secret, trusted CORS origins, HTTPS-secure cookies in production')],font=9.5)
h('APPENDIX B REPRESENTATIVE API RESPONSIBILITIES',1)
p('The API surface is organized by user task. Public or guest-capable functions support health checks and career matching. Account routes support profile, saved career, roadmap, assessment, resume, job-description, interview, and application records when authentication is enabled. Administrative routes are protected and support a content extension registry and audit records. The definitive route descriptions are maintained in the repository’s OpenAPI output and career-tools documentation; this report summarizes responsibilities rather than reproducing a potentially stale endpoint inventory.')
h('APPENDIX C FIGURE BASIS',1)
p('Figures 3.1, 4.1, and 4.2 are newly drawn explanatory diagrams derived from the verified repository architecture and data-processing workflow. They do not represent screenshots of a running deployment. No actual frontend screenshots were included in the supplied presentation or available as repository image assets at report preparation time; therefore no illustrative mockup is presented as an implementation result.')

# header/footer; update fields on opening
for s in doc.sections: add_page_number(s)
settings=doc.settings._element
upd=OxmlElement('w:updateFields'); upd.set(qn('w:val'),'true'); settings.append(upd)
doc.core_properties.title='AI Powered Personalised Career Guidance and Skill Gap Analysis Platform'
doc.core_properties.subject='B.Tech major project report'
doc.core_properties.author='Chalamalla Bhuvana Kruthi'
doc.core_properties.keywords='career guidance, skill gap, O*NET, ESCO, B.Tech project'
doc.save(OUT)
print(OUT)
