from pathlib import Path
import json,re,math
ROOT=Path(__file__).resolve().parents[1]
IN=ROOT/'data'/'classified_questions.json'; GEN=ROOT/'data'/'generated_questions.json'; DUP=ROOT/'data'/'duplicates.json'; OUT=ROOT/'data'/'validated_questions.json'; REPORT=ROOT/'data'/'answer_validation_report.json'

def nums(s):
    return [float(x.replace(',','')) for x in re.findall(r'(?<![A-Za-z])\d[\d,]*(?:\.\d+)?',s)]
def optnum(s):
    m=re.search(r'-?\d[\d,]*(?:\.\d+)?',s.replace('−','-'))
    return float(m.group(0).replace(',','')) if m else None
def compute(q):
    t=q['question'].replace(',',''); l=t.lower(); n=nums(t)
    try:
      if 'simple interest' in l:
        m=re.search(r'simple interest on rs\s*([\d.]+) at\s*([\d.]+)% for\s*([\d.]+)',l); return float(m[1])*float(m[2])/100*float(m[3]) if m else None
      if 'compound interest' in l and 'invested at' in l:
        m=re.search(r'rs\s*([\d.]+) invested at\s*([\d.]+)% compound interest for\s*([\d.]+)',l); return float(m[1])*(1+float(m[2])/100)**float(m[3]) if m else None
      if 'present worth' in l:
        m=re.search(r'present worth of rs\s*([\d.]+) received after\s*([\d.]+) years at\s*([\d.]+)%',l); return float(m[1])/(1+float(m[3])/100)**float(m[2]) if m else None
      if 'break-even quantity' in l:
        m=re.search(r'fixed cost rs\s*([\d.]+), price rs\s*([\d.]+)/unit, variable cost rs\s*([\d.]+)',l); return float(m[1])/(float(m[2])-float(m[3])) if m else None
      if 'cost slope' in l:
        vals=re.findall(r'(\d+(?:\.\d+)?) days, rs\s*([\d.]+)',l); return (float(vals[1][1])-float(vals[0][1]))/(float(vals[0][0])-float(vals[1][0])) if len(vals)==2 else None
      if 'total float' in l:
        m=re.search(r'es\s*=\s*([\d.]+), duration\s*([\d.]+) and ls\s*=\s*([\d.]+)',l); return float(m[3])-float(m[1]) if m else None
      if 'pert expected time' in l:
        m=re.search(r'optimistic\s*([\d.]+), most likely\s*([\d.]+) and pessimistic\s*([\d.]+)',l); return (float(m[1])+4*float(m[2])+float(m[3]))/6 if m else None
      if 'pert standard deviation' in l:
        m=re.search(r't₀\s*=\s*([\d.]+) and tₚ\s*=\s*([\d.]+)',l); return (float(m[2])-float(m[1]))/6 if m else None
      if 'straight-line depreciation' in l:
        m=re.search(r'cost rs\s*([\d.]+), salvage rs\s*([\d.]+), life\s*([\d.]+)',l); return (float(m[1])-float(m[2]))/float(m[3]) if m else None
      if 'sum-of-years-digits' in l:
        m=re.search(r'cost rs\s*([\d.]+), salvage rs\s*([\d.]+), life\s*([\d.]+)',l); return (float(m[1])-float(m[2]))*float(m[3])/(float(m[3])*(float(m[3])+1)/2) if m else None
      if 'nominal rate' in l and 'effective rate' in l:
        m=re.search(r'nominal rate of\s*([\d.]+)% compounded (quarterly|monthly|half-yearly)',l); periods={'quarterly':4,'monthly':12,'half-yearly':2}; return ((1+float(m[1])/100/periods[m[2]])**periods[m[2]]-1)*100 if m else None
      if re.search(r'\b(the sv|the cv|the spi|the cpi)\b',l):
        m=re.search(r'pv\s*=\s*([\d.]+), ev\s*=\s*([\d.]+) and ac\s*=\s*([\d.]+)',l)
        if m:
          pv,ev,ac=map(float,m.groups()); kind=re.search(r'the (sv|cv|spi|cpi)',l)[1]
          return {'sv':ev-pv,'cv':ev-ac,'spi':ev/pv,'cpi':ev/ac}[kind]
    except (ValueError,ZeroDivisionError,IndexError): return None
    return None

