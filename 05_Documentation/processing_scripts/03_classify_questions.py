from pathlib import Path
import json,re

ROOT=Path(__file__).resolve().parents[1]
IN=ROOT/'data'/'questions.json'; SYL=ROOT/'data'/'official_syllabus.json'; OUT=ROOT/'data'/'classified_questions.json'
# Transparent keyword rules: a candidate can be left unclassified rather than forced into a weak match.
KW={
'1.1':['surveying principles','scale','unit conversion','measurement units','standardization','survey definition','surveying is','accuracy and precision'],
'1.2':['chain survey','chain surveying','tape','plane table','compass survey','prismatic compass','theodolite','tacheometry','stadia','chainage'],
'1.3':['traverse','traversing','triangulation','trilateration','horizontal control','bearing','azimuth','closing error','latitude and departure'],
'1.4':['levelling','leveling','benchmark','reduced level','backsight','foresight','height of instrument','reciprocal leveling','reciprocal levelling'],
'1.5':['contour','topographic survey','topographical','contouring','detail survey','spot height','contour interval'],
'1.6':['least squares','standard deviation','variance','covariance','correlation','regression','measurement error','propagation of error','adjustment of observation'],
'2.1':['photogrammetry','photogrammetric'],
'2.2':['aerial photograph','aerial photography','flight plan','interior orientation','exterior orientation','relief displacement','aerial triangulation','fiducial','photo scale','orthophoto'],
'2.3':['stereoscopic','stereo vision','parallax','pseudoscopic','anaglyph','image matching','binocular vision'],
'2.4':['remote sensing','spectral resolution','radiometric resolution','temporal resolution','electromagnetic radiation','spectral reflectance','sensor platform'],
'2.5':['image enhancement','histogram','image classification','supervised classification','unsupervised classification','radiometric correction','geometric correction','confusion matrix','filtering'],
'2.6':['digital elevation model','digital terrain model','digital surface model','lidar','insar','sar','orthorectification','terrain model','uav imagery'],
'3.1':['geoid','ellipsoid','shape of earth','deflection of vertical','geodesy','laplace equation'],
'3.2':['meridian arc','prime vertical','normal section','ellipsoidal','flattening','eccentricity','geodetic latitude'],
'3.3':['datum transformation','coordinate reference system','ecef','itrf','itrs','map projection','rotation matrix','coordinate transformation','geocentric'],
'3.4':['gravity potential','normal gravity','gravity anomaly','plumb line','level surface','theoretical gravity','newton'],
'3.5':['gravimeter','gravimetry','spherical harmonics','clairaut','isostatic','gravity field'],
'3.6':['sidereal time','universal time','celestial sphere','spherical triangle','precession','nutation','polar motion','astronomical time','star almanac'],
'4.1':['cadastre','cadastral','cadastral survey','parcel','land record','cadastral map','land registration map'],
'4.2':['land administration','land reform','land taxation','land market','land administration'],
'4.3':['land tenure','tenure security','tenure system','land registration','registration system','ownership right'],
'4.4':['land information system','lis','land data stakeholder','land record maintenance'],
'4.5':['land use','land valuation','land pooling','land consolidation','land governance','land conflict','land use planning'],
'4.6':['land act','land use act','national land policy','land survey act','survey and measurement act','land regulation','land policy'],
'5.1':['gnss','gps receiver','satellite navigation','pseudorange','pseudo-range','carrier phase observable','doppler frequency','gnss antenna'],
'5.2':['point positioning','relative positioning','gnss coordinate','satellite orbit model','single point positioning'],
'5.3':['double difference','single difference','triple difference','ionosphere','troposphere','multipath','carrier smoothing','gnss signal'],
'5.4':['dilution of precision','pdop','hdop','vdop','gdop','satellite geometry','dop'],
'5.5':['static positioning','rapid static','kinematic positioning','stop and go','cors','real-time kinematic','rtk'],
'5.6':['inertial navigation','ins','kalman filter','accelerometer','gyroscope','inertial measurement'],
'6.1':['cartography','map scale','scale of the map','map classification','classification of maps','types of map','map enlargement','map reduction','map use','map reading','thematic map types'], 
'6.2':['map projection','map sheet numbering','utm','scale factor','projection distortion','sheet number'],
'6.3':['map symbol','visual hierarchy','thematic map','visual variable','choropleth','cartographic design'],
'6.4':['map generalization','typography','toponymy','color theory','colour theory','rgb','cmyk','hue'],
'6.5':['digital cartography','web cartography','wms','web map service','ogc standard','client server','dynamic map','dcm','dlm'],
'6.6':['map layout','map element','map reproduction','plate making','offset printing','map printing','contact photography'],
'7.1':['sdbms','database management system','database access language','database component'],
'7.2':['spatial data infrastructure','sdi','metadata standard','interoperability','data accessibility','infrastructure principle'],
'7.3':['relational model','entity relationship','hierarchical model','network model','uml','data model'],
'7.4':['sql','primary key','foreign key','constraint','rdbms','structured query','database query language'],
'7.5':['postgis','postgresql','spatial index','spatial join','spatial database','spatial query','st_contains','geospatial database','rtree'],
'7.6':['nsdi','clearinghouse','national spatial data infrastructure','nsdi policy'],
'8.1':['geographic information system','gis component','georeferencing','topology','spatial relationship','gis data quality'],
'8.2':['raster data','vector data','tin','grid model','field based','object based','gis data source'],
'8.3':['overlay analysis','network analysis','spatial query','geospatial measurement','styled layer descriptor','sld','geometric transformation'],
'8.4':['hillshade','viewshed','watershed','slope','aspect','surface curvature','surface modeling'],
'8.5':['kriging','semivariogram','spatial interpolation','resampling','moving average','breakline','ordinary kriging','universal kriging'],
'8.6':['geoserver','web feature service','wfs','web coverage service','wcs','open source gis','open gis'],
'9.1':['engineering survey','construction survey','feasibility survey','setting out','stakeout','survey control for construction'],
'9.2':['hydrographic','hydropower','irrigation survey','discharge measurement','river cross-section','bathymetric','gauge station','reservoir','penstock'],
'9.3':['underground survey','tunnel survey','tunnel convergence','electrical resistivity tomography','ert survey','underground surveying'],
'9.4':['route survey','circular curve','transition curve','superelevation','road alignment','railway survey','pipeline survey','vertical curve'],
'9.5':['civil engineering structure','bridge','dam','weir','building stakeout','construction stakeout'],
'9.6':['quantity survey','mass haul','earthwork volume','construction material','volume calculation','area calculation'],
'10.1':['orthographic projection','isometric projection','engineering drawing','drawing sheet','sectional drawing','dimensioning'],
'10.2':['net present value','npv','internal rate of return','irr','marr','depreciation','compound interest','present worth','cash flow','break-even','payback'],
'10.3':['critical path','cpm','pert','project scheduling','float','bar chart','resource leveling','resource levelling'],
'10.4':['project management','tender','contract management','risk register','project financing','risk analysis'],
'10.5':['professional ethics','occupational health','engineering professional','nepal engineers association','engineering practice','safety'],
'10.6':['nepal engineering council','nec act','engineering council act','nec regulation','registration examination']}

