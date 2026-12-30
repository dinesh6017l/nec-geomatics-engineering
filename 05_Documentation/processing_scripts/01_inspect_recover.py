from pathlib import Path
import csv, io, json, ast
from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parents[1]
XLSX=ROOT/'dineshlai (2).xlsx'
OUT=ROOT/'data'/'questions.json'
REPORT=ROOT/'data'/'source_inspection.json'

def parse_options(value):
    if isinstance(value,list): return value
    if not isinstance(value,str): return []
    try:
        x=json.loads(value)
        if isinstance(x,list): return x
    except Exception: pass
    try:
        x=ast.literal_eval(value)
        if isinstance(x,list): return x
    except Exception: pass
    return []

def recover_csv(raw):
    try: toks=next(csv.reader(io.StringIO(raw),strict=False))
    except Exception: return None
    opt_idx=None; opts=None
    for i,t in enumerate(toks):
        if t.strip().startswith('['):
            value=t.strip()
            try:
                x=json.loads(value)
                if isinstance(x,list) and len(x)==4: opt_idx,opts=i,x; break
            except Exception: pass
    if opt_idx is None or opt_idx < 2 or len(toks) <= opt_idx+1: return None
    try: ans=int(float(toks[opt_idx+1].strip()))
    except Exception: return None
    return {'source':toks[0].strip(),'question':','.join(toks[1:opt_idx]).strip().strip('"'),'options':opts,'correct_index':ans,'explanation':','.join(toks[opt_idx+2:]).strip(),'recovered':True}

def main():
    wb=load_workbook(XLSX,data_only=True,read_only=True)
    ws=wb.active; records=[]; recovered=0; invalid=[]; malformed=[]
    for rownum,row in enumerate(ws.iter_rows(values_only=True),1):
        cells=list(row[:5]); src,q,opt,ans,expl=(cells+[None]*5)[:5]
        if isinstance(src,str) and q is None and opt is None and ans is None and expl is None and ',' in src:
            rec=recover_csv(src)
            if rec:
                recovered+=1; malformed.append(rownum)
                item={'question_id':f'SRC{rownum:05d}','source_row':rownum,**rec,'raw_cells':cells}
                records.append(item); continue
            invalid.append({'row':rownum,'reason':'Single-cell CSV-like record could not be parsed','raw':src})
            records.append({'question_id':f'SRC{rownum:05d}','source_row':rownum,'source':'Unparsed source row','question':'','options':[],'correct_index':None,'explanation':'','recovered':False,'parse_error':'Unrecoverable CSV-like single-cell row','raw_cells':cells})
            continue
        options=parse_options(opt)
        try: answer=int(ans) if ans is not None else None
        except Exception: answer=None
        if len(options)!=4 or answer not in range(4):
            invalid.append({'row':rownum,'reason':f'option_count={len(options)}, answer_index={answer}'})
        records.append({'question_id':f'SRC{rownum:05d}','source_row':rownum,'source':str(src or '').strip(),'question':str(q or '').strip(),'options':options,'correct_index':answer,'explanation':str(expl or '').strip(),'recovered':False,'raw_cells':cells})
    out={'source_file':XLSX.name,'worksheet':ws.title,'worksheet_rows':ws.max_row,'questions':records}
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
    report={'source_file':XLSX.name,'worksheet':ws.title,'rows_scanned':ws.max_row,'records_written':len(records),'recovered_single_cell_csv_rows':recovered,'recovered_excel_rows':malformed,'unrecoverable_rows':invalid,'question_source_counts':{s:sum(1 for r in records if r['source']==s) for s in sorted(set(r['source'] for r in records))}}
    REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'Scanned {ws.max_row} rows; wrote {len(records)} records; recovered {recovered}; flagged {len(invalid)}')

if __name__=='__main__': main()
