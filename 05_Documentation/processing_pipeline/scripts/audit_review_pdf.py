from pathlib import Path
from collections import Counter
from difflib import SequenceMatcher
import json,re
from pypdf import PdfReader

PROJECT=Path(__file__).resolve().parents[3]
PDF=PROJECT/'01_Original_Files'/'NEC_Geomatics_MCQ_Syllabus.pdf'
DATA=PROJECT/'05_Documentation'/'processing_pipeline'/'data'
MASTER=PROJECT/'02_Processed_Workbook'/'data'/'validated_questions.json'
OUT=DATA/'additional_review_questions.json'
def norm(s):return re.sub(r'[^a-z0-9]+',' ',s.casefold()).strip()
def clean(s):return re.sub(r'\s+',' ',s).strip()
def main():
    reader=PdfReader(str(PDF));pages=[p.extract_text() or '' for p in reader.pages];text='\n'.join(pages)
    syllabus=json.loads((DATA/'official_syllabus.json').read_text(encoding='utf-8'))['subtopics']
    heading_re=re.compile(r'(?m)^\s*(10|[1-9])\.([1-6])\s+([^\n]+)')
    headings=[]
    for m in heading_re.finditer(text):
        number=f'{m.group(1)}.{m.group(2)}';s=next((x for x in syllabus if x['subtopic_number']==number),None)
        if s:headings.append((m.start(),s))
    marks=list(re.finditer(r'(?m)^\s*(\d+)\.\s+',text))
    qs=[]
    for idx,m in enumerate(marks):
        end=marks[idx+1].start() if idx+1<len(marks) else len(text)
        block=text[m.start():end]
        am=re.search(r'(?im)^\s*Answer:\s*([a-d])\)\s*(.*?)\s*$',block)
        if not am:continue
        pre=block[:am.start()]; option=re.search(r'(?im)^\s*a\)\s*',pre)
        if not option:continue
        stem=clean(pre[:option.start()]); stem=re.sub(r'^\d+\.\s*','',stem); optbody=pre[option.start():]
        om=list(re.finditer(r'(?im)(?:^|\s)([a-d])\)\s*',optbody))
        options=[]
        for j,o in enumerate(om):
            valstart=o.end();valend=om[j+1].start() if j+1<len(om) else len(optbody)
            options.append(clean(optbody[valstart:valend]))
        # Remove trailing section/page furniture from final option.
        options=[re.sub(r'(?i)\s*\[.*?\]\s*$','',x).strip() for x in options]
        answer_index='abcd'.index(am.group(1).lower())
        explanation=clean(block[am.end():])
        explanation=re.sub(r'(?m)^.*?Geomatics Engineering \(AGeE\) MCQ practice \d+\s*','',explanation)
        explanation=re.sub(r'(?m)^\s*(?:Chapter\s+\d+[:.].*|\d+\.\d+\s+[^\n]+)\s*$','',explanation)
        explanation=clean(explanation)
        context=[h for h in headings if h[0]<=m.start()]
        sub=context[-1][1] if context else None
        tag='Model Q' if re.search(r'\[Model Q\d+\]',stem) else ('Exam topic' if '[Exam topic]' in stem else 'No tag')
        stem=re.sub(r'\s*\[(?:Model Q\d+|Exam topic)\]\s*',' ',stem).strip()
        qs.append({'question_id':f'REVIEW-{int(m.group(1)):04d}','source_file':PDF.name,'source_page':next((i+1 for i,p in enumerate(pages) if text.find(block)>=sum(len(x)+1 for x in pages[:i]) and text.find(block)<sum(len(x)+1 for x in pages[:i+1])),None),'source_question_number':int(m.group(1)),'source_tag':tag,'question':stem,'options':options,'raw_source_block':clean(block),'correct_index':answer_index,'source_answer':clean(am.group(0)),'source_explanation':explanation,'chapter_number':sub['chapter_number'] if sub else None,'chapter_title':sub['chapter_title'] if sub else None,'chapter_code':sub['chapter_code'] if sub else None,'subtopic_number':sub['subtopic_number'] if sub else None,'subtopic_title':sub['subtopic_title'] if sub else None,'official_code':sub['official_code'] if sub else None,'option_count':len(options),'structural_status':'PASS' if len(options)==4 and answer_index<4 else 'FLAG','answer_status':'Source key not independently verified','duplicate_status':'Pending exact/near-duplicate review'})
    master=json.loads(MASTER.read_text(encoding='utf-8'))['questions'];master_norm={norm(q.get('question','')):q['question_id'] for q in master}
    review_seen={};exact=[];near=[]
    bank_text={}
    for other in master:
        bank_text.setdefault(other.get('chapter_number'),[]).append((norm(other.get('question','')),other['question_id']))
    bank_text={ch:records for ch,records in bank_text.items()}
    for q in qs:
        key=norm(q['question'])
        if key in review_seen:
            q['duplicate_status']='Exact duplicate within review PDF';exact.append({'questionId':q['question_id'],'duplicateOf':review_seen[key]})
        elif key in master_norm:
            q['duplicate_status']='Exact duplicate of master-bank record';q['duplicate_of']=master_norm[key];exact.append({'questionId':q['question_id'],'duplicateOf':master_norm[key]})
        else:
            review_seen[key]=q['question_id']
            best=(0,None)
            words=set(key.split())
            candidates=[]
            for other,oid in bank_text.get(q.get('chapter_number'),[]):
                ow=set(other.split());union=words|ow
                score=len(words&ow)/len(union) if union else 0
                if score>=0.48:candidates.append((score,other,oid))
            for _,other,oid in sorted(candidates,reverse=True)[:8]:
                ratio=SequenceMatcher(None,key,other,autojunk=True).ratio()
                if ratio>best[0]:best=(ratio,oid)
            if best[0]>=0.92:
                q['duplicate_status']='Near-duplicate flagged for manual review';q['duplicate_of']=best[1];near.append({'questionId':q['question_id'],'candidate':best[1],'similarity':round(best[0],4)})
            else:q['duplicate_status']='No high-text-similarity match; concept review still required'
    within_near=[]
    for i,q in enumerate(qs):
        key=norm(q['question']);words=set(key.split())
        for other_q in qs[i+1:]:
            if q.get('chapter_number')!=other_q.get('chapter_number'):continue
            other=norm(other_q['question']);ow=set(other.split());union=words|ow
            if not union or len(words&ow)/len(union)<0.48:continue
            ratio=SequenceMatcher(None,key,other,autojunk=True).ratio()
            if ratio>=0.92:within_near.append({'questionId':q['question_id'],'candidate':other_q['question_id'],'similarity':round(ratio,4)})
    OUT.write_text(json.dumps({'source_file':PDF.name,'page_count':len(reader.pages),'questions_discovered':len(qs),'questions':qs},ensure_ascii=False,indent=2),encoding='utf-8')
    report={'file':PDF.name,'format':'PDF','pages':len(reader.pages),'questions_discovered':len(qs),'structurally_valid':sum(q['structural_status']=='PASS' for q in qs),'structural_flags':sum(q['structural_status']!='PASS' for q in qs),'structural_flag_ids':[q['question_id'] for q in qs if q['structural_status']!='PASS'],'source_tag_counts':dict(Counter(q['source_tag'] for q in qs)),'exact_duplicate_pairs':exact,'near_duplicate_pairs':near,'near_duplicate_pairs_within_review':within_near,'chapter_counts':dict(Counter(str(q['chapter_number']) for q in qs)),'subtopic_mapped':sum(bool(q['subtopic_number']) for q in qs),'answer_keys_independently_verified':0,'acceptance_status':'Parsed into a separate review collection; not admitted to verified master bank or new mock tests because keys and near-duplicates have not all been independently adjudicated.'}
    (PROJECT/'03_Processing_Reports'/'Additional_Review_Import_Report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ['exact_duplicate_pairs','near_duplicate_pairs']}))
if __name__=='__main__':main()
