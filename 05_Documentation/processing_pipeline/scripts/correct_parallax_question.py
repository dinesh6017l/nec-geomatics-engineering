from pathlib import Path
import json, shutil
from openpyxl import load_workbook

PROJECT=Path(__file__).resolve().parents[3]
PIPE=PROJECT/'05_Documentation'/'processing_pipeline'
TARGET='SRC01700'
LATEX=r'\begin{aligned}\Delta h_{BA}&=\frac{(H-h_A)\,\Delta p}{p_A+\Delta p}\\[4pt]&=\frac{(1500-200)\times1.5}{90.0+1.5}\\[4pt]&=\frac{1950}{91.5}=21.311\ldots\ \mathrm{m}\approx21.3\ \mathrm{m}\end{aligned}'
EXPLANATION=('H is the flying height above datum (m); h_A is the known elevation of reference point A (m), so H−h_A is the flying height above A. '
 'p_A is the absolute parallax of A (mm), and Δp is the measured parallax difference p_B−p_A (mm). '
 'Under the standard vertical-photo parallax relationship, with the stated equal-flying-height and appropriate measurement assumptions, greater parallax corresponds to a higher point. Since p_B>p_A, B is above A. The computed height difference rounds to 21.3 m.')
def read(path): return json.loads(path.read_text(encoding='utf-8'))
def save(path,obj): path.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
 src=PIPE/'data'/'validated_questions.json'; data=read(src); q=next(q for q in data['questions'] if q['question_id']==TARGET)
 if q['correct_index']!=3: raise RuntimeError(f'Unexpected key for {TARGET}: {q["correct_index"]}')
 q['correct_index']=3;q['answer_letter']='D';q['correct_answer']='21.3 m';q['simple_explanation']='';q['technical_reasoning']=EXPLANATION;q['explanation']=EXPLANATION;q['formula']=LATEX
 q['other_options_note']='';q['memory_trick']='';q['exam_tip']='Greater absolute parallax indicates a point closer to the camera and therefore higher elevation under the stated vertical-photo geometry.'
 q['answer_validation']='Independently recalculated: 1950/91.5 = 21.311... m, rounds to 21.3 m (Option D).'
 q['content_review_required']=False
 save(src,data)
 other=PROJECT/'02_Processed_Workbook'/'data'/'validated_questions.json';save(other,data)
 qmap={x['question_id']:x for x in data['questions']}
 for path in [PROJECT/'04_Website'/'public'/'data'/'questions.json',PROJECT/'04_Website'/'dist'/'data'/'questions.json']:
  if not path.exists():continue
  arr=read(path)
  for item in arr:
   if item.get('id')==TARGET:
    item.update(correctIndex=3,correctAnswer='21.3 m',simpleExplanation='',technicalExplanation=EXPLANATION,sourceExplanation=EXPLANATION,formula=LATEX,otherOptionsExplanation='',memoryTrick='',examTip=q['exam_tip'],answerAvailable=True,explanationAvailable=True,validationStatus=q['answer_validation'],reviewFlag='')
  save(path,arr)
 for path in [PROJECT/'04_Website'/'public'/'data'/'mock-set-details.json',PROJECT/'04_Website'/'dist'/'data'/'mock-set-details.json']:
  if not path.exists():continue
  d=read(path)
  for s in d.get('sets',[]):
   for item in s.get('questions',[]):
    if item.get('questionId')==TARGET:item.update(correctAnswer='D',explanation=EXPLANATION,formula=LATEX,examTip=q['exam_tip'])
  save(path,d)
 book=PROJECT/'02_Processed_Workbook'/'NEC_Geomatics_Engineering_Complete_Question_Bank.xlsx';backup=book.with_name(book.stem+'_pre_parallax_correction_backup.xlsx')
 if not backup.exists():shutil.copy2(book,backup)
 wb=load_workbook(book)
 if 'Detailed_Explanations' in wb.sheetnames:
  ws=wb['Detailed_Explanations']
  for row in range(2,ws.max_row+1):
   if ws.cell(row,1).value==TARGET:
    ws.cell(row,3,'D');ws.cell(row,4,'21.3 m');ws.cell(row,5,None);ws.cell(row,6,EXPLANATION);ws.cell(row,7,LATEX);ws.cell(row,8,None);ws.cell(row,9,q['exam_tip']);ws.cell(row,10,None);ws.cell(row,12,q['answer_validation']);break
 if 'Full_Mock_Tests' in wb.sheetnames:
  ws=wb['Full_Mock_Tests']
  for row in range(2,ws.max_row+1):
   if ws.cell(row,2).value==TARGET:
    # Workbook mock schema: Set ID, Question ID, Question #, Chapter, Subtopic, Question, A-D, Difficulty, Source.
    ws.cell(row,12,'Collected original; independently recalculated Option D')
 if 'Correction_Log' in wb.sheetnames:
  ws=wb['Correction_Log'];ws.append(['Answer verification',TARGET,q.get('source_row'),q.get('source'),q['question'],'Verified independently: 1950 / 91.5 = 21.311... m; confirmed Option D (21.3 m). Explanation and formula corrected.','Corrected / verified'])
 wb.save(book);wb.close()
 print(f'{TARGET}: answer D, 21.3 m, verified and synchronized.')
if __name__=='__main__':main()
