"""Build the PDF report from the frozen full-sweep aggregates; no simulation."""
from __future__ import annotations
import csv
import json
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'mirrored_linear_8x'/'full_sweep'
PDF=DATA/'output'/'pdf'/'diana_localisation_full_sweep.pdf'
BLUE=colors.HexColor('#145779')
INK=colors.HexColor('#243444')
LIGHT=colors.HexColor('#edf3f6')
GRAY=colors.HexColor('#63727e')


def main():
    summary=json.loads((DATA/'summary.json').read_text())
    selected=json.loads((DATA.parent/'selected_map.json').read_text())
    with (DATA/'angular_summary.csv').open() as f:
        rows={int(float(r['angle_deg'])):r for r in csv.DictReader(f)}
    metrics=summary['metrics'];params=summary['parameters'];traffic=summary['traffic']
    PDF.parent.mkdir(parents=True,exist_ok=True)
    font_root=Path('/usr/share/fonts/truetype/dejavu')
    for name,file in [('ReportSans','DejaVuSans.ttf'),('ReportSans-Bold','DejaVuSans-Bold.ttf'),
                      ('ReportMono','DejaVuSansMono.ttf')]:
        pdfmetrics.registerFont(TTFont(name,str(font_root/file)))
    pdfmetrics.registerFontFamily('ReportSans',normal='ReportSans',bold='ReportSans-Bold',
                                  italic='ReportSans',boldItalic='ReportSans-Bold')
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='ReportTitle',fontName='ReportSans-Bold',fontSize=23,
        leading=27,textColor=INK,spaceAfter=9*mm))
    styles.add(ParagraphStyle(name='Deck',fontName='ReportSans',fontSize=11,leading=15,textColor=BLUE,spaceAfter=5*mm))
    styles.add(ParagraphStyle(name='Section',fontName='ReportSans-Bold',fontSize=13,
        leading=17,textColor=BLUE,spaceBefore=4*mm,spaceAfter=3*mm))
    styles.add(ParagraphStyle(name='Body',fontName='ReportSans',fontSize=9,leading=12.5,textColor=INK,spaceAfter=3*mm))
    styles.add(ParagraphStyle(name='SmallText',fontName='ReportSans',fontSize=7.7,leading=10,textColor=GRAY,spaceAfter=2*mm))
    styles.add(ParagraphStyle(name='Cell',fontName='ReportSans',fontSize=7.8,leading=10,textColor=INK))
    styles.add(ParagraphStyle(name='CodeText',fontName='ReportMono',fontSize=7.2,leading=9.5,textColor=INK))
    story=[]

    def p(text,style='Body'):
        return Paragraph(text,styles[style])

    def add(text,style='Body'):
        story.append(p(text,style))

    def table(data,widths,header=True,mono=False):
        content=[[p(escape(str(x)),'CodeText' if mono else 'Cell') for x in row] for row in data]
        result=Table(content,colWidths=[v*mm for v in widths],hAlign='LEFT',repeatRows=1 if header else 0)
        commands=[('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),4),
                  ('BOTTOMPADDING',(0,0),(-1,-1),4),('LEFTPADDING',(0,0),(-1,-1),6),
                  ('RIGHTPADDING',(0,0),(-1,-1),6),
                  ('LINEBELOW',(0,0),(-1,0),.5,colors.HexColor('#bdcbd4'))]
        if header:
            commands.append(('BACKGROUND',(0,0),(-1,0),LIGHT))
        for i in range(1,len(data)):
            if i%2==0:commands.append(('BACKGROUND',(0,i),(-1,i),colors.HexColor('#f7f9fa')))
        result.setStyle(TableStyle(commands));story.append(result);story.append(Spacer(1,3*mm))

    def figure(name,width,height):
        story.append(Image(str(DATA/name),width=width*mm,height=height*mm,hAlign='CENTER'))

    add('DIANA localisation twin','ReportTitle')
    add('Frozen mirrored ternary bank | full -90 to +90 degree sweep','Deck')
    add('Evaluation report - 28 October 2026','SmallText')
    add('Result and operating range','Section')
    add('The accepted bank retains a nearly linear, balanced raw opponent response over '
        '<b>5 to 60 degrees on each side</b>. Extending the same network to 90 degrees '
        'reveals flattening and local reversals near the lateral extremes. This sweep '
        'supports the original angular window; it does not establish a linear +/-90-degree sensor.')
    table([['Evaluation domain','Frozen +/-60 scale: MAE','Full-range scale: MAE'],
        ['5-60 deg, both sides',f"{metrics['original_5_to_60']['frozen_60_scale']['mae_deg']:.2f} deg",
         f"{metrics['original_5_to_60']['full_range_scale']['mae_deg']:.2f} deg"],
        ['61-90 deg, both sides',f"{metrics['outer_61_to_90']['frozen_60_scale']['mae_deg']:.2f} deg",
         f"{metrics['outer_61_to_90']['full_range_scale']['mae_deg']:.2f} deg"],
        ['5-90 deg, both sides',f"{metrics['full_5_to_90']['frozen_60_scale']['mae_deg']:.2f} deg",
         f"{metrics['full_5_to_90']['full_range_scale']['mae_deg']:.2f} deg"]],[61,54,54])
    add('Errors use B/k, where B is the uncorrected R-L spike count and k is fitted on '
        'separate calibration schedules. There is no fitted offset and no nonlinear decoder. '
        'The original scale preserves 1.65-degree MAE in the original domain. A full-range '
        'least-squares refit trades central accuracy for smaller outer errors; it does not remove curvature.')
    add('Fixed experiment','Section')
    table([['Quantity','Value'],
        ['Network','2 auditory + 6 internal + 2 output neurones'],
        ['Bank','8 source rows x 16 binary columns; mirrored ternary routes'],
        ['Role thresholds; contribution','12 / 3 / 1 (auditory / internal / output); common gain 1'],
        ['Leakage','One membrane unit every 416 us; probability 1, deterministic'],
        ['Sound / geometry','Ideal 300 Hz tone; 22.5 cm spacing; sound speed 343 m/s'],
        ['Input encoding','Binary excitation every 12.5 us during each positive half-cycle (8x)'],
        ['Controller','6 us settling + 50 ns release hold; queue capacity 4096'],
        ['Observation / sweep','200 ms counts, from 50 to 250 ms; -90 to +90 deg in 1-deg steps'],
        ['Calibration / evaluation','32 calibration schedules on a 5-deg grid; 64 evaluation schedules']],[51,118])
    add('The same 64 evaluation schedules extend the prior +/-60-degree run. All overlapping '
        'angular means reproduce that accepted run exactly. Neither routing nor neuronal '
        'parameters were retuned for this extension.','SmallText')

    story.append(PageBreak())
    add('Raw R-L balance and its fitted lines','Section')
    figure('02_fitted_balance_errorbars.png',169,121.7)
    add('<b>Figure 1.</b> Points at every degree are the mean paired R-L count across 64 '
        'evaluation schedules. Vertical bars are +/-1 sample SD of those paired differences '
        '(ddof=1); they are not standard errors or confidence intervals. Red: full-range '
        'calibration line. Gray: original frozen +/-60-degree calibration line. The lower '
        'panel shows the resulting mean angular errors. Dotted vertical lines mark +/-60 deg.','SmallText')
    add('Line fits and lateral limits','Section')
    add(f"Original calibration: <b>B = {summary['frozen_60_slope']:.6f} theta</b>. "
        f"Full-range calibration: <b>B = {summary['full_range_fitted_slope']:.6f} theta</b>. "
        'B is spikes per 200 ms and theta is degrees. Each slope is an origin-constrained '
        'least-squares fit to calibration means; test observations do not determine either line.')
    add('At +/-90 deg, B remains close to +/-194 counts instead of the approximately '
        '+/-301 counts required by the original line. Those endpoints therefore read as '
        'about +/-58 deg under the original scale. The full-range refit cannot make both '
        'the central slope and the lateral plateau linear at once.')
    table([['Angle','Mean B','SD of B','B / original k'],
        *[[f'{a:+d} deg',f"{float(rows[a]['balance_mean']):.2f}",
           f"{float(rows[a]['balance_sd']):.2f}",
           f"{float(rows[a]['balance_mean'])/summary['frozen_60_slope']:.2f} deg"]
          for a in [-90,-60,0,60,90]]],[34,43,43,49])
    add('The 5-degree mean response has two reversals: -85 to -80 deg and +80 to +85 deg. '
        'The original +/-60-degree 5-degree grid retains zero reversals. Finer 1-degree '
        'means remain jagged, so strict monotonicity at every degree is not claimed.','SmallText')

    story.append(PageBreak())
    add('Output channels and the programmed bank','Section')
    figure('01_output_counts.png',169,81.1)
    add('<b>Figure 2.</b> Left and right output counts with +/-1 trial SD. Dominance '
        'switches at the midline and remains correct in every evaluated trial for '
        '|theta| &gt;= 5 deg. At zero, both means are 109.828 spikes / 200 ms and the '
        'paired balance is exactly zero for these schedules.','SmallText')
    add('Ternary memory map','Section')
    add('Rows are spiking sources; destinations run left to right. Each table entry is '
        '(Exc, Inh): 10 excitation, 01 inhibition, 00 disconnected. These are two single-bit '
        'rails, not a two-bit numerical weight. No connection uses 11.','SmallText')
    values=[['Source','N1','N2','N3','N4','N5','N6','OL','OR']]
    for name,row in zip(selected['rows'],selected['weights']):
        values.append([name]+[{1:'10',-1:'01',0:'00'}[v] for v in row])
    table(values,[25]+[18]*8,mono=True)
    add('Physical column order (1-based)','Section')
    table([['Destination','N1','N2','N3','N4','N5','N6','OL','OR'],
           ['Exc column',1,3,5,7,9,11,13,15],
           ['Inh column',2,4,6,8,10,12,14,16]],[25]+[18]*8,mono=True)
    add('<b>External output order:</b> OL first, on columns 13 (Exc) and 14 (Inh); '
        'OR second, on columns 15 (Exc) and 16 (Inh). Output spikes do not feed the bank.')
    add('Exact routing mirrors pair auditory L/R, N1/N4, N2/N5, N3/N6 and OL/OR. '
        'Each output has one excitatory and three inhibitory incoming routes. Structural '
        'symmetry does not require each finite timing schedule to have identical mirrored counts.','SmallText')

    story.append(PageBreak())
    add('Controller integrity, interpretation and reproduction','Section')
    add('Event and leakage model','Section')
    add('Each accepted event updates the destination membrane and tests threshold immediately '
        'at the controller valid instant. Tick controls leakage only. The controller captures '
        'spikes while busy, asserts one source row, waits 6 us, presents one valid update, '
        'and releases the row after 50 ns. It serves oldest timestamps first, using round-robin '
        'only for ties. Internal spikes traverse the same queue. Idle neurones still leak. '
        'The 30 ns spike-latency constant is functional bookkeeping, not a measured physical delay.')
    table([['Controller observation','Full sweep'],
        ['Captured source events, including drain',f"{traffic['source_events']:,}"],
        ['Maximum queue occupancy',str(traffic['max_pending'])],
        ['Maximum wait to row assertion',f"{traffic['max_wait_us']:.2f} us"],
        ['Mean busy fraction',f"{100*traffic['mean_busy']:.2f}%"],
        ['Captured events serviced','All; per-source conservation checked in every simulation']],[72,97])
    add('What the uncertainty bars represent','Section')
    add('Leak probability is one, so leakage is deterministic in this selected configuration. '
        'Distinct LFSR states are retained, but seed values do not affect decay decisions. '
        'Trial-to-trial spread here comes from initial tone phase and leakage-grid phase. '
        'It excludes acoustic noise, microphone variation, ReRAM variability and fabrication mismatch. '
        'SD is computed from the paired per-trial R-L difference, retaining covariance between channels.')
    add('Limits of the result','Section')
    add('The experiment uses the ideal far-field delay tau = (0.225 / 343) sin(theta) seconds. '
        'The delay sensitivity decreases toward +/-90 deg, while this network also exhibits '
        'an outer plateau. This geometry is consistent with poorer lateral resolution, but '
        'the sweep alone does not isolate geometry from circuit dynamics as the cause. '
        'A single linear scale cannot repair the observed outer curvature.')
    add('N1 and N4 remain silent in the full sweep. The other four internal neurones are active; '
        'all six remain represented by the bank. The result is a functional software twin '
        'of a binary event-driven network. It is not microphone-capture validation, RTL timing '
        'closure, a physical crossbar qualification, or proof of a globally optimal topology.')
    add('Reproduction and retained files','Section')
    add('Run from studies/diana/ternary_six. The first command extends the frozen '
        'network; the second builds this document using Python with ReportLab installed.','SmallText')
    add('OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python full_sweep.py<br/>'
        'python report_full_sweep.py','CodeText')
    add('The full_sweep folder retains angular_summary.csv (181 points), summary.json, '
        'two figures and this PDF. Raw trial arrays remain in memory only. The frozen '
        'selection and schedules reside in the parent mirrored_linear_8x folder.','SmallText')
    add('SHA-256 routing: '+summary['routing_sha256'],'CodeText')
    add('SHA-256 engine: '+summary['engine_sha256'],'CodeText')

    def footer(canvas,doc):
        canvas.saveState();canvas.setStrokeColor(colors.HexColor('#ccd6dd'))
        canvas.line(20*mm,17*mm,190*mm,17*mm)
        canvas.setFillColor(GRAY);canvas.setFont('ReportSans',7.5)
        canvas.drawString(20*mm,12*mm,'EDF | DIANA localisation | frozen mirrored-bank evaluation')
        canvas.drawRightString(190*mm,12*mm,str(doc.page));canvas.restoreState()
    doc=SimpleDocTemplate(str(PDF),pagesize=A4,rightMargin=20*mm,leftMargin=20*mm,
        topMargin=18*mm,bottomMargin=23*mm,title='DIANA localisation: full angular sweep',
        author='EDF project',subject='Raw opponent spike balance with trial SD error bars')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    print(PDF)


if __name__=='__main__':main()
