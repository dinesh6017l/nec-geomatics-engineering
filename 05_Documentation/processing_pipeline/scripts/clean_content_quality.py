from pathlib import Path
from collections import Counter
import json, re, shutil
from openpyxl import load_workbook

PROJECT=Path(__file__).resolve().parents[3]
ROOT=PROJECT/'05_Documentation'/'processing_pipeline'; DATA=ROOT/'data'
BOOK=PROJECT/'02_Processed_Workbook'/'NEC_Geomatics_Engineering_Complete_Question_Bank.xlsx'
SITE=PROJECT/'04_Website'/'public'/'data'
PLACEHOLDERS=[
 'no supporting explanation was supplied','source key is preserved and should be verified',
 'source bank does not supply option-by-option','no verified mnemonic was supplied',
 'consult the cited syllabus topic and verify flagged items','low-confidence rule-based syllabus mapping',
 'no supporting explanation was supplied in the source workbook','original answer key is retained; consult',
 'the source key is preserved and should be verified','verify the distinctions rather than infer an explanation',
 'use the stated technical distinction and check the syllabus topic',
 'no explanation was supplied in the source workbook'
]
FIELDS=['explanation','simple_explanation','technical_reasoning','other_options_note','formula','memory_trick','exam_tip']
TAG=re.compile(r'<\s*/?\s*(?:u|svg|span|div|p|br|b|i|em|strong)[^>]*>',re.I)
def clean(v):
 if not isinstance(v,str): return v,False
 orig=v; v=TAG.sub('',v); v=re.sub(r'(?i)svgHide\s*','',v); v=re.sub(r'&lt;\s*/?\s*(?:u|svg)[^&]*&gt;','',v,flags=re.I)
 v=re.sub(r'\s+',' ',v).strip()
 return v, v!=orig
def main():
 data=json.loads((DATA/'validated_questions.json').read_text(encoding='utf8')); qs=data['questions']; changes=[]; count=Counter(); old_text={}
 for q in qs:
  old_text[q['question_id']]=q.get('explanation','')
  for field in ['question']+FIELDS:
   v,markup=clean(q.get(field,''))
   if markup: q[field]=v; count['markup_removed']+=1
  for field in FIELDS:
   val=str(q.get(field,'') or '')
   if any(x in val.lower() for x in PLACEHOLDERS): q[field]=''; count['boilerplate_removed']+=1; changes.append((q['question_id'],field,val))
  # Remove generic QA-only filler fields; these are not technical teaching content.
  for field in ['review_flag']:
   val=str(q.get(field,'') or '')
   if val and any(x in val.lower() for x in ['rule-based syllabus mapping','consult the cited syllabus','expert review required']): q[field]=''; count['internal_filler_removed']+=1
  if not (q.get('explanation') or q.get('simple_explanation') or q.get('technical_reasoning')): q['content_review_required']=True
 # Specific ambiguous source item: do not present its key as verified.
 target=next((q for q in qs if q['question_id']=='SRC00001'),None)
 if target:
  target['content_review_required']=True; target['answer_validation']='FLAG: ambiguous wording: “Principle of Measurement” is not a sufficiently defined surveying term; answer D is not established by the stem.'
  target['review_flag']='Ambiguous source wording; expert review required.'
  target['correct_index']=None; target['answer_letter']=''; target['correct_answer']=''; count['answers_flagged']+=1
 (DATA/'validated_questions.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
 # synchronize all derived question-data JSON while retaining site schema
 for path in [SITE/'questions.json',PROJECT/'04_Website'/'dist'/'data'/'questions.json']:
  if not path.exists(): continue
  arr=json.loads(path.read_text(encoding='utf8')); qm={q['question_id']:q for q in qs}
  for item in arr:
   q=qm.get(item.get('id'))
   if not q: continue
   item['question']=q['question']; item['correctIndex']=q.get('correct_index'); item['correctAnswer']=q.get('correct_answer') or None
   item['simpleExplanation']=q.get('simple_explanation') or ''; item['technicalExplanation']=q.get('technical_reasoning') or q.get('explanation') or ''
   item['otherOptionsExplanation']=q.get('other_options_note') or ''; item['formula']=q.get('formula') or ''; item['memoryTrick']=q.get('memory_trick') or ''; item['examTip']=q.get('exam_tip') or ''; item['sourceExplanation']=q.get('explanation') or ''
   item['answerAvailable']=q.get('correct_index') in range(4); item['explanationAvailable']=bool(item['simpleExplanation'] or item['technicalExplanation']); item['reviewFlag']=q.get('review_flag') or ''
  path.write_text(json.dumps(arr,ensure_ascii=False,separators=(',',':')),encoding='utf8')
 # Workbook update while preserving all existing tabs/data.
 backup=BOOK.with_name(BOOK.stem+'_pre_content_cleanup_backup.xlsx')
 if not backup.exists(): shutil.copy2(BOOK,backup)
 wb=load_workbook(BOOK); qmap={q['question_id']:q for q in qs}
 for ws in wb.worksheets:
  for row in ws.iter_rows():
   for cell in row:
    if not isinstance(cell.value,str): continue
    val,changed=clean(cell.value)
    if changed: cell.value=val; count['workbook_markup_cleaned']+=1
    if ws.title=='Detailed_Explanations' and row[0].row>1:
     q=qmap.get(str(ws.cell(row[0].row,1).value))
     if q:
      mapping={5:'simple_explanation',6:'technical_reasoning',7:'formula',8:'memory_trick',9:'exam_tip',10:'other_options_note'}
      for col,field in mapping.items(): ws.cell(row[0].row,col,q.get(field) or None)
      ws.cell(row[0].row,12,q.get('answer_validation',''))
 if 'Content_Quality_Audit' in wb.sheetnames: del wb['Content_Quality_Audit']
 ws=wb.create_sheet('Content_Quality_Audit'); ws.append(['Question ID','Original explanation','Corrected explanation','Answer verification status','Correction status','Review requirement'])
 for q in qs:
  orig=old_text.get(q['question_id'],''); new=q.get('explanation') or q.get('technical_reasoning') or q.get('simple_explanation') or ''
  status='Flagged / not verified' if str(q.get('answer_validation','')).startswith('FLAG:') else ('Structurally valid; source key not independently verified' if 'not independently verified' in str(q.get('answer_validation','')).lower() or 'source key preserved' in str(q.get('answer_validation','')).lower() else 'Existing validation record')
  if orig!=new or q.get('content_review_required'): ws.append([q['question_id'],orig,new,status,'Boilerplate removed' if not new and orig else ('Reviewed / retained' if orig==new else 'Cleaned'), 'Yes' if q.get('content_review_required') else 'No'])
 ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions; wb.save(BOOK);wb.close()
 report={'recordsAudited':len(qs),'boilerplateFieldsRemoved':count['boilerplate_removed'],'internalFillerRemoved':count['internal_filler_removed'],'markupOccurrencesCleaned':count['markup_removed']+count['workbook_markup_cleaned'],'answersFlagged':count['answers_flagged'],'recordsNeedingExplanationReview':sum(bool(q.get('content_review_required')) for q in qs),'correctionRows':ws.max_row-1,'notes':'Existing substantive explanation text was retained; this pass removes placeholder text and flags unresolved items. It does not assert expert verification of source answer keys.'}
 (PROJECT/'03_Processing_Reports'/'Content_Quality_Audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 print(json.dumps(report))
 if target: print('SRC00001 flagged:',target['answer_validation'])
 if changes: print('Removed field examples:',changes[:3])
if __name__=='__main__': main()
