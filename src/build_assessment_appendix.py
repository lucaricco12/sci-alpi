"""Make the evidence appendix from retained project work, without web calls.

Default: use the verified retained snapshots. --refresh-snapshots renders the
local source/output evidence views to PNG using ReportLab and PyMuPDF.
These are explicitly local evidence views, never claimed as live source pages.
"""
from __future__ import annotations
import argparse
import ast
import csv
import html
import json
from pathlib import Path
import tempfile
import textwrap
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.utils import ImageReader
from PIL import Image

from assessment_evidence import INPUTS, PDF, RECEIPT, digest, saved_review

SNAPSHOT_INPUTS = (
    "data/processed/resorts_features.csv", "data/processed/resorts_snow_roster.csv",
    "data/processed/resorts_repair_audit.csv", "notebooks/05.2_postgresql_database.ipynb",
    "data/config/postgresql_verification_20261211.json",
)
SNAPSHOT_RECEIPT = "data/config/assessment_snapshot_sources_20261211.json"
W, H, M = 1024, 576, 44
INK = colors.HexColor("#172F40")
TEAL = colors.HexColor("#006F7C")
MUTED = colors.HexColor("#526674")
PALE = colors.HexColor("#F0F5F6")
GOLD = colors.HexColor("#946A16")


def rows(root, name):
    with (root/name).open(newline="") as f:
        return list(csv.DictReader(f))


def function_source(root, name, function):
    source = (root/name).read_text()
    node = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == function)
    return "\n".join(source.splitlines()[node.lineno-1:node.end_lineno])


def html_table(data, columns):
    return '<table><thead><tr>' + ''.join('<th>'+html.escape(k)+'</th>' for k in columns) + '</tr></thead><tbody>' + ''.join(
        '<tr>'+''.join('<td>'+html.escape(str(row[k]))+'</td>' for k in columns)+'</tr>' for row in data) + '</tbody></table>'


def snapshot_html(title, subtitle, body):
    return '''<!doctype html><html lang="en"><meta charset="utf-8"><style>
    *{box-sizing:border-box}body{margin:0;width:1160px;padding:24px;font:18px Arial;color:#172f40;background:#fff}
    h1{font-size:24px;margin:0 0 7px}p{margin:8px 0 16px;line-height:1.4}.meta{font-size:15px;color:#526674}
    pre{font:16px/1.35 'DejaVu Sans Mono',monospace;white-space:pre-wrap;overflow-wrap:anywhere;background:#f0f5f6;padding:16px;margin:12px 0}
    table{border-collapse:collapse;width:100%;font-size:17px}th,td{text-align:left;border-bottom:1px solid #d6e0e3;padding:9px 8px}th{background:#e2eef0}
    </style><h1>''' + html.escape(title) + '</h1><p class="meta">' + html.escape(subtitle) + '</p>' + body + '</html>'