def detect_type(text):
    if re.search(r'\b(calculate|compute|determine|find the|how many|how much|what is the value|amounts to|present worth|simple interest|compound interest|break-even|cost slope|total float|pert expected|area|volume)\b',text,re.I) and re.search(r'\d',text): return 'Numerical calculation'
    if re.search(r'\b(formula|equation|relationship|coefficient|ratio|index|standard deviation|scale factor)\b',text,re.I): return 'Formula-based'
    if re.search(r'\b(iso\s*\d|ogc|epsg|standard|specification|act|regulation|code of practice)\b',text,re.I): return 'Standards and specifications'
    if re.search(r'\b(instrument|receiver|sensor|theodolite|gravimeter|echo sounder|staff|tape|compass|scanner|antenna|accelerometer|gyroscope|total station|level instrument)\b',text,re.I): return 'Instrumentation'
    if re.search(r'\b(difference|compared with|whereas|versus|distinguish|unlike|contrast)\b',text,re.I): return 'Technical comparison'
    if re.search(r'\b(procedure|sequence|steps|methodology|setting out|field procedure|surveying method|survey procedure)\b',text,re.I): return 'Surveying procedure'
    if re.search(r'\b(used for|purpose|application|most suitable|best method|why|scenario)\b',text,re.I): return 'Application of technical knowledge'
    if re.search(r'\b(define|definition|means|refers to|is called|is known as|term for)\b',text,re.I): return 'Definition'
    if re.search(r'\b(principle|theory|law|model|relationship)\b',text,re.I): return 'Technical principle'
    return 'Conceptual'

