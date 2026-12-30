from pathlib import Path
from datetime import datetime
from collections import Counter
import json, shutil, re
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
root=Path.cwd(); xlsx=root/'02_Processed_Workbook'/'NEC_Geomatics_Engineering_Complete_Question_Bank.xlsx'
questions=json.loads((root/'05_Documentation'/'processing_pipeline'/'data'/'additional_review_questions.json').read_text(encoding='utf-8'))['questions']
report=json.loads((root/'03_Processing_Reports'/'Additional_Review_Import_Report.json').read_text(encoding='utf-8'))
backup=xlsx.with_name('NEC_Geomatics_Engineering_Complete_Question_Bank_pre_review_import_backup.xlsx')
if not backup.exists(): shutil.copy2(xlsx,backup)
wb=load_workbook(xlsx)
for name in ['Additional_1000_Review','Review_Import_Audit']:
 if name in wb.sheetnames: del wb[name]
ws=wb.create_sheet('Additional_1000_Review')
headers=['Review ID','Source file','Source question #','Source page','Source tag','Chapter code','Chapter','Subtopic code','Subtopic','Question','Option A','Option B','Option C','Option D','Source answer','Source explanation (unverified)','Raw source block','Structural status','Duplicate status','Duplicate of','Answer verification','Disposition']
ws.append(headers)
for q in questions:
 opts=(q.get('options') or [])+['']*4
 ws.append([q['question_id'],q['source_file'],q['source_question_number'],q.get('source_page'),q['source_tag'],q.get('chapter_code'),q.get('chapter_title'),q.get('official_code'),(str(q.get('subtopic_number') or '')+' '+str(q.get('subtopic_title') or '')).strip(),q['question'],*opts[:4],q.get('source_answer'),q.get('source_explanation'),q.get('raw_source_block'),q['structural_status'],q['duplicate_status'],q.get('duplicate_of'),'Not independently verified','Review-only; excluded from validated master and mock tests'])
ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
for c in ws[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='202428'); c.alignment=Alignment(wrap_text=True,vertical='top')
widths=[16,34,13,12,14,14,42,16,48,72,34,34,34,34,28,68,90,20,48,20,30,56]
for i,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(i)].width=w
for row in ws.iter_rows(min_row=2):
 for c in row: c.alignment=Alignment(wrap_text=True,vertical='top')

# audit sheet
wa=wb.create_sheet('Review_Import_Audit')
metrics=[('Metric','Value'),('Source file',report['file']),('Format','PDF'),('Pages',report['pages']),('Questions discovered',report['questions_discovered']),('Structurally valid option sets',report['structurally_valid']),('Structural flags',report['structural_flags']),('Mapped to official syllabus subtopics',report['subtopic_mapped']),('Exact duplicate matches',len(report['exact_duplicate_pairs'])),('Near-duplicate candidates',len(report['near_duplicate_pairs'])),('Answer keys independently verified',0),('Accepted into verified master bank',0),('Included in new independent mock tests',0),('Disposition','Separate review queue; source keys and explanations are not treated as verified.'),('Comparison scope','Exact text matching and high text similarity (>=0.92) against existing validated bank. Does not prove semantic uniqueness.'),('Next required action','Expert review each item; verify answer, explanation, source, near-duplicate and subtopic before promotion.')]
for row in metrics: wa.append(row)
wa.freeze_panes='A2'; wa.auto_filter.ref=wa.dimensions
for c in wa[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='202428')
wa.column_dimensions['A'].width=46; wa.column_dimensions['B'].width=110
for row in wa.iter_rows(min_row=2):
 for c in row: c.alignment=Alignment(wrap_text=True,vertical='top')
wb.save(xlsx)
# verify it can be reopened and records preserved
check=load_workbook(xlsx,read_only=True,data_only=True)
assert 'Additional_1000_Review' in check.sheetnames and check['Additional_1000_Review'].max_row==len(questions)+1
assert 'Full_Mock_Tests' in check.sheetnames and check['Full_Mock_Tests'].max_row==5001
print(json.dumps({'backup':str(backup),'workbook':str(xlsx),'imported':len(questions),'review_sheet_rows':check['Additional_1000_Review'].max_row,'mock_rows_preserved':check['Full_Mock_Tests'].max_row},ensure_ascii=False))