def make_snapshots(root):
    import fitz
    dest = root/'docs/evidence'
    dest.mkdir(parents=True, exist_ok=True)
    features = rows(root, "data/processed/resorts_features.csv")
    selected = [r for r in features if r['in_alpine_analysis_set'].lower() in ('true','1')]
    shown = [{"resort_id":r['resort_id'], "country":r['country'], "latitude":r['latitude'],
              "longitude":r['longitude'], "tagged 4/5-star hotels":r['hotels_4_5_star_10km']} for r in sorted(features,key=lambda r:len(r['resort_id']))[:3]]
    audit = rows(root, 'data/processed/resorts_repair_audit.csv')[:2]
    collection = snapshot_html('Saved collection and repair evidence',
        'Local evidence view from current CSVs. This is not a screenshot of the source website.',
        f'<p><b>{len(features)} retained areas; {len(selected)} in the Alpine analysis.</b> Stable resort IDs keep the feature table and snow roster aligned.</p>' +
        html_table(shown,list(shown[0])) + '<p><b>Examples from the retained repair audit</b></p>' + html_table(audit,list(audit[0])))
    nb = json.loads((root/'notebooks/05.2_postgresql_database.ipynb').read_text())
    cell = nb['cells'][13]
    source = ''.join(cell['source'])
    output = ''.join(''.join(o.get('text', [])) for o in cell['outputs'] if o['output_type']=='stream')
    if 'Out[8]' not in output or 'cross_border' not in output:
        raise ValueError('Expected retained PostgreSQL output is missing.')
    pg = snapshot_html('Executed PostgreSQL notebook: stable-ID join',
        'Retained code cell 13 and its real saved output; local HTML screenshot, not a new database run.',
        '<pre>'+html.escape(source)+'</pre><pre>'+html.escape(output).replace(' \n','&#32;\n')+'</pre>')
    # Render retained evidence, without pretending to capture an original UI.
    # The HTML companion exposes the same literal data/code for easy reading.
    with tempfile.TemporaryDirectory() as tmp:
        for name, content in [('collection',collection),('postgresql',pg)]:
            (dest/(name+'_snapshot.html')).write_text(content)
            height=390 if name=='collection' else 526
            file=Path(tmp)/(name+'.pdf')
            c=canvas.Canvas(str(file),pagesize=(1160,height),invariant=1)
            c.setFillColor(INK);c.setFont('Helvetica-Bold',23)
            c.drawString(24,height-31,'Saved CSV evidence view' if name=='collection' else 'Retained PostgreSQL notebook cell 13 and saved output')
            c.setFillColor(MUTED);c.setFont('Helvetica',14)
            c.drawString(24,height-56,'Rendered retained evidence. Not a live website screenshot or a new database run.')
            y=height-78
            if name=='collection':
                for label,data in [('Source rows from resorts_features.csv',shown),('Examples from resorts_repair_audit.csv',audit)]:
                    c.setFillColor(INK);c.setFont('Helvetica-Bold',16);c.drawString(24,y,label);y-=14
                    style=ParagraphStyle('snap',fontSize=14,leading=17,textColor=INK)
                    grid=[[Paragraph(escape(str(v)),style) for v in list(data[0])]]+[[Paragraph(escape(str(r[k])),style) for k in data[0]] for r in data]
                    widths=[300,112,180,180,340] if len(data[0])==5 else [210,150,752]
                    t=Table(grid,colWidths=widths)
                    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),PALE),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,-1),.4,colors.lightgrey),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
                    _,h=t.wrap(1112,600);t.drawOn(c,24,y-h);y-=h+27
            else:
                for title,text in [('CODE (verbatim, visually wrapped)',source),('SAVED OUTPUT (verbatim)',output)]:
                    c.setFillColor(TEAL);c.setFont('Helvetica-Bold',14);c.drawString(24,y,title);y-=22
                    c.setFillColor(INK);c.setFont('Courier',14)
                    for line in text.splitlines():
                        for wrapped in textwrap.wrap(line,132,replace_whitespace=False,drop_whitespace=False,subsequent_indent='    ') or ['']:
                            c.drawString(24,y,wrapped);y-=17
                    y-=12
            if y<8:raise ValueError('Evidence snapshot overflow: '+name)
            c.save()
            with fitz.open(file) as rendered:
                rendered[0].get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(dest/(name+'_snapshot.png'))
    receipt = {'source_sha256':{s:digest(root/s) for s in SNAPSHOT_INPUTS},
               'screenshots':{f'docs/evidence/{s}_snapshot.png':digest(dest/(s+'_snapshot.png')) for s in ('collection','postgresql')},
               'kind':'Local source/output views rendered to PNG with ReportLab/PyMuPDF; not live website screenshots or new database execution'}
    (root/SNAPSHOT_RECEIPT).write_text(json.dumps(receipt,indent=2)+'\n')


def check_snapshots(root):
    receipt = json.loads((root/SNAPSHOT_RECEIPT).read_text())
    if set(receipt['source_sha256']) != set(SNAPSHOT_INPUTS):
        raise ValueError('Snapshot source inventory differs.')
    for source, expected in {**receipt['source_sha256'],**receipt['screenshots']}.items():
        if digest(root/source) != expected:
            raise ValueError('Recreate evidence screenshots with --refresh-snapshots: '+source)


