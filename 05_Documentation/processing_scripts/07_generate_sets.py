from pathlib import Path
from collections import Counter,defaultdict
import json,random,re
ROOT=Path(__file__).resolve().parents[1]
IN=ROOT/'data'/'validated_questions.json'; SYL=ROOT/'data'/'official_syllabus.json'; DUP=ROOT/'data'/'duplicates.json'; OUT=ROOT/'data'/'sets.json'
CONFIG=json.loads((ROOT/'config.json').read_text(encoding='utf-8'))
PRACTICE_CHUNK_SIZE=CONFIG['practice_chunk_size']
MOCK_COUNT=CONFIG['full_mock_count']
SEED=CONFIG['random_seed']
WEIGHTS=CONFIG['allocation_weights']
NUM_WORDS=['calculation','calculate','equation','formula','correction','adjustment','computation','distance','area','volume','scale','coordinate','error','rate','curve','measurement','model','transformation','estimation']

def valid(q):return len(q.get('options',[]))==4 and q.get('correct_index') in range(4) and not str(q.get('answer_validation','')).startswith('FLAG:')
def numeric(q):
    t=q['question'].lower()
    if q.get('question_type')=='Numerical calculation':return True
    if re.search(r'\b(calculate|compute|determine|find|how many|how much|what is the value|amounts to|present worth|break-even|depreciation per year|total float|pert expected|cost slope)\b',t):return True
    return bool(re.search(r'\d',t) and q.get('question_type')=='Formula-based')
def estimate_difficulty(q):
    if q.get('generated'):return q.get('difficulty','Moderate')
    t=q['question'].lower();count=len(re.findall(r'\d+(?:\.\d+)?',t));kind=q.get('question_type')
    advanced=['least squares','kriging','coordinate transformation','error propagation','spherical harmonics','normal equations','ambiguity resolution','semivariogram','datum transformation','double difference','adjustment of observation','intersection','resection','triangulation adjustment','trilateration adjustment','carrier phase combination','kalman filter','relief displacement','block adjustment','curvature and refraction','critical path','internal rate of return','net present value','transition curve','slope distance','standard deviation','gravity anomaly','ellipsoidal geometry']
    if any(w in t for w in advanced) or (numeric(q) and count>=3) or len(t)>240:return 'Difficult'
    if numeric(q) or kind in ('Formula-based','Application of technical knowledge','Surveying procedure','Technical principle') or len(t)>120:return 'Moderate'
    if len(t)>80:return 'Moderate'
    return 'Easy'