def main():
    orig=json.loads(IN.read_text(encoding='utf-8'))['questions']; gen=json.loads(GEN.read_text(encoding='utf-8'))['questions']; dup=json.loads(DUP.read_text(encoding='utf-8'))
    duplicate_ids={qid for g in dup['duplicate_groups'] for qid in g['question_ids']}
    allq=[]; flags=[]; checked=0; numeric_tested=0; numeric_mismatch=0
    for q in orig+gen:
        q['answer_letter']='ABCD'[q['correct_index']] if q.get('correct_index') in range(4) else None
        q['correct_answer']=q['options'][q['correct_index']] if q['correct_index'] and q.get('correct_index') in range(4) else (q['options'][0] if q.get('correct_index')==0 and q.get('options') else None)
        q['duplicate_review']='Duplicate/near-duplicate review' if q['question_id'] in duplicate_ids else ''
        q['answer_validation']='Answer index/options structurally valid; source key preserved, not independently verified.'
        q['computed_value']=None
        if len(q.get('options',[]))!=4 or q.get('correct_index') not in range(4):
            q['answer_validation']='FLAG: invalid option count or answer index; do not rely on key.'; flags.append(q['question_id'])
        elif q.get('generated'):
            checked+=1
            if q['options'][q['correct_index']] not in q.get('explanation','') and not q.get('correct_answer'):
                q['answer_validation']='FLAG: generated item answer metadata missing.'; flags.append(q['question_id'])
            else: q['answer_validation']='Generated key structurally checked against four options; content requires domain review before exam use.'
        else:
            val=compute(q)
            if val is not None:
                numeric_tested+=1; q['computed_value']=round(val,6)
                choices=[optnum(str(x)) for x in q['options']]
                key=choices[q['correct_index']]
                if key is None or min(abs(x-val) for x in choices if x is not None)>max(0.02,abs(val)*0.002) or abs(key-val)>max(0.02,abs(val)*0.002):
                    numeric_mismatch+=1; q['answer_validation']=f'FLAG: independently computed {val:.6g}; source key/choices may disagree.'; flags.append(q['question_id'])
                else: q['answer_validation']=f'Numerical check passed (computed {val:.6g}); source key preserved.'
        if not q.get('explanation') and not q.get('simple_explanation'):
            q['simple_explanation']='No supporting explanation was supplied in the source workbook. The source key is preserved and should be verified before relying on it.'
        elif not q.get('simple_explanation'):
            q['simple_explanation']=q.get('explanation','')
        q['technical_reasoning']=q.get('technical_reasoning') or q.get('explanation','')
        q['formula']=q.get('formula') or (q.get('explanation','') if q['question_type'] in ('Numerical calculation','Formula-based') else 'Not applicable or not supplied in the source record.')
        q['memory_trick']=q.get('memory_trick') or 'No verified mnemonic was supplied; use the stated technical distinction and check the syllabus topic.'
        q['other_options_note']=q.get('other_options_note') or 'The source bank does not supply option-by-option distractor reasoning; verify the distinctions rather than infer an explanation.'
        q['exam_tip']=q.get('exam_tip') or ('Check units and sign convention; the original key is retained.' if q['question_type']=='Numerical calculation' else 'Original answer key is retained; consult the cited syllabus topic and verify flagged items.')
        allq.append(q)
    OUT.write_text(json.dumps({'questions':allq},ensure_ascii=False,indent=2),encoding='utf-8')
    report={'total_questions':len(allq),'structurally_invalid_questions':len(flags),'numerical_questions_independently_recomputed':numeric_tested,'numerical_mismatches_flagged':numeric_mismatch,'generated_questions':len(gen),'generated_items_structurally_checked':checked,'limitations':'Only recognized, formula-pattern numerical question families were independently recalculated. All other collected keys were preserved and are not represented as fully verified. Generated items still warrant expert review.'}
    REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'Validated {len(allq)} records; numerical checks {numeric_tested}, mismatches flagged {numeric_mismatch}, structural flags {len(flags)}')
if __name__=='__main__':main()
