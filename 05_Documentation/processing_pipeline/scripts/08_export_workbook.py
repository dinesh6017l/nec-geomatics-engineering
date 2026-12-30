from pathlib import Path
from collections import Counter
import json
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Font,PatternFill,Border,Side,Alignment
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table,TableStyleInfo
from openpyxl.formatting.rule import CellIsRule
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'; OUT=ROOT/'NEC_Geomatics_Engineering_Complete_Question_Bank.xlsx'

def load(name): return json.loads((DATA/name).read_text(encoding='utf-8'))
NAVY='17365D'; BLUE='1F4E78'; TEAL='0F6B78'; LIGHT='DDEBF7'; PALE='EAF3F5'; ALT='F4F7FA'; GOLD='FFF2CC'; RED='FCE4D6'; GREEN='E2F0D9'; WHITE='FFFFFF'; DARK='1F2937'
THIN=Side(style='thin',color='CBD5E1')

def cell_text_answer(q):
    if q.get('correct_index') not in range(4) or len(q.get('options',[]))!=4:return ''
    return 'ABCD'[q['correct_index']]+'. '+str(q['options'][q['correct_index']])
def label(q):return 'AI-generated / syllabus-derived' if q.get('generated') else f'Collected original — {q.get("source","")}'
def set_style(ws,widths=None,freeze='A2',filter=True):
    ws.freeze_panes=freeze
    ws.sheet_view.showGridLines=False
    if widths:
        for col,w in widths.items():ws.column_dimensions[col].width=w
    else:
        for i in range(1,ws.max_column+1):ws.column_dimensions[get_column_letter(i)].width=22
    if ws.max_row>=1:
        ws.auto_filter.ref=ws.dimensions if filter else None
        for c in ws[1]:
            c.fill=PatternFill('solid',fgColor=NAVY);c.font=Font(name='Aptos',size=10,bold=True,color=WHITE);c.alignment=Alignment(wrap_text=True,vertical='center')
        ws.row_dimensions[1].height=30
    for row in ws.iter_rows(min_row=2):
        max_lines=1
        for c in row:
            c.font=Font(name='Aptos',size=10,color=DARK)
            c.alignment=Alignment(wrap_text=True,vertical='top')
            c.border=Border(bottom=THIN)
            if c.row%2==0:c.fill=PatternFill('solid',fgColor=ALT)
            value='' if c.value is None else str(c.value)
            width=max(8,ws.column_dimensions[c.column_letter].width or 12)
            lines=sum(max(1,int((len(part)+width*0.85-1)//(width*0.85))) for part in (value.splitlines() or ['']))
            max_lines=max(max_lines,lines)
        ws.row_dimensions[row[0].row].height=min(409,max(36,max_lines*14+10))
    ws.sheet_properties.pageSetUpPr.fitToPage=True
    ws.page_setup.fitToWidth=1; ws.page_setup.fitToHeight=0;ws.page_setup.orientation='landscape'

def add_sheet(wb,title,headers,rows,widths=None):
    ws=wb.create_sheet(title);ws.append(headers)
    for r in rows:ws.append(r)
    set_style(ws,widths)
    return ws

def main():
    allq=load('validated_questions.json')['questions']; syll=load('official_syllabus.json')['subtopics']; sets=load('sets.json'); dupe=load('duplicates.json'); source=load('source_inspection.json'); valreport=load('answer_validation_report.json')
    qmap={q['question_id']:q for q in allq}; originals=[q for q in allq if not q.get('generated')]; generated=[q for q in allq if q.get('generated')]; classified=[q for q in allq if q.get('subtopic_number')]; unclassified=[q for q in allq if not q.get('subtopic_number')]
    wb=Workbook(); dash=wb.active;dash.title='Dashboard';dash.sheet_view.showGridLines=False;dash.sheet_properties.tabColor=TEAL
    dash.merge_cells('A1:H1');dash['A1']='NEC GEOMATICS ENGINEERING — QUESTION BANK & PRACTICE SYSTEM';dash['A1'].font=Font(name='Aptos Display',size=18,bold=True,color=WHITE);dash['A1'].fill=PatternFill('solid',fgColor=NAVY);dash['A1'].alignment=Alignment(vertical='center');dash.row_dimensions[1].height=38
    dash['A3']='Workbook summary';dash['A3'].font=Font(bold=True,size=13,color=BLUE)
    cov=sum(x['total_questions']>0 for x in sets['coverage']);
    total_sets=len(sets['chapter_wise_sets'])+len(sets['subtopic_wise_sets'])+len(sets['numerical_sets'])+len(sets['weak_area_sets'])+len(sets['full_mock_tests'])
    metrics=[('Original source records',len(originals)),('Generated syllabus-derived questions',len(generated)),('Classified questions',len(classified)),('Unclassified / review',len(unclassified)),('Total practice and mock sets',total_sets),('Full-syllabus mock tests',len(sets['full_mock_tests'])),('Chapter-wise sets',len(sets['chapter_wise_sets'])),('Subtopic-wise sets',len(sets['subtopic_wise_sets'])),('Numerical / weak-area sets',f'{len(sets["numerical_sets"])} / {len(sets["weak_area_sets"])}'),('Syllabus subtopics with ≥1 mapped item',f'{cov}/60 ({cov/60:.1%})'),('CSV-like rows recovered',source['recovered_single_cell_csv_rows']),('Numerical answer mismatches flagged',valreport['numerical_mismatches_flagged'])]
    for i,(metric_label,value) in enumerate(metrics,4):dash.cell(i,1,metric_label);dash.cell(i,2,value);dash.cell(i,1).font=Font(bold=True,color=DARK);dash.cell(i,2).font=Font(bold=True,color=TEAL)
    dash['D3']='Chapter distribution';dash['D3'].font=Font(bold=True,size=13,color=BLUE)
    for col,h in enumerate(['Chapter','Title','Classified','Collected','Generated','Subtopics covered'],4):dash.cell(4,col,h)
    for r,ch in enumerate(range(1,11),5):
        title=next(x['chapter_title'] for x in syll if x['chapter_number']==ch)
        subset=[q for q in classified if q['chapter_number']==ch]
        subcount=sum(1 for c in sets['coverage'] if c['chapter_number']==ch and c['total_questions'])
        vals=[ch,title,len(subset),sum(not q.get('generated') for q in subset),sum(bool(q.get('generated')) for q in subset),f'{subcount}/6']
        for c,v in enumerate(vals,4):dash.cell(r,c,v)
    dash['A16']='Navigation';dash['A16'].font=Font(bold=True,size=13,color=BLUE)
    nav=['Official_Syllabus','NEC_Sample','Chapter_Wise_Bank','Practice_Sets','Answer_Key','Detailed_Explanations','Numerical_Practice','Quick_Revision_CheatSheet','Full_Mock_Tests','Set_Distribution_Audit','Question_Statistics','Duplicate_Review','Correction_Log','Unclassified_Review','Original_Data_Archive']
    for i,name in enumerate(nav,17):
        dash.cell(i,1,name);dash.cell(i,1).hyperlink=f"#'{name}'!A1";dash.cell(i,1).style='Hyperlink'
    dash['D17']='Coverage note';dash['D17'].font=Font(bold=True,color=BLUE)
    dash['D18']='Coverage means at least one rule-mapped or generated question exists for the subtopic. This is not a claim of exhaustive examination coverage. Review source counts and flags in Official_Syllabus and Question_Statistics.'
    dash['D18'].alignment=Alignment(wrap_text=True,vertical='top');dash.merge_cells('D18:H20')
    dash['D22']='Classification / answer caution';dash['D22'].font=Font(bold=True,color=BLUE)
    dash['D23']='Mapping is transparent keyword-based triage. Low-confidence items are kept in Unclassified_Review. Original answer keys are preserved; only recognized numerical families were recalculated. Flagged items and generated items need expert review before high-stakes use.';dash['D23'].alignment=Alignment(wrap_text=True,vertical='top');dash.merge_cells('D23:H26')
    dash['D28']='Exam pattern note';dash['D28'].font=Font(bold=True,color=BLUE)
    dash['D29']='Mock tests use 100 × 1 mark, 10 per chapter and at least one per official subtopic. NEC model PDFs support 100 × 1; the 10-per-chapter allocation is reported in exam guidance and should be rechecked against the session-specific NEC notice.';dash['D29'].alignment=Alignment(wrap_text=True,vertical='top');dash.merge_cells('D29:H31')
    for col,w in {'A':42,'B':20,'C':4,'D':13,'E':43,'F':14,'G':14,'H':19}.items():dash.column_dimensions[col].width=w
    for row in dash.iter_rows(min_row=4,max_row=15,min_col=1,max_col=8):
        for c in row:
            c.border=Border(bottom=THIN);c.alignment=Alignment(wrap_text=True,vertical='top')
    for c in dash[4][3:9]:c.fill=PatternFill('solid',fgColor=BLUE);c.font=Font(bold=True,color=WHITE)
    dash.freeze_panes='A4'

    sylrows=[]
    for x in sets['coverage']:sylrows.append([x['chapter_number'],x['chapter_title'],x['subtopic_number'],x['subtopic_title'],x['official_code'],x['total_questions'],x['coverage_status'],x['original_questions'],x['generated_questions'],x['official_pdf_excerpt']])
    add_sheet(wb,'Official_Syllabus',['Chapter','Chapter title','Subtopic','Subtopic title','Official syllabus code','Total available questions','Coverage status','Collected questions','Generated questions','Official PDF text excerpt'],sylrows,{'A':10,'B':42,'C':12,'D':46,'E':18,'F':18,'G':24,'H':18,'I':18,'J':90})
    sample=[q for q in originals if q['source']=='NEC']
    rows=[[q['question_id'],q['source_row'],q['source'],q['question'],*[(q['options'][i] if len(q['options'])>i else '') for i in range(4)],q.get('answer_letter',''),q.get('correct_answer',''),q.get('explanation',''),q.get('subtopic_number') or 'Review',q.get('answer_validation','')] for q in sample]
    add_sheet(wb,'NEC_Sample',['Question ID','Original row','Source','Question','Option A','Option B','Option C','Option D','Correct option','Complete answer','Source explanation','Syllabus subtopic','Validation note'],rows,{'A':15,'B':12,'C':20,'D':65,'E':38,'F':38,'G':38,'H':38,'I':14,'J':45,'K':60,'L':18,'M':54})
    bankrows=[]
    for q in sorted(classified,key=lambda z:(z['chapter_number'],z['subtopic_number'],z['question_id'])):
        bankrows.append([q['question_id'],q['chapter_number'],q['chapter_title'],q['subtopic_number'],q['subtopic_title'],q['official_code'],q['question'],*[(q['options'][i] if len(q['options'])>i else '') for i in range(4)],q.get('answer_letter'),q.get('correct_answer'),q['source'],q['question_type'],q['difficulty'],q['classification_confidence'],q.get('answer_validation'),q.get('explanation','')])
    add_sheet(wb,'Chapter_Wise_Bank',['Question ID','Chapter','Chapter title','Subtopic','Subtopic title','Official code','Question','Option A','Option B','Option C','Option D','Correct option','Complete answer','Source designation','Question type','Difficulty','Mapping confidence','Answer validation','Source explanation'],bankrows,{'A':16,'B':10,'C':42,'D':13,'E':45,'F':16,'G':62,'H':33,'I':33,'J':33,'K':33,'L':14,'M':42,'N':34,'O':20,'P':14,'Q':18,'R':62,'S':60})
    practice=[]; answerrows=[]
    practice_definitions=(sets['chapter_wise_sets']+sets['subtopic_wise_sets']+sets['numerical_sets']+sets['weak_area_sets'])
    for s in practice_definitions:
        for qid in s['questions']:
            q=qmap[qid]; practice.append([s['set_number'],s['set_type'],qid,q.get('chapter_number'),q.get('subtopic_number'),q['question'],*[(q['options'][i] if len(q['options'])>i else '') for i in range(4)],label(q)])
            answerrows.append([s['set_number'],qid,q.get('answer_letter',''),q.get('correct_answer',''),label(q),q.get('answer_validation','')])
    add_sheet(wb,'Practice_Sets',['Set number','Set type','Question ID','Chapter','Subtopic','Question','Option A','Option B','Option C','Option D','Original/generated designation'],practice,{'A':20,'B':25,'C':16,'D':10,'E':13,'F':62,'G':32,'H':32,'I':32,'J':32,'K':38})
    # Mock-test answers are separate from the question pages.
    for s in sets['full_mock_tests']:
        for qid in s['questions']:
            q=qmap[qid];answerrows.append([s['set_number'],qid,q.get('answer_letter',''),q.get('correct_answer',''),label(q),q.get('answer_validation','')])
    aks=add_sheet(wb,'Answer_Key',['Set number','Question ID','Correct option','Complete correct answer','Source designation','Validation note'],answerrows,{'A':18,'B':16,'C':16,'D':55,'E':38,'F':75})
    detail=[]
    for q in allq:
        detail.append([q['question_id'],q.get('question',''),q.get('answer_letter',''),q.get('correct_answer',''),q.get('simple_explanation',''),q.get('technical_reasoning',''),q.get('formula',''),q.get('memory_trick',''),q.get('exam_tip',''),q.get('other_options_note',''),q.get('source',''),q.get('answer_validation','')])
    add_sheet(wb,'Detailed_Explanations',['Question ID','Question','Correct option','Complete correct answer','Simple explanation','Technical reasoning / source explanation','Formula / technical rule','Quick memory trick','Exam tip','Why other options are wrong','Source','Validation note'],detail,{'A':16,'B':62,'C':15,'D':44,'E':62,'F':62,'G':44,'H':38,'I':52,'J':55,'K':30,'L':68})
    numrows=[]
    for s in sets['numerical_sets']:
        for qid in s['questions']:
            q=qmap[qid];given=q.get('question',''); final=q.get('correct_answer',''); explanation=q.get('simple_explanation','')
            numrows.append([s['set_number'],qid,q.get('chapter_number'),q.get('subtopic_number'),q['question'],given,q.get('formula') or q.get('explanation',''),explanation,final,q.get('answer_validation',''),label(q)])
    add_sheet(wb,'Numerical_Practice',['Set number','Question ID','Chapter','Subtopic','Question','Given data / problem statement','Formula / source rule','Worked solution / available reasoning','Final answer','Validation note','Source'],numrows,{'A':16,'B':16,'C':10,'D':13,'E':62,'F':60,'G':44,'H':62,'I':42,'J':70,'K':38})
    cheat=[]
    static=[('Surveying','Fundamental principle','Work from whole to part.','Establish reliable primary control before densifying detail.','Avoids propagation of local errors.'),('Surveying','Levelling arithmetic','RL = HI − staff reading; HI = known RL + backsight.','HI up, staff reading down.','Check ΣBS − ΣFS = last RL − first RL.'),('Surveying','Traverse closure','Ideal closed traverse: Σlatitude = 0 and Σdeparture = 0.','North/east components close.','Angular and linear closure are separate checks.'),('Photogrammetry','Photo scale (near vertical, level ground)','Scale ≈ f/H.','F over height.','Use flying height above terrain for local scale.'),('Photogrammetry','Stereo','Parallax/disparity between overlapping images provides depth cue.','Two views, one disparity.','Stereo quality depends on overlap and geometry.'),('Remote sensing','Resolution','Spatial, spectral, radiometric, and temporal are distinct sensor properties.','Space / bands / brightness / revisit.','Smaller pixel does not alone guarantee higher positional accuracy.'),('Geodesy','Height relationship','h ≈ H + N; ellipsoidal height = orthometric height + geoid undulation.','Ellipsoid height over geoid.','Use consistent sign and datum convention.'),('GNSS','Pseudorange','ρ ≈ geometric range + receiver/satellite clock + propagation/error terms.','Pseudo = range plus errors.','Carrier phase is precise but ambiguous by integer cycles.'),('GNSS','DOP','Lower DOP generally means better satellite geometry.','Low DOP = good geometry.','DOP is geometry, not an absolute error value.'),('Cartography','Scale','Large-scale maps show smaller ground areas in greater detail.','Large scale, small denominator.','Scale is a ratio, not paper size.'),('Cartography','OGC web services','WMS = rendered map; WFS = features; WCS = coverages.','Map / Features / Coverage.','Check service version and operation.'),('GIS','Raster vs vector','Raster uses grid cells; vector represents points, lines, and polygons.','Pixels vs coordinates.','Cell size affects raster support and storage.'),('Spatial DB','SQL filtering','WHERE filters rows before grouping; HAVING filters groups after aggregation.','WHERE rows; HAVING groups.','A common SQL ordering trap.'),('Spatial DB','R-tree','Hierarchical index of spatial bounding rectangles.','R = rectangles.','Bounding box candidates require exact geometry predicate.'),('Engineering survey','Echo sounding','Depth ≈ sound speed × two-way travel time / 2.','Out-and-back, halve it.','Apply draft and water-level/tide corrections.'),('Engineering survey','Simple circular curve','T = R tan(Δ/2).','Half-angle tangent.','Use consistent angular units.'),('Quantity survey','Prismoidal volume','V = L(A₁ + 4Aₘ + A₂)/6.','1-4-1 over 6.','Different from average-end-area formula.'),('Project economics','NPV','NPV = Σ CFₜ/(1+i)ᵗ with consistent signs.','Discount each flow to now.','Positive NPV is at the chosen discount rate.'),('Project planning','PERT expected time','tₑ = (tₒ + 4tₘ + tₚ)/6.','Optimistic + 4×most likely + pessimistic, over 6.','PERT standard deviation = (tₚ−tₒ)/6.'),('Project planning','Critical path','Total float = LS − ES = LF − EF; zero float activities are critical under current assumptions.','Zero float, critical.','Network and duration changes can change the critical path.')]
    for area,concept,rule,memory,tip in static:cheat.append([area,concept,rule,memory,tip,'Reference / revision aid'])
    for q in generated:
        if q.get('formula'):cheat.append([q['chapter_title'],q['subtopic_title'],q['formula'],q.get('memory_trick',''),q.get('exam_tip',''),q['question_id']])
    add_sheet(wb,'Quick_Revision_CheatSheet',['Area','Concept','Definition / formula / rule','Memory trick','Exam tip','Source / ID'],cheat,{'A':38,'B':40,'C':75,'D':42,'E':62,'F':28})
    mockrows=[]
    for s in sets['full_mock_tests']:
        for pos,qid in enumerate(s['questions'],1):
            q=qmap[qid];mockrows.append([s['set_number'],s['set_type'],pos,qid,q.get('chapter_number'),q.get('subtopic_number'),q['question'],*[(q['options'][i] if len(q['options'])>i else '') for i in range(4)],label(q)])
    add_sheet(wb,'Full_Mock_Tests',['Set number','Set type','Question #','Question ID','Chapter','Subtopic','Question','Option A','Option B','Option C','Option D','Source designation'],mockrows,{'A':18,'B':38,'C':12,'D':16,'E':10,'F':13,'G':62,'H':32,'I':32,'J':32,'K':32,'L':38})
    auditrows=[]
    for a in sets['set_distribution_audit']:
        auditrows.append([a['set_number'],a['chapter_number'],a['chapter_title'],a['subtopic_number'],a['official_code'],a['subtopic_question_count'],a['chapter_question_count'],a['test_question_count'],json.dumps(a['source_distribution'],ensure_ascii=False),json.dumps(a['difficulty_distribution'],ensure_ascii=False),a['numerical_count'],a['non_numerical_count'],a['allocation_components']['breadth'],a['allocation_components']['technical_depth'],a['allocation_components']['numerical_importance'],a['allocation_components']['nec_sample_representation'],a['allocation_components']['coverage_gap'],a['allocation_weight'],json.dumps(sets['allocation_weights'],ensure_ascii=False),a['chapter_check'],a['subtopic_check'],a['mapped_code_check'],a['unique_question_count'],a['unique_question_check'],a['all_subtopics_check']])
    add_sheet(wb,'Set_Distribution_Audit',['Set number','Chapter number','Chapter name','Subtopic number','Official subtopic code','Questions from this subtopic','Questions from this chapter','Total questions in mock','Question source distribution (chapter)','Difficulty distribution (chapter)','Numerical questions (chapter)','Non-numerical questions (chapter)','Breadth score','Technical depth score','Numerical importance score','NEC sample representation score','Coverage gap score','Final allocation score','Weight coefficients','10-per-chapter check','Subtopic represented check','Official-code mapping check','Unique questions in full test','No within-set duplicates check','All 60 subtopics represented check'],auditrows,{'A':16,'B':13,'C':46,'D':14,'E':20,'F':20,'G':20,'H':19,'I':45,'J':36,'K':20,'L':22,'M':15,'N':18,'O':20,'P':25,'Q':18,'R':17,'S':75,'T':22,'U':24,'V':24,'W':22,'X':25,'Y':30})
    statrows=[]
    for ch in range(1,11):
        subsets=[q for q in allq if q.get('chapter_number')==ch]
        title=next(x['chapter_title'] for x in syll if x['chapter_number']==ch)
        statrows.append(['Chapter',str(ch),title,len(subsets),sum(not q.get('generated') for q in subsets),sum(bool(q.get('generated')) for q in subsets),''])
    for c in sets['coverage']:statrows.append(['Subtopic',c['subtopic_number'],c['subtopic_title'],c['total_questions'],c['original_questions'],c['generated_questions'],c['coverage_status']])
    for name in sorted(set(q.get('source','') for q in allq)):statrows.append(['Source',name,'',sum(q.get('source')==name for q in allq),'','',''])
    for name in sorted(set(q.get('difficulty','') for q in allq)):statrows.append(['Difficulty',name,'',sum(q.get('difficulty')==name for q in allq),'','',''])
    for name in sorted(set(q.get('question_type','') for q in allq)):statrows.append(['Question type',name,'',sum(q.get('question_type')==name for q in allq),'','',''])
    add_sheet(wb,'Question_Statistics',['Dimension','Code / value','Title','Total','Collected','Generated','Coverage / note'],statrows,{'A':20,'B':24,'C':48,'D':16,'E':16,'F':16,'G':38})
    duprows=[]
    for d in dupe['duplicate_groups']:duprows.append([d['kind'],', '.join(d['question_ids']),d.get('similarity',''),d['representative_text'],d['suggested_action']])
    add_sheet(wb,'Duplicate_Review',['Review type','Question IDs','Similarity','Representative question','Suggested action'],duprows,{'A':22,'B':55,'C':14,'D':70,'E':70})
    correction_rows=[['Processing policy','','','All sources','Original wording, option text, and answer keys','No silent technical changes were made. Source answer indices are preserved and displayed as A/B/C/D only when valid.','Documented policy']]
    for q in originals:
        if q.get('recovered'):
            correction_rows.append(['CSV-like row recovery',q['question_id'],q.get('source_row'),q.get('source'),q.get('raw_cells',[None])[0] if q.get('raw_cells') else '', 'Parsed recoverable source/question/options/index/explanation into structured fields; original raw cell retained in Original_Data_Archive.','Recovered'])
    for issue in source.get('unrecoverable_rows',[]):
        q=next((x for x in originals if x.get('source_row')==issue.get('row')),None)
        correction_rows.append(['Structural MCQ flag',q['question_id'] if q else '',issue.get('row'),q.get('source','') if q else '',q.get('question','') if q else issue.get('reason',''),'Retained without inventing options or changing the answer; verify before use. '+issue.get('reason',''),'Needs review'])
    for q in unclassified:
        correction_rows.append(['Syllabus mapping review',q['question_id'],q.get('source_row'),q.get('source'),q.get('question'),'Left unclassified because deterministic mapping was low-confidence; review manually.','Needs expert mapping'])
    for q in generated:
        correction_rows.append(['Generated question',q['question_id'],'',q.get('source'),q.get('question'),'New syllabus-derived item, clearly labeled; not represented as a historical NEC question.','Generated — review before high-stakes use'])
    add_sheet(wb,'Correction_Log',['Record type','Question ID','Original row','Source','Original text / issue','Action taken / review note','Status'],correction_rows,{'A':26,'B':18,'C':14,'D':28,'E':72,'F':90,'G':36})
    uncrows=[]
    for q in unclassified:uncrows.append([q['question_id'],q.get('source_row'),q.get('source'),q.get('question'),json.dumps(q.get('options',[]),ensure_ascii=False),q.get('correct_answer',''),q.get('classification_confidence'),', '.join(q.get('classification_hits',[])),q.get('review_flag'),q.get('explanation','')])
    add_sheet(wb,'Unclassified_Review',['Question ID','Original row','Source','Question','Options','Preserved answer','Confidence','Keyword evidence','Reason for review','Source explanation'],uncrows,{'A':16,'B':12,'C':24,'D':65,'E':65,'F':42,'G':16,'H':45,'I':62,'J':60})
    arch=[]
    # raw_cells retains the exact original values (including malformed single-cell records) as JSON.
    for q in originals:arch.append([q['question_id'],q.get('source_row'),q.get('source'),q.get('question'),json.dumps(q.get('options',[]),ensure_ascii=False),q.get('correct_index'),q.get('answer_letter',''),q.get('correct_answer',''),q.get('explanation',''),bool(q.get('recovered')),json.dumps(q.get('raw_cells',[]),ensure_ascii=False),q.get('subtopic_number') or '',q.get('answer_validation','')])
    add_sheet(wb,'Original_Data_Archive',['Question ID','Original row','Original source/category','Original question','Recovered options JSON','Original zero-based answer index','Converted option','Complete answer','Original explanation','Recovered CSV-like row','Original raw cells JSON','Mapped subtopic','Validation note'],arch,{'A':16,'B':12,'C':32,'D':65,'E':75,'F':22,'G':16,'H':45,'I':65,'J':22,'K':85,'L':16,'M':74})
    for ws in wb.worksheets:
        ws.sheet_properties.tabColor=BLUE if ws.title not in ('Dashboard','Unclassified_Review','Duplicate_Review') else (TEAL if ws.title=='Dashboard' else 'C65911')
    for wsname in ['Answer_Key','Numerical_Practice']:
        ws=wb[wsname]
        for row in range(2,ws.max_row+1):
            if wsname=='Answer_Key' and ws.cell(row,3).value:ws.cell(row,3).fill=PatternFill('solid',fgColor=GREEN);ws.cell(row,3).font=Font(bold=True,color='006100')
            if wsname=='Numerical_Practice' and 'FLAG' in str(ws.cell(row,10).value):ws.cell(row,10).fill=PatternFill('solid',fgColor=RED)
    wb.calculation.fullCalcOnLoad=True;wb.calculation.forceFullCalc=True
    wb.save(OUT)
    print(f'Wrote {OUT} ({OUT.stat().st_size:,} bytes), sheets={len(wb.sheetnames)}')
if __name__=='__main__':main()