def sortkey(q):return (q.get('chapter_number') or 99,q.get('subtopic_number') or '99.99',q['question_id'])
def normq(q):return re.sub(r'[^a-z0-9]+',' ',q['question'].lower()).strip()
def main():
    bank=json.loads(IN.read_text(encoding='utf-8'))['questions']; syllabus=json.loads(SYL.read_text(encoding='utf-8'))['subtopics']; dup=json.loads(DUP.read_text(encoding='utf-8'))
    bynum={x['subtopic_number']:x for x in syllabus}; byid={q['question_id']:q for q in bank}
    classified=[q for q in bank if q.get('subtopic_number')]; originals=[q for q in classified if not q.get('generated')]
    # Exact-duplicate records stay in the archive and categorized bank, but one canonical copy is eligible for mock tests.
    exact_excluded=set()
    for g in dup['duplicate_groups']:
        if g['kind']=='Exact duplicate':exact_excluded.update(g['question_ids'][1:])
    eligible=[q for q in classified if valid(q) and q['question_id'] not in exact_excluded]
    eligible_by_sub=defaultdict(list)
    for q in eligible:eligible_by_sub[q['subtopic_number']].append(q)
    for rows in eligible_by_sub.values():rows.sort(key=sortkey)
    sample_counts=Counter(q['subtopic_number'] for q in originals if q.get('source')=='NEC' and q.get('subtopic_number'))
    counts=Counter(q['subtopic_number'] for q in originals if q.get('subtopic_number'))
    def minmax(vals):
        lo=min(vals.values()) if vals else 0; hi=max(vals.values()) if vals else 1
        return {k:(0 if hi==lo else (v-lo)/(hi-lo)) for k,v in vals.items()}
    raw={}
    for s in syllabus:
        desc=s.get('official_pdf_excerpt','').lower()
        breadth=len(desc)
        depth=sum(desc.count(w) for w in ['types','methods','components','principles','models','adjustment','applications','errors','standards','techniques','process','design','correction'])
        numerical=sum(desc.count(w) for w in NUM_WORDS)
        raw[s['subtopic_number']]={'breadth':breadth,'technical_depth':depth,'numerical_importance':numerical,'nec_sample_representation':sample_counts[s['subtopic_number']],'coverage_gap':1/(1+min(counts[s['subtopic_number']],20))}
    normalized={k:minmax({s['subtopic_number']:raw[s['subtopic_number']][k] for s in syllabus}) for k in WEIGHTS}
    matrix=[]
    for s in syllabus:
        sub=s['subtopic_number']; comp={k:round(normalized[k][sub],4) for k in WEIGHTS}; score=sum(WEIGHTS[k]*comp[k] for k in WEIGHTS)
        matrix.append({'subtopic_number':sub,'official_code':s['official_code'],'chapter_number':s['chapter_number'],'subtopic_title':s['subtopic_title'],'raw_indicators':raw[sub],'normalized_indicators':comp,'weight_score':round(score,6),'allocation_basis':f'Weighted breadth, technical depth, computational relevance, NEC-sample representation, and inverse source-bank coverage using weights {WEIGHTS}; source volume is not used as a positive allocation target.'})
    matrixby={m['subtopic_number']:m for m in matrix}
    # Base of one question per subtopic in each of three tests. Allocate the remaining 4/chapter/test slots by weighted fair priority,
    # rotating tie-breaks across tests and respecting distinct-question capacity.
    allocation={f'MOCK-{i:03d}':{s['subtopic_number']:1 for s in syllabus} for i in range(1,MOCK_COUNT+1)}
    allocation_notes=[]
    for ch in range(1,11):
        topics=[s['subtopic_number'] for s in syllabus if s['chapter_number']==ch]
        total_extra=defaultdict(int)
        for testno in range(MOCK_COUNT):
            used_this=set()
            for _ in range(4):
                candidates=[]
                for pos,sub in enumerate(topics):
                    capacity=len(eligible_by_sub.get(sub,[]))-MOCK_COUNT
                    if sub in used_this or total_extra[sub]>=max(0,capacity):continue
                    priority=matrixby[sub]['weight_score']/(1+total_extra[sub])
                    # Small deterministic rotation only resolves close ties; it cannot outweigh a material score difference.
                    priority += 0.0005*((pos-testno)%len(topics))
                    candidates.append((priority,sub))
                if not candidates:break
                sub=max(candidates)[1]; allocation[f'MOCK-{testno+1:03d}'][sub]+=1;total_extra[sub]+=1;used_this.add(sub)
            allocation_notes.append({'chapter_number':ch,'test_number':testno+1,'extra_allocations':{s:allocation[f'MOCK-{testno+1:03d}'][s]-1 for s in topics if allocation[f'MOCK-{testno+1:03d}'][s]>1}})
    # Select independent question IDs, preferring collected questions over generated questions, maintaining a modest numerical target.
    used_global=set(); mocks=[]; test_question_details={}
    for testno in range(1,MOCK_COUNT+1):
        setid=f'MOCK-{testno:03d}'; selected=[]; counts_set=Counter();diff_set=Counter();type_set=Counter();source_set=Counter();numeric_total=0
        slots=[]
        for ch in range(1,11):
            for s in syllabus:
                if s['chapter_number']==ch:slots.extend([s['subtopic_number']]*allocation[setid][s['subtopic_number']])
        # interleave allocation slots by chapter/subtopic before selecting; final order is shuffled for exam presentation.
        for sub in slots:
            candidates=[q for q in eligible_by_sub.get(sub,[]) if q['question_id'] not in used_global]
            if not candidates:raise RuntimeError(f'No unused valid item available for {setid} {sub}; add/review questions before exporting.')
            want_num=numeric_total<18
            def candidate_score(q):
                source=q.get('source','')
                score={'Nec Third':1.4,'NEC-SECOND':1.1,'NEC':0.8}.get(source,0.2)
                if q.get('generated'):score=0.2
                if bool(numeric(q))==want_num:score+=2.0
                diff=estimate_difficulty(q)
                target={'Easy':35,'Moderate':50,'Difficult':15}
                if diff_set[diff]<target[diff]:score+=4.0
                if q.get('explanation'):score+=0.25
                if q.get('classification_confidence')=='high':score+=0.15
                # deterministic tie-breaker, ensuring different examples across papers
                tie=sum((i+1)*ord(c) for i,c in enumerate(q['question_id']))%100000
                score-=tie/1000000
                return score
            q=max(candidates,key=candidate_score);selected.append(q);used_global.add(q['question_id'])
            n=numeric(q);numeric_total+=int(n);d=estimate_difficulty(q);diff_set[d]+=1
            type_set['Numerical' if n else ('Formula-based' if q.get('question_type')=='Formula-based' else 'Conceptual / factual / application')]+=1
            source_set['Generated' if q.get('generated') else q.get('source','Original')]+=1
        rng=random.Random(SEED+testno);rng.shuffle(selected)
        ids=[q['question_id'] for q in selected]
        chapter_counts=Counter(q['chapter_number'] for q in selected); sub_counts=Counter(q['subtopic_number'] for q in selected)
        mock={'set_number':setid,'set_type':'Full NEC-style mock test','questions':ids,'total_questions':len(ids),'marks':len(ids),'marks_per_question':1,'chapter_counts':dict(chapter_counts),'subtopic_counts':dict(sub_counts),'source_distribution':dict(source_set),'difficulty_distribution':dict(diff_set),'numerical_conceptual_distribution':dict(type_set),'numerical_count':numeric_total,'allocation':allocation[setid]}
        mocks.append(mock);test_question_details[setid]=selected
    # Variable-size topic and chapter sets retain all valid classified material without arbitrary truncation.
    chapter_sets=[]
    for ch in range(1,11):
        rows=sorted([q for q in classified if q['chapter_number']==ch],key=sortkey)
        chapter_sets.append({'set_number':f'CH{ch:02d}-ALL','set_type':'Chapter-wise practice','chapter_number':ch,'questions':[q['question_id'] for q in rows]})
    subtopic_sets=[]
    for s in syllabus:
        rows=sorted([q for q in classified if q.get('subtopic_number')==s['subtopic_number']],key=sortkey)
        subtopic_sets.append({'set_number':f'TOP-{s["official_code"]}','set_type':'Subtopic-wise practice','chapter_number':s['chapter_number'],'subtopic_number':s['subtopic_number'],'questions':[q['question_id'] for q in rows]})
    numerical=[q for q in classified if numeric(q)]
    numerical_sets=[]
    for ch in [1,2,3,5,8,9,10]:
        rows=sorted([q for q in numerical if q['chapter_number']==ch],key=sortkey)
        for start in range(0,len(rows),PRACTICE_CHUNK_SIZE):
            seq=1+start//PRACTICE_CHUNK_SIZE
            numerical_sets.append({'set_number':f'NUM{ch:02d}-{seq:03d}','set_type':'Numerical practice','chapter_number':ch,'questions':[q['question_id'] for q in rows[start:start+PRACTICE_CHUNK_SIZE]]})
    weak=[]
    for s in syllabus:
        source_count=counts[s['subtopic_number']]
        if source_count<10:
            rows=sorted([q for q in classified if q.get('subtopic_number')==s['subtopic_number']],key=sortkey)
            weak.append({'set_number':f'WEAK-{s["official_code"]}','set_type':'Weak-area practice','chapter_number':s['chapter_number'],'subtopic_number':s['subtopic_number'],'collected_count':source_count,'questions':[q['question_id'] for q in rows]})
    coverage=[]
    for s in syllabus:
        qs=[q for q in classified if q.get('subtopic_number')==s['subtopic_number']]
        original=sum(not q.get('generated') for q in qs);gen=sum(bool(q.get('generated')) for q in qs)
        coverage.append({**s,'total_questions':len(qs),'original_questions':original,'generated_questions':gen,'coverage_status':'Adequate collected bank' if original>=10 else ('Limited collected bank' if original else ('Generated item only' if gen else 'No mapped question'))})
    audit=[]
    for mock in mocks:
        qs=[byid[i] for i in mock['questions']]
        for ch in range(1,11):
            chapter=[q for q in qs if q['chapter_number']==ch]
            for s in syllabus:
                if s['chapter_number']!=ch:continue
                audit.append({'set_number':mock['set_number'],'chapter_number':ch,'chapter_title':s['chapter_title'],'subtopic_number':s['subtopic_number'],'official_code':s['official_code'],'subtopic_question_count':mock['subtopic_counts'].get(s['subtopic_number'],0),'chapter_question_count':len(chapter),'test_question_count':len(qs),'source_distribution':dict(Counter('Generated' if q.get('generated') else q.get('source','') for q in chapter)),'difficulty_distribution':dict(Counter(estimate_difficulty(q) for q in chapter)),'numerical_count':sum(numeric(q) for q in chapter),'non_numerical_count':sum(not numeric(q) for q in chapter),'chapter_check':'PASS' if len(chapter)==10 else 'FAIL','subtopic_check':'PASS' if mock['subtopic_counts'].get(s['subtopic_number'],0)>=1 else 'FAIL','mapped_code_check':'PASS' if all(q.get('official_code') for q in chapter) else 'FAIL','allocation_weight':matrixby[s['subtopic_number']]['weight_score'],'allocation_components':matrixby[s['subtopic_number']]['normalized_indicators'],'raw_allocation_indicators':matrixby[s['subtopic_number']]['raw_indicators'],'unique_question_count':len(set(mock['questions'])),'unique_question_check':'PASS' if len(set(mock['questions']))==100 else 'FAIL','all_subtopics_check':'PASS' if all(mock['subtopic_counts'].get(x['subtopic_number'],0)>=1 for x in syllabus) else 'FAIL'})
    # Assertions prevent exporting invalid mock tests.
    for m in mocks:
        qs=[byid[i] for i in m['questions']]
        assert len(qs)==100 and len(set(m['questions']))==100, f'{m["set_number"]} is not exactly 100 unique questions'
        assert all(m['chapter_counts'].get(ch,0)==10 for ch in range(1,11)), f'{m["set_number"]} chapter quota failed'
        assert all(m['subtopic_counts'].get(s['subtopic_number'],0)>=1 for s in syllabus), f'{m["set_number"]} subtopic coverage failed'
        assert all(q.get('official_code') for q in qs), f'{m["set_number"]} includes unmapped question'
    out={'questions_per_set':PRACTICE_CHUNK_SIZE,'mock_count':MOCK_COUNT,'allocation_weights':WEIGHTS,'distribution_matrix':matrix,'allocation_notes':allocation_notes,'chapter_wise_sets':chapter_sets,'subtopic_wise_sets':subtopic_sets,'full_mock_tests':mocks,'set_distribution_audit':audit,'numerical_sets':numerical_sets,'weak_area_sets':weak,'coverage':coverage,'classified_question_count':len(classified),'eligible_mock_question_count':len(eligible),'unclassified_question_ids':[q['question_id'] for q in bank if not q.get('subtopic_number')],'pattern_verification':{'pattern':'100 MCQs × 1 mark; 10 per chapter; at least one from each of six subtopics per chapter','status':'Applied as the reported revised NEC structure. Official NEC 2025 model-question PDFs confirm 100×1 format; the 10-per-chapter allocation is documented by contemporaneous exam guidance, while no newer official notice located in this check changed it. Candidates should recheck the session-specific notice.','official_sources':[{'title':'NEC official General Registration Exam Guidelines','url':'https://nec.gov.np/page/general-registration-exam-guidelines'},{'title':'NEC official 2025 registration model question PDF (example 100×1 = 100)','url':'https://nec.gov.np/uploads/Model%20Question%20Registration/1763714760394_Model%20question%20of%20Civil%20Engineerin.pdf'},{'title':'NEC official notices page','url':'https://www.nec.gov.np/notices'}],'secondary_distribution_reference':'https://edusanjal.com/exam/nepal-engineering-council-registration-examination/','checked_date':'2026-12-30'}}
    OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'Created {len(mocks)} full mocks (all 100 items, 10/chapter, all 60 subtopics), {len(chapter_sets)} chapter sets, {len(subtopic_sets)} subtopic sets, {len(numerical_sets)} numerical sets, {len(weak)} weak-area sets')
    for m in mocks:print(m['set_number'],m['difficulty_distribution'],m['numerical_count'],m['source_distribution'])
if __name__=='__main__':main()
