from pathlib import Path
from collections import Counter, defaultdict
import json, random, re, shutil
from datetime import datetime
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[1]
DATA = ROOT / 'data'
WBPATH = PROJECT / '02_Processed_Workbook' / 'NEC_Geomatics_Engineering_Complete_Question_Bank.xlsx'
WEBSITE = PROJECT / '04_Website' / 'public' / 'data'
CONFIG = {'target_sets': 50, 'questions_per_set': 100, 'questions_per_chapter': 10,
          'subtopics_per_chapter': 6, 'seed': 20261230, 'duration_minutes': 120,
          'duration_status': 'Provisional; confirm against session notice',
          'chapter_bonus_slots': 4}

def read(name): return json.loads((DATA/name).read_text(encoding='utf-8'))
def main():
    bank=read('validated_questions.json')['questions']; syllabus=read('official_syllabus.json')['subtopics']; dups=read('duplicates.json')
    old=read('sets.json'); byid={q['question_id']:q for q in bank}
    exact=set()
    for g in dups.get('duplicate_groups',[]):
        if g.get('kind')=='Exact duplicate': exact.update(g['question_ids'][1:])
    eligible=[q for q in bank if q.get('subtopic_number') and len(q.get('options',[]))==4 and q.get('correct_index') in range(4) and not str(q.get('answer_validation','')).startswith('FLAG:') and q['question_id'] not in exact]
    groups=defaultdict(list)
    for q in eligible: groups[q['subtopic_number']].append(q)
    if any(len(groups[s['subtopic_number']])<1 for s in syllabus): raise RuntimeError('Some official subtopics have no eligible questions')
    freq=Counter(); sets=[]; audit=[]; reuse=defaultdict(list); rng=random.Random(CONFIG['seed'])
    # Existing three sets are retained as the first papers.
    for m in old['full_mock_tests'][:3]:
        ids=m['questions']; sets.append(m); freq.update(ids)
    for n in range(len(sets)+1, CONFIG['target_sets']+1):
        selected=[]; per_sub=Counter()
        for s in syllabus: per_sub[s['subtopic_number']]=1
        for ch in range(1,11):
            topics=[s['subtopic_number'] for s in syllabus if s['chapter_number']==ch]
            # Rotate the four extra chapter slots across topics and favor thin subtopic pools.
            for _ in range(4):
                sub=min(topics,key=lambda x:(per_sub[x], len(groups[x]), rng.random()))
                per_sub[sub]+=1
        for sub,count in per_sub.items():
            pool=groups[sub]
            ranked=sorted(pool,key=lambda q:(freq[q['question_id']], bool(q.get('generated')), rng.random()))
            for q in ranked[:count]: selected.append(q)
        if len({q['question_id'] for q in selected})!=100: raise RuntimeError(f'MOCK-{n:03d}: duplicate or short set')
        rng.shuffle(selected); ids=[q['question_id'] for q in selected]; freq.update(ids)
        sets.append({'set_number':f'MOCK-{n:03d}','set_type':'Full NEC-style mock test','questions':ids,'total_questions':100,'marks':100,'marks_per_question':1})
    for m in sets:
        qs=[byid[i] for i in m['questions']]; ch=Counter(q['chapter_number'] for q in qs); sub=Counter(q['subtopic_number'] for q in qs)
        dif=Counter(q.get('difficulty','Moderate') for q in qs); source=Counter('Generated' if q.get('generated') else q.get('source','Original') for q in qs)
        nums=sum(q.get('question_type')=='Numerical calculation' for q in qs)
        m.update(chapter_counts=dict(ch),subtopic_counts=dict(sub),difficulty_distribution=dict(dif),source_distribution=dict(source),numerical_count=nums)
        for i,qid in enumerate(m['questions'],1): reuse[qid].append(m['set_number'])
        for s in syllabus:
            audit.append({'setId':m['set_number'],'chapter':s['chapter_number'],'chapterCode':s['chapter_code'],'subtopic':s['subtopic_number'],'subtopicCode':s['official_code'],'count':sub[s['subtopic_number']],'chapterCount':ch[s['chapter_number']],'status':'PASS' if ch[s['chapter_number']]==10 and sub[s['subtopic_number']]>=1 else 'FAIL'})
    setsdata=old; setsdata['full_mock_tests']=sets; setsdata['mock_count']=len(sets); setsdata['eligible_mock_question_count']=len(eligible); setsdata['set_distribution_audit']=audit
    setsdata['pattern_verification']['duration_minutes']=CONFIG['duration_minutes']; setsdata['pattern_verification']['duration_status']=CONFIG['duration_status']
    (DATA/'sets.json').write_text(json.dumps(setsdata,ensure_ascii=False,indent=2),encoding='utf-8')
    rows=[]
    for qid, appearances in reuse.items():
        q=byid[qid]; rows.append({'questionId':qid,'appearances':len(appearances),'sets':appearances,'chapter':q.get('chapter_number'),'subtopic':q.get('subtopic_number'),'sourceType':'Generated' if q.get('generated') else q.get('source')})
    rows.sort(key=lambda x:x['questionId'])
    report={'targetSets':50,'completedSets':len(sets),'eligiblePool':len(eligible),'uniqueUsedQuestions':len(rows),'checksPassed':all(x['status']=='PASS' for x in audit),'sourceKeyCaveat':'Only 88 recognized numerical patterns were independently recalculated; most preserved source answer keys were not independently verified. These are structurally validated practice sets, not fully expert-verified examinations.'}
    (PROJECT/'03_Processing_Reports'/'Set_Quality_Report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    (PROJECT/'03_Processing_Reports'/'Question_Reuse_Statistics.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    (PROJECT/'03_Processing_Reports'/'Set_Distribution_Audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    # Preserve workbook and its original worksheets; replace/add dedicated mock data sheets.
    backup=WBPATH.with_name(WBPATH.stem+'_pre_expansion_backup.xlsx')
    if not backup.exists(): shutil.copy2(WBPATH,backup)
    wb=load_workbook(WBPATH)
    for name in ['Full_Mock_Tests','Answer_Key','Detailed_Explanations','Set_Distribution_Audit','Question_Reuse_Statistics','Set_Quality_Report','Mock_Set_Index','Generated_Questions','Unverified_Questions']:
        if name in wb.sheetnames: del wb[name]
    def sheet(name,headers,values):
        ws=wb.create_sheet(name);ws.append(headers)
        for row in values: ws.append(row)
        ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions
    full=[]; keys=[]; explanations=[]
    for m in sets:
        for i,qid in enumerate(m['questions'],1):
            q=byid[qid]; full.append([m['set_number'],qid,i,q['chapter_number'],q['subtopic_number'],q['question'],*q['options'],q.get('difficulty'), 'AI-generated / syllabus-derived' if q.get('generated') else 'Collected original'])
            keys.append([m['set_number'],i,qid,q.get('answer_letter') or 'ABCD'[q['correct_index']],q.get('correct_answer')])
            explanations.append([m['set_number'],i,qid,q.get('explanation') or q.get('technical_reasoning') or q.get('simple_explanation','')])
    sheet('Full_Mock_Tests',['Set ID','Question ID','Question #','Chapter','Subtopic','Question','A','B','C','D','Difficulty','Source'],full)
    sheet('Answer_Key',['Set ID','Question #','Question ID','Correct answer','Answer text'],keys)
    sheet('Detailed_Explanations',['Set ID','Question #','Question ID','Explanation'],explanations)
    sheet('Set_Distribution_Audit',['Set ID','Chapter','Chapter code','Subtopic','Subtopic code','Count','Chapter count','Status'],[[a[k] for k in ['setId','chapter','chapterCode','subtopic','subtopicCode','count','chapterCount','status']] for a in audit])
    sheet('Question_Reuse_Statistics',['Question ID','Appearances','Set IDs','Chapter','Subtopic','Source'],[[r['questionId'],r['appearances'],', '.join(r['sets']),r['chapter'],r['subtopic'],r['sourceType']] for r in rows])
    sheet('Set_Quality_Report',['Metric','Value'],[[k,v] for k,v in report.items()])
    sheet('Mock_Set_Index',['Set ID','Questions','Marks','Difficulty distribution','Numerical','Generated count'],[[m['set_number'],m['total_questions'],m['marks'],json.dumps(m['difficulty_distribution']),m['numerical_count'],m['source_distribution'].get('Generated',0)] for m in sets])
    sheet('Generated_Questions',['Question ID','Chapter','Subtopic','Question','Correct answer','Explanation'],[[q['question_id'],q.get('chapter_number'),q.get('subtopic_number'),q['question'],q.get('correct_answer'),q.get('explanation','')] for q in bank if q.get('generated')])
    sheet('Unverified_Questions',['Question ID','Validation note'],[[q['question_id'],q.get('answer_validation')] for q in bank if q.get('subtopic_number') and not q.get('answer_validation','').startswith('Independently recalculated')])
    wb.save(WBPATH); wb.close()
    mocks=[{'id':m['set_number'],'name':f'NEC Geomatics Mock Examination {m["set_number"][-3:]}','questionIds':m['questions'],'questionCount':100,'totalMarks':100,'marksPerQuestion':1,'chapterCounts':m['chapter_counts'],'subtopicCounts':m['subtopic_counts'],'difficultyDistribution':m['difficulty_distribution'],'numericalCount':m['numerical_count'],'sourceDistribution':m['source_distribution']} for m in sets]
    WEBSITE.mkdir(parents=True,exist_ok=True)
    (WEBSITE/'mock-tests.json').write_text(json.dumps(mocks,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    full_data={'sets':[{'setId':m['set_number'],'title':f'NEC Geomatics Engineering Mock Test {m["set_number"][-3:]}','totalQuestions':100,'totalMarks':100,'durationMinutes':120,'questions':[dict(questionId=qid,chapterCode=byid[qid].get('chapter_code'),subtopic=byid[qid].get('subtopic_title'),question=byid[qid]['question'],options=byid[qid]['options'],correctAnswer=byid[qid].get('answer_letter'),difficulty=byid[qid].get('difficulty'),sourceType='AI-generated / syllabus-derived' if byid[qid].get('generated') else 'Original',explanation=byid[qid].get('explanation') or byid[qid].get('technical_reasoning') or '') for qid in m['questions']]} for m in sets]}
    (WEBSITE/'mock-set-details.json').write_text(json.dumps(full_data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print(json.dumps(report))
if __name__=='__main__': main()
