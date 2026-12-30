from pathlib import Path
from collections import Counter
import json,re
from openpyxl import load_workbook
SCRIPT_ROOT=Path(__file__).resolve().parents[1]
PROJECT=next((parent for parent in (SCRIPT_ROOT,*SCRIPT_ROOT.parents) if (parent/'04_Website').is_dir() and (parent/'02_Processed_Workbook').is_dir()),None)
if PROJECT is None and (SCRIPT_ROOT/'NEC_Geomatics_Engineering_Project').is_dir():PROJECT=SCRIPT_ROOT/'NEC_Geomatics_Engineering_Project'
if PROJECT is None:raise RuntimeError('Could not locate NEC_Geomatics_Engineering_Project/04_Website.')
if (SCRIPT_ROOT/'data'/'validated_questions.json').exists():
    SOURCE_ROOT=SCRIPT_ROOT
    DATA_ROOT=SCRIPT_ROOT/'data'
    WORKBOOK=SCRIPT_ROOT/'NEC_Geomatics_Engineering_Complete_Question_Bank.xlsx'
else:
    SOURCE_ROOT=PROJECT/'02_Processed_Workbook'
    DATA_ROOT=SOURCE_ROOT/'data'
    WORKBOOK=SOURCE_ROOT/'NEC_Geomatics_Engineering_Complete_Question_Bank.xlsx'
WEBSITE=PROJECT/'04_Website'
PUBLIC=WEBSITE/'public'/'data'

def numeric(q):
    t=q['question'].lower()
    if q.get('question_type')=='Numerical calculation':return True
    if re.search(r'\b(calculate|compute|determine|find|how many|how much|what is the value|amounts to|present worth|break-even|depreciation per year|total float|pert expected|cost slope)\b',t):return True
    return bool(re.search(r'\d',t) and q.get('question_type')=='Formula-based')
def type_label(q):
    t=q['question'].lower(); current=q.get('question_type')
    allowed={'Conceptual','Definition','Technical principle','Instrumentation','Surveying procedure','Formula-based','Numerical calculation','Standards and specifications','Technical comparison','Application of technical knowledge'}
    if current in allowed:return current
    if re.search(r'\b(define|definition|means|refers to|is called|is known as)\b',t):return 'Definition'
    if re.search(r'\b(instrument|receiver|sensor|theodolite|gravimeter|echo sounder|staff|tape|compass|scanner|antenna|accelerometer|gyroscope)\b',t):return 'Instrumentation'
    if re.search(r'\b(standard|specification|act|regulation|iso\s*\d|ogc|epsg)\b',t):return 'Standards and specifications'
    if re.search(r'\b(procedure|sequence|steps|method|surveying|setting out|field work|fieldwork)\b',t):return 'Surveying procedure'
    if re.search(r'\b(difference|compared with|whereas|versus|distinguish|unlike)\b',t):return 'Technical comparison'
    if re.search(r'\b(principle|relationship|theory|law|model|equation)\b',t):return 'Technical principle'
    return 'Conceptual'
def difficulty(q):
    if q.get('difficulty')=='Advanced':return 'Advanced'
    if q.get('difficulty')=='Difficult':
        if numeric(q) or any(t in q['question'].lower() for t in ['least squares','kriging','coordinate transformation','error propagation','spherical harmonics','double difference','kalman','datum transformation','critical path','net present value']):return 'Advanced'
        return 'Difficult'
    return q.get('difficulty') if q.get('difficulty') in ('Easy','Moderate') else 'Moderate'