def detect_difficulty(text,question_type):
    values=len(re.findall(r'(?<![A-Za-z])\d+(?:\.\d+)?',text))
    advanced=['least squares','kriging','coordinate transformation','error propagation','spherical harmonics','normal equations','ambiguity resolution','semivariogram','datum transformation','double difference','adjustment of observation','intersection','resection','triangulation adjustment','trilateration adjustment','carrier phase combination','kalman filter','relief displacement','block adjustment','curvature and refraction','critical path','internal rate of return','net present value','transition curve','ellipsoidal geometry']
    if any(term in text.lower() for term in advanced) or (question_type=='Numerical calculation' and values>=3) or len(text)>260:return 'Advanced'
    if question_type in ('Numerical calculation','Formula-based','Technical comparison') or len(text)>150:return 'Difficult' if len(text)>215 else 'Moderate'
    if question_type in ('Application of technical knowledge','Surveying procedure','Technical principle') or len(text)>90:return 'Moderate'
    return 'Easy'

def main():
    qs=json.loads(IN.read_text(encoding='utf-8'))['questions']; syllabus=json.loads(SYL.read_text(encoding='utf-8'))['subtopics']; bynum={x['subtopic_number']:x for x in syllabus}
    mapped=[]
    for q in qs:
        text=' '.join([q['question'],*map(str,q['options']),q['explanation']]).lower()
        scored=[]
        for topic,terms in KW.items():
            hits=[t for t in terms if re.search(r'(?<!\w)'+re.escape(t)+r'(?!\w)',text)]
            if hits: scored.append((sum(1+min(len(t)//18,2) for t in hits),topic,hits))
        scored.sort(reverse=True)
        top=scored[0] if scored else (0,None,[])
        second=scored[1][0] if len(scored)>1 else 0
        ambiguous_single={'scale','slope','bearing','float','dam','lis','ins'}
        strong_hit=any(h not in ambiguous_single for h in top[2])
        confidence='high' if top[0]>=5 and top[0]-second>=2 else ('medium' if top[0]>=2 and top[0]>second else ('medium' if top[0]>=1 and top[0]>second and strong_hit else 'low'))
        chosen=top[1] if confidence!='low' else None
        topic=bynum.get(chosen,{})
        q.update({'chapter_number':topic.get('chapter_number'),'chapter_title':topic.get('chapter_title'),'chapter_code':topic.get('chapter_code'),'subtopic_number':topic.get('subtopic_number'),'subtopic_title':topic.get('subtopic_title'),'official_code':topic.get('official_code'),'classification_confidence':confidence,'classification_score':top[0],'classification_hits':top[2],'question_type':detect_type(text),'difficulty':detect_difficulty(text,detect_type(text)),'review_flag':None})
        if chosen is None: q['review_flag']='Low-confidence rule-based syllabus mapping; expert review required.'
        if len(q['options'])!=4 or q['correct_index'] not in range(4): q['review_flag']=(q.get('review_flag')+' ' if q.get('review_flag') else '')+'Invalid option count or answer index.'
        mapped.append(q)
    OUT.write_text(json.dumps({'questions':mapped,'classification_method':'Transparent deterministic keyword scoring; no AI or external API used. Low-confidence questions remain unclassified.','rule_count':len(KW)},ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'Classified {sum(q["subtopic_number"] is not None for q in mapped)} / {len(mapped)}; unclassified {sum(q["subtopic_number"] is None for q in mapped)}')
if __name__=='__main__':main()
