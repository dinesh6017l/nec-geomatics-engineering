from pathlib import Path
from difflib import SequenceMatcher
from collections import defaultdict,Counter
import json,re
ROOT=Path(__file__).resolve().parents[1]
IN=ROOT/'data'/'classified_questions.json'; GEN=ROOT/'data'/'generated_questions.json'; OUT=ROOT/'data'/'duplicates.json'
STOP={'which','what','who','when','where','why','how','the','of','a','an','is','are','was','were','in','on','at','to','for','from','by','with','and','or','following','among','this','that','these','those','does','do','did','used','use','main','purpose','following','correct','best','most','often','called','known','one','which','following','can','be','it','its','their','they','as','into','about','there','then','than'}
def norm(s):
    s=s.lower().replace('&',' and '); s=re.sub(r'[^a-z0-9]+',' ',s); return ' '.join(s.split())
def significant(s):return [w for w in norm(s).split() if w not in STOP and len(w)>1]
def main():
    original=json.loads(IN.read_text(encoding='utf-8'))['questions']; generated=json.loads(GEN.read_text(encoding='utf-8'))['questions']; allq=original+generated
    exact=defaultdict(list)
    for q in allq:
        n=norm(q['question'])
        if n:exact[n].append(q['question_id'])
    groups=[]
    for n,ids in exact.items():
        if len(ids)>1:
            representative=next(q['question'] for q in allq if q['question_id']==ids[0])
            groups.append({'kind':'Exact duplicate','question_ids':ids,'representative_text':representative,'suggested_action':'Keep all archived records; select one canonical item for examination sets and review answer-key consistency.'})
    # Near-duplicate candidates share a meaningful three-token shingle; generic question openers are removed.
    index=defaultdict(set); byid={q['question_id']:q for q in allq}; seen=set()
    for q in allq:
        words=significant(q['question']); topic=q.get('subtopic_number') or 'unclassified'
        for i in range(max(0,len(words)-2)):
            shingle=' '.join(words[i:i+3])
            if len(shingle)>7:index[(topic,shingle)].add(q['question_id'])
    for (topic,shingle),ids in index.items():
        ids=list(ids)
        if len(ids)>100:continue
        for i,a_id in enumerate(ids):
            for b_id in ids[i+1:]:
                pair=tuple(sorted((a_id,b_id)))
                if pair in seen:continue
                seen.add(pair); a=byid[a_id];b=byid[b_id]
                na=norm(a['question']);nb=norm(b['question'])
                if na==nb:continue
                wa=set(significant(a['question'])); wb=set(significant(b['question']))
                if min(len(wa),len(wb))<5:continue
                jac=len(wa & wb)/len(wa | wb) if wa | wb else 0
                score=SequenceMatcher(None,na,nb).ratio()
                if score>=0.90 and jac>=0.82:
                    groups.append({'kind':'Near duplicate','question_ids':list(pair),'similarity':round(score,3),'jaccard':round(jac,3),'representative_text':a['question'],'suggested_action':'Review whether changed numbers/wording test a distinct skill; retain variants only when they add value.'})
    out={'duplicate_groups':groups,'exact_group_count':sum(x['kind']=='Exact duplicate' for x in groups),'near_pair_count':sum(x['kind']=='Near duplicate' for x in groups),'generated_questions_compared':len(generated),'method':'Normalized exact question text; near duplicates require same mapped subtopic, a shared meaningful three-token shingle (generic openers removed), and SequenceMatcher >= 0.90. No records removed.'}
    OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'Duplicate review groups/pairs: {len(groups)} ({out["exact_group_count"]} exact groups, {out["near_pair_count"]} near pairs)')
if __name__=='__main__':main()
