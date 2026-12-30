from pathlib import Path
import json, re
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / 'geomatics_engineering_licenses.pdf'
OUT = ROOT / 'data' / 'official_syllabus.json'

# Chapter titles and subtopic headings follow the supplied NEC syllabus structure.
CHAPTERS = [
('1','Fundamentals of Surveying','AGeE01',['Introduction to surveying','Traditional methods of surveying','Horizontal control','Vertical control','Topographical surveying','Adjustment of observation']),
('2','Photogrammetry, Remote Sensing and Image Processing','AGeE02',['Fundamentals of photogrammetry','Aerial photogrammetry','Binocular vision and digital photogrammetry','Fundamentals of remote sensing','Image processing and interpretation','Terrain models generation and ortho products']),
('3','Geodesy and Gravity Field','AGeE03',['Basic geodesy','Mathematical and geometrical concept of geodesy','Datum, coordinate system and projections','Physical geodesy','Gravimetry and gravity field of earth','Field astronomy and time systems']),
('4','Cadaster, Land use, and Land Management','AGeE04',['Introduction to cadastre','Land administration','Land tenure and land registration','Land information system','Land use and land valuation','Land related Policies, Acts, Rules and Regulation']),
('5','Global Navigation Satellite System (GNSS)','AGeE05',['Fundamentals and principles of GNSS','Mathematical models','GNSS signals and processing','Satellite geometry and DOP','Static and kinematic positioning','Positioning by inertial navigation system (INS)']),
('6','Cartography and Geo-Visualization','AGeE06',['Fundamentals of cartography and visualization','Map projection and map sheet numbering','Cartographic visualization','Generalization, typography and color theory','Digital cartography and web cartography','Map element, and reproduction techniques']),
('7','Spatial Data Management System and Spatial Data Infrastructure','AGeE07',['Fundamentals of SDBMS','Spatial data infrastructure','Data model','Structured query language','Spatial database technology','NSDI']),
('8','Geographic Information System','AGeE08',['Fundamentals of GIS','Data source and spatial data model','Geometric transformation and geospatial analysis','Surface modeling','Spatial interpolation and application of DTM','Open GIS']),
('9','Engineering Survey','AGeE09',['Introduction','Hydrographic, hydropower and Irrigation survey','Underground surveying','Route surveying','Basic civil engineering','Quantity survey']),
('10','Project Planning, Design and Implementation','AALL10',['Engineering drawings and its concepts','Engineering Economics','Project planning and scheduling','Project management','Engineering professional practice','Engineering Regulatory Body']),
]
CODES = [[f'AGeE01{i:02}' for i in range(1,7)], [f'AGeE02{i:02}' for i in range(1,7)], [f'AGeE03{i:02}' for i in range(1,7)], ['AGeE0401','BGeE0402','AGeE0403','AGeE0404','AGeE0405','AGeE0406'], [f'AGeE05{i:02}' for i in range(1,7)], [f'AGeE06{i:02}' for i in range(1,7)], [f'AGeE07{i:02}' for i in range(1,7)], [f'AGeE08{i:02}' for i in range(1,7)], [f'AGeE09{i:02}' for i in range(1,7)], [f'AALL10{i:02}' for i in range(1,7)]]

def main():
    reader = PdfReader(str(PDF))
    pages = [p.extract_text() or '' for p in reader.pages]
    full = '\n'.join(pages)
    code_matches = list(re.finditer(r'\(([A-Z]GeE\d{4}|AALL\d{4})\)', full))
    extracts = {}
    for i, m in enumerate(code_matches):
        start = max(0, full.rfind('\n', 0, m.start()-1))
        end = code_matches[i+1].start() if i+1 < len(code_matches) else len(full)
        extracts[m.group(1)] = re.sub(r'\s+', ' ', full[start:end]).strip()
    records=[]
    for ci,(num,title,chapter_code,topics) in enumerate(CHAPTERS):
        for si,topic in enumerate(topics,1):
            code=CODES[ci][si-1]
            records.append({'chapter_number':int(num),'chapter_title':title,'chapter_code':chapter_code,'subtopic_number':f'{num}.{si}','subtopic_title':topic,'official_code':code,'official_pdf_excerpt':extracts.get(code,''),'coverage_count':0,'coverage_status':'Not assessed'})
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({'source_pdf':PDF.name,'page_count':len(reader.pages),'extracted_text':'\n\n'.join(pages),'chapters':CHAPTERS,'subtopics':records},ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'Extracted {len(records)} subtopics from {len(reader.pages)} pages -> {OUT}')

if __name__ == '__main__': main()