def write_json(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')),encoding='utf-8')

def main():
    questions=json.loads((DATA_ROOT/'validated_questions.json').read_text(encoding='utf-8'))['questions']
    syllabus_data=json.loads((DATA_ROOT/'official_syllabus.json').read_text(encoding='utf-8'))
    setdata=json.loads((DATA_ROOT/'sets.json').read_text(encoding='utf-8'))
    mapped={s['subtopic_number']:s for s in setdata['coverage']}
    out_questions=[]
    for q in questions:
        idx=q.get('correct_index'); options=q.get('options',[]); answer_ok=isinstance(idx,int) and 0<=idx<len(options) and len(options)==4
        s=mapped.get(q.get('subtopic_number'),{})
        out_questions.append({'id':q['question_id'],'sourceRow':q.get('source_row'),'question':q.get('question',''),'options':options,'correctIndex':idx if answer_ok else None,'correctAnswer':q.get('correct_answer') if answer_ok else None,'simpleExplanation':q.get('simple_explanation',''),'technicalExplanation':q.get('technical_reasoning',''),'otherOptionsExplanation':q.get('other_options_note',''),'formula':q.get('formula',''),'memoryTrick':q.get('memory_trick',''),'examTip':q.get('exam_tip',''),'chapterNumber':q.get('chapter_number'),'chapterTitle':q.get('chapter_title'),'chapterCode':q.get('chapter_code'),'subtopicNumber':q.get('subtopic_number'),'subtopicTitle':q.get('subtopic_title'),'officialCode':q.get('official_code'),'questionType':type_label(q),'difficulty':difficulty(q),'source':q.get('source',''),'sourceLabel':'AI-generated / syllabus-derived' if q.get('generated') else f'Collected original — {q.get("source","")}', 'generated':bool(q.get('generated')),'recovered':bool(q.get('recovered')),'isNumerical':numeric(q),'answerAvailable':answer_ok,'explanationAvailable':bool(q.get('simple_explanation') or q.get('explanation')),'mappingConfidence':q.get('classification_confidence','low'),'mappingStatus':'mapped' if q.get('subtopic_number') else 'needs-review','validationStatus':q.get('answer_validation',''),'reviewFlag':q.get('review_flag') or ('' if q.get('subtopic_number') else 'Unclassified: expert syllabus mapping required.'),'sourceExplanation':q.get('explanation','')} )
    write_json(PUBLIC/'questions.json',out_questions)
    # Build exactly the official 10-chapter / 60-subtopic hierarchy from the extracted source PDF.
    chapters=[]
    for chapter_number in range(1,11):
        rows=[s for s in syllabus_data['subtopics'] if s['chapter_number']==chapter_number]
        if not rows:continue
        chapters.append({'number':chapter_number,'title':rows[0]['chapter_title'],'code':rows[0]['chapter_code'],'subtopics':[{'number':s['subtopic_number'],'title':s['subtopic_title'],'code':s['official_code'],'description':s.get('official_pdf_excerpt',''),'questionCount':mapped[s['subtopic_number']]['total_questions'],'collectedCount':mapped[s['subtopic_number']]['original_questions'],'generatedCount':mapped[s['subtopic_number']]['generated_questions'],'coverageStatus':mapped[s['subtopic_number']]['coverage_status']} for s in rows]})
    write_json(PUBLIC/'syllabus.json',{'sourcePdf':syllabus_data['source_pdf'],'pageCount':syllabus_data['page_count'],'chapters':chapters})
    mocks=[{'id':m['set_number'],'name':f'NEC Mock Examination {int(m["set_number"][-3:])}','questionIds':m['questions'],'questionCount':m['total_questions'],'totalMarks':m['marks'],'marksPerQuestion':m['marks_per_question'],'chapterCounts':m['chapter_counts'],'subtopicCounts':m['subtopic_counts'],'difficultyDistribution':m['difficulty_distribution'],'numericalCount':m['numerical_count'],'sourceDistribution':m['source_distribution']} for m in setdata['full_mock_tests']]
    write_json(PUBLIC/'mock-tests.json',mocks)
    pattern=setdata['pattern_verification']
    write_json(PUBLIC/'exam-config.json',{'questionsPerMock':100,'totalMarks':100,'marksPerQuestion':1,'durationMinutes':120,'durationProvisional':True,'negativeMarking':0,'patternStatus':pattern['status'],'patternSources':pattern['official_sources'],'chapterDistribution':{str(ch):10 for ch in range(1,11)},'subtopicsPerChapter':6,'defaultMockIds':[m['id'] for m in mocks]})
    wb=load_workbook(WORKBOOK,read_only=True,data_only=True)
    revws=wb['Quick_Revision_CheatSheet']; revision=[]
    for row in revws.iter_rows(min_row=2,values_only=True):
        if not row or not row[0]:continue
        revision.append({'area':str(row[0]),'concept':str(row[1] or ''),'rule':str(row[2] or ''),'memoryTrick':str(row[3] or ''),'examTip':str(row[4] or ''),'source':str(row[5] or '')})
    wb.close()
    write_json(PUBLIC/'revision.json',revision)
    counts=Counter(q['source'] for q in out_questions)
    write_json(PUBLIC/'dataset-meta.json',{'questionCount':len(out_questions),'mappedQuestionCount':sum(q['mappingStatus']=='mapped' for q in out_questions),'reviewQuestionCount':sum(q['mappingStatus']!='mapped' for q in out_questions),'generatedQuestionCount':sum(q['generated'] for q in out_questions),'chapterCount':len(chapters),'subtopicCount':sum(len(c['subtopics']) for c in chapters),'mockCount':len(mocks),'sourceCounts':dict(counts),'generatedAt':'2026-12-30','dataOrigin':'Derived from the validated local Excel/PDF processing outputs; no external API.'})
    print(f'Exported {len(out_questions)} questions, {len(chapters)} chapters / 60 subtopics, {len(mocks)} mocks, {len(revision)} revision notes to {PUBLIC}')
if __name__=='__main__':main()