class Appendix:
    def __init__(self, root):
        self.root = root
        self.c = canvas.Canvas(str(root/PDF), pagesize=(W,H), invariant=1)
        self.c.setTitle('SCI-ALPI Group 4 | Evidence appendix')
        self.c.setAuthor('Luca Riccò; Lorenzo Ciafre; Matthias Gander')

    def para(self, text, x, y, width, size=13, color=INK, bold=False):
        style=ParagraphStyle('p',fontName='Helvetica-Bold' if bold else 'Helvetica',fontSize=size,leading=size*1.35,textColor=color)
        p=Paragraph(text,style); _,height=p.wrap(width,500)
        if y-height < (32 if size<=8.5 else 43):
            raise ValueError('Text below content area: '+text[:70])
        p.drawOn(self.c,x,y-height)
        return y-height

    def page(self, n, title, subtitle):
        c=self.c;c.setFillColor(colors.white);c.rect(0,0,W,H,fill=1,stroke=0)
        self.para('SCI-ALPI / GROUP 4 / EVIDENCE APPENDIX',M,H-26,900,10,TEAL,True)
        self.para(title,M,H-54,936,26,bold=True)
        self.para(subtitle,M,H-93,936,12,MUTED)
        c.setStrokeColor(colors.HexColor('#D6E0E3'));c.line(M,28,W-M,28)
        c.setFillColor(MUTED);c.setFont('Helvetica',8.5)
        c.drawString(M,15,'11 December 2026 | Evidence offered for assessment; the lecturer decides the marks.')
        c.drawRightString(W-M,15,f'A{n} / A8')

    def source(self,text):
        self.para('Source: '+escape(text),M,52,936,8,MUTED)

    def image(self,name,x,y,w,h):
        path=self.root/name
        with Image.open(path) as im:iw,ih=im.size
        scale=min(w/iw,h/ih);dw,dh=iw*scale,ih*scale
        self.c.drawImage(ImageReader(str(path)),x+(w-dw)/2,y-dh,width=dw,height=dh)
        return y-dh

    def code(self,text,x,y,w,size=10.6):
        lines=[]
        for line in text.splitlines():
            lines.extend(textwrap.wrap(line, max(20,int((w-24)/(size*.6))),replace_whitespace=False,drop_whitespace=False,subsequent_indent='    ') or [''])
        h=len(lines)*(size*1.3)+22
        if y-h<65:raise ValueError('Code panel overflow')
        self.c.setFillColor(PALE);self.c.roundRect(x,y-h,w,h,7,fill=1,stroke=0)
        self.c.setFillColor(INK);self.c.setFont('Courier',size)
        for i,line in enumerate(lines):self.c.drawString(x+12,y-17-i*size*1.3,line)
        return y-h

    def table(self,data,x,y,width,widths=None,size=12):
        style=ParagraphStyle('t',fontName='Helvetica',fontSize=size,leading=size*1.2,textColor=INK)
        wrapped=[[Paragraph(escape(str(v)),style) for v in row] for row in data]
        t=Table(wrapped,colWidths=widths or [width/len(data[0])]*len(data[0]))
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#DFECEE')),('VALIGN',(0,0),(-1,-1),'TOP'),
                              ('LINEBELOW',(0,0),(-1,-1),.5,colors.HexColor('#D6E0E3')),('LEFTPADDING',(0,0),(-1,-1),9),
                              ('RIGHTPADDING',(0,0),(-1,-1),9),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8)]))
        _,height=t.wrap(width,500)
        if y-height<65:raise ValueError('Table overflow')
        t.drawOn(self.c,x,y-height)
        return y-height

    def end(self):self.c.showPage()


def build(root):
    check_snapshots(root)
    f=rows(root,'data/processed/resorts_features.csv')
    roster=rows(root,'data/processed/resorts_snow_roster.csv')
    by_id={r['resort_id']:r for r in roster}
    if len(by_id)!=293 or len(f)!=293:raise ValueError('Review changed resort scope.')
    if any(abs(float(r[c])-float(by_id[r['resort_id']][c]))>1e-8 for r in f for c in ('latitude','longitude')):
        raise ValueError('Roster coordinates disagree.')
    models=rows(root,'data/processed/final_model_metrics.csv')
    countries=rows(root,'data/processed/final_country_prices.csv')
    closure=next(r for r in rows(root,'data/processed/sq5_chi_squared_results.csv') if r['test_id']=='A_main')
    snow=rows(root,'data/processed/meteoswiss_station_winters.csv')
    means={p:sum(float(r['snow_days_30cm']) for r in snow if r['period']==p)/sum(r['period']==p for r in snow) for p in ('past','recent')}
    v2=rows(root,'data/processed/cerra_land_v2_winter_2025/model_metrics.csv')
    pg=json.loads((root/'data/config/postgresql_verification_20261211.json').read_text())
    pdf=Appendix(root)

    pdf.page(1,'Collect data, repair errors and keep stable IDs',
             'Evidence: source parsing, multiple-source integration and transparent data preparation.')
    pdf.image('docs/evidence/collection_snapshot.png',M,448,936,250)
    pdf.para('<b>What we did.</b> Collected resort pages, economic APIs, OSM hotel tags, measured stations and closure records. Repaired invented rows and wrong coordinates rather than filling missing values with guesses.',M,189,440,12)
    pdf.para('<b>Current scope.</b> 293 stored areas; 269 Alpine price descriptions; 268 complete-feature model cases. All 293 roster coordinates match the feature table by resort ID. OSM counts cover tagged hotel entries, not every hotel.',536,189,444,12)
    pdf.source('Local CSV-view screenshot; resorts_features.csv / resorts_snow_roster.csv / resorts_repair_audit.csv; notebooks 01-04 and 02.4.')
    pdf.end()

    pdf.page(2,'Use SQL from Python to join and summarise data',
             'Screenshot of retained notebook code and its actual saved PostgreSQL result, not a new server run.')
    pdf.image('docs/evidence/postgresql_snapshot.png',M,448,936,328)
    pdf.para('<b>Verified execution:</b> real temporary PostgreSQL 17.12; 19 code cells, nine tables and nine query results. CSV/pandas and SQLite comparisons passed. The temporary server was stopped.',M,111,936,11.5)
    pdf.source('notebooks/05.2_postgresql_database.ipynb, cell 13; postgresql_verification_20261211.json. Border group shown separately in this query.')
    pdf.end()

    pdf.page(3,'Explore country prices and an affordability index',
             'Evidence: graphical/non-graphical EDA, country comparison and combining price with economic context.')
    pdf.image('docs/figures/price_by_country_boxplot.png',M,444,500,321)
    pdf.table([['Country','Areas','Mean EUR']]+[[r['country'],r['size'],f"{float(r['mean']):.2f}"] for r in countries],572,441,408,[130,105,173])
    selected=[r for r in f if r['in_alpine_analysis_set'].lower() in ('true','1')]
    overall=sum(float(r['price_day_eur']) for r in selected)/len(selected)
    between=sum(int(r['size'])*(float(r['mean'])-overall)**2 for r in countries)
    total=sum((float(r['price_day_eur'])-overall)**2 for r in selected)
    pdf.para(f'<b>Country ANOVA:</b> about {100*between/total:.1f}% of raw price variation is between country groups. This describes an association, not why operators choose prices.',572,235,408,12)
    pdf.para('<b>Affordability:</b> divide a destination mean pass price by the origin country\'s annual net earnings / 1,760 assumed hours. CH earnings: 2023; others: 2025. This is a national index, not an individual skier\'s wage or trip budget.',572,154,408,11.5)
    pdf.para('Stored CHF conversion: 1 CHF = 1.05 EUR. One season of list prices; no causal wage explanation is established.',M,108,500,11.5)
    pdf.source('Retained price_by_country_boxplot.png; final_country_prices.csv (269); final_affordability_hours.csv; notebooks 05.3/06.')
    pdf.end()

    pdf.page(4,'Group resorts, then compare and predict prices',
             'Evidence: k-means, regression and held-out prediction checks; the clustering never uses price.')
    clustering=function_source(root,'src/price_sensitivity.py','fit_groups').splitlines()
    code='\n'.join([clustering[0],'    # ... feature validation ...']+clustering[4:9]+
        ['        # ... skip invalid k ...']+clustering[11:14]+
        ['        # ... retain each fit and score ...',clustering[16],
         '    # ... reject if no eligible grouping ...']+clustering[19:21])
    pdf.code(code,M,441,464,10.3)
    pdf.table([['Model (268 cases)','CV RMSE, EUR']]+[[r['model']+' '+{'M0':'baseline','M1':'country','M2':'group + controls','M3':'M2 + country'}[r['model']],f"{float(r['cv_rmse_eur']):.2f}"] for r in models],544,441,436,[292,144])
    m3=next(r for r in models if r['model']=='M3')
    pdf.para(f'<b>M3 group association:</b> +{float(m3["group_difference_pct"]):.2f}% conditional price difference, controlling for base elevation, distance and country. This is not a share of explained variation.',544,235,436,12)
    pdf.para('<b>Validation:</b> five random folds. Fit scaling, k choice, clusters and regression inside the training fold; predict held-out resorts. RMSE is prediction error in EUR. Random folds do not establish next-season performance.',544,150,436,11.5)
    pdf.para('<b>Six standardised features:</b> summit height, vertical drop, rating, slope kilometres, lifts, tagged 4/5-star hotels within 10 km. Choose k=2 from eligible k=2-6 by silhouette, with 50 starts per k.',M,164,464,11.5)
    pdf.source('src/price_sensitivity.py: fit_groups, cross_validate (omissions marked); final_model_metrics.csv. No snow/climate-risk covariate.')
    pdf.end()

    pdf.page(5,'Count measured snow-cover days consistently',
             'Evidence: selected-station historical comparison; snow depth on the ground, not fresh snowfall.')
    pdf.image('docs/figures/snow_measured_before_after.png',M,443,596,342)
    pdf.para(f'<b>{means["past"]:.2f} to {means["recent"]:.2f} days</b><br/>A {means["past"]-means["recent"]:.2f}-day decline in this selected Swiss sample.',670,439,310,20)
    pdf.para('<b>Same definition:</b> depth at least 30 cm, 06 UTC, 1 December-15 April. Winter named by ending year. Compare 1986-1995 with 2016-2025: ten winters per period.',670,335,310,12)
    pdf.para('<b>Coverage:</b> 20 stations above 1,000 m; 400 complete station-winters. Eleven stations below 1,500 m lost 22.25 days; nine higher stations lost 6.98.',670,240,310,12)
    pdf.para('<b>Limit:</b> selected, unhomogenised Swiss records. This does not estimate snow loss for all resorts, compare Alpine countries or establish causation.',670,147,310,12)
    pdf.source('meteoswiss_station_winters.csv; snow_measured_before_after.png; notebook 03.3; measurement definitions in snow_validation.py.')
    pdf.end()

    pdf.page(6,'Check models before turning them into snow risk',
             'Separate winter ending 2025: 20 stations x 136 days = 2,720 paired daily values at the same locations/time.')
    pdf.table([['Model','Bias, days','MAE, days','RMSE, days']]+[[r['model'],f"{float(r['bias_days']):.2f}",f"{float(r['mae_days']):.2f}",f"{float(r['rmse_days']):.2f}"] for r in v2],M,439,936,[390,182,182,182],14)
    pdf.para('<b>What the checks show.</b> Original CERRA depths occurred in 12.5 cm steps. V2 has finer sampled values, but MAE changes from 48.05 to 48.85 days. More numerical precision did not improve accuracy in this winter.',M,257,446,13)
    metric=function_source(root,'src/cerra_v2_winter_review.py','metric_row')
    pdf.code(metric,534,257,446,10.2)
    pdf.para('<b>Why report both?</b> Bias is the mean signed error: positive/negative mistakes can cancel. MAE averages the size of errors, so about 49 days is still substantial.',M,149,446,12)
    pdf.para('<b>Limit:</b> one winter only. Grid/site elevation, terrain and historical trend suitability remain unresolved. Received CSVs and GRIB receipts were checked; raw GRIB is not bundled for a new independent decode.',534,140,446,11.5)
    pdf.source('cerra_land_v2_winter_2025/model_metrics.csv; retained daily CSVs and review; cerra_v2_winter_review.py: metric_row.')
    pdf.end()

    pdf.page(7,'Test closure association without claiming a cause',
             'Evidence: a 2 x 2 contingency table, chi-squared variants, Fisher exact check and odds ratio.')
    pdf.table([['Italian sample','Midpoint <1,500 m','Other'],['Closed facilities',closure['closed_at_risk'],closure['closed_not']],['Operating areas',closure['other_at_risk'],closure['other_not']]],M,439,468,[190,175,103],13)
    nb=json.loads((root/'notebooks/08_closures_chi_squared.ipynb').read_text())
    code=''.join(nb['cells'][8]['source']).splitlines()
    pdf.code('\n'.join(code[:11]),550,439,430,10.1)
    pdf.para(f'<b>Result:</b> 68/116 closed facilities (58.6%) are low, versus 6/69 operating areas (8.7%). Pearson p = {float(closure["p_value"]):.2e}. Odds ratio {float(closure["odds_ratio"]):.3f}; approximate 95% CI 5.96-37.15.',M,267,468,13)
    pdf.para('<b>Interpretation:</b> status and this altitude class are associated in the retained sample. An odds ratio is not a ratio of closure probabilities.',M,159,468,12)
    pdf.para('<b>What this cannot show.</b> Closed facilities and operating ski areas are different units. Altitude is a proxy, not verified snow risk. Alternative altitude definitions can weaken or reverse the pattern. This does not prove climate caused closures.',550,226,430,13)
    pdf.source('notebook 08, code cell 8 (opening excerpt); sq5_chi_squared_results.csv: A_main. Compare the retained sensitivity results too.')
    pdf.end()

    pdf.page(8,'Explain AI use and make the evidence reviewable',
             'Required reflection: tools/tasks, advantages, disadvantages and where AI did not work.')
    pdf.table([['Documented tools','Tasks supported'],['Claude','Research design, APIs, SQL and analysis'],['Gemini Notebook / Copilot','Scraping, harmonisation and spatial features'],['ChatGPT / Codex','Snow pipeline, repairs, validation and explanations']],M,439,936,[300,636],12)
    pdf.para('<b>Advantages:</b> quicker routine code, debugging and explanations; support for reproducible checks.<br/><br/><b>Disadvantages:</b> plausible output can hide wrong sources, fabricated values or unsupported conclusions.',M,246,444,12)
    pdf.para('<b>Concrete failures:</b> wrong Eurostat table; quota-filling invented resort rows; hotel feature not based on real counts. Source audits removed/replaced these outputs. Some tests initially passed despite bad data.',536,246,444,12)
    pdf.para('<b>Our limit:</b> AI did not produce a valid all-resort climate-risk measure. We retain the Swiss findings and separate price results; country snow differences and climate-risk pricing remain unanswered.',M,131,444,11.5)
    pdf.para('<b>How to use this appendix:</b> append to the final presentation PDF. Explain AI in the main slides and video too. Sources, code, notebooks and hash manifest are in materials_group_4.zip. These are evidence, not self-awarded points.',536,131,444,11.5)
    pdf.source('Dated ai_log.md, ai_reflection_for_slides.md and repair/validation records; full hash inventory in assessment_appendix_20261211.json.')
    pdf.end()
    pdf.c.save()
    receipt={'checked_on':'2026-12-11','pdf':PDF,'pages':8,'pdf_sha256':digest(root/PDF),
             'source_sha256':{s:digest(root/s) for s in INPUTS},
             'scope':'Prepared appendix, not the actual current final presentation; no awarded points, recording or upload claimed'}
    (root/RECEIPT).write_text(json.dumps(receipt,indent=2)+'\n')
    saved_review(root)
    return receipt


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument('--refresh-snapshots',action='store_true')
    args=parser.parse_args()
    if args.refresh_snapshots:make_snapshots(args.root)
    receipt=build(args.root)
    print(json.dumps({k:receipt[k] for k in ('pdf','pages','pdf_sha256')},indent=2))


if __name__=='__main__':main()
