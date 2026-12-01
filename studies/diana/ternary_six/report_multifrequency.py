"""Compact PDF of the fixed-bank A3-A5 parameter search and withheld-tone test."""
import json
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,TableStyle,Image,Spacer,PageBreak

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'mirrored_linear_8x/multifrequency'


def main():
    s=json.loads((DATA/'summary.json').read_text());protocol=json.loads((DATA/'protocol.json').read_text())
    select=json.loads((DATA/'selection.json').read_text());r=s['results'];selected=s['selected_parameters']
    pdf=DATA/'output/pdf/diana_A3_A5_parameter_study.pdf';pdf.parent.mkdir(parents=True,exist_ok=True)
    for name,file in [('Sans','DejaVuSans.ttf'),('Sans-Bold','DejaVuSans-Bold.ttf'),('Mono','DejaVuSansMono.ttf')]:
        pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file))
    pdfmetrics.registerFontFamily('Sans',normal='Sans',bold='Sans-Bold',italic='Sans',boldItalic='Sans-Bold')
    ink=colors.HexColor('#243444');blue=colors.HexColor('#145779');gray=colors.HexColor('#63727e')
    styles=dict(title=ParagraphStyle('Title',fontName='Sans-Bold',fontSize=21,leading=25,textColor=ink,spaceAfter=6*mm),
        heading=ParagraphStyle('Heading',fontName='Sans-Bold',fontSize=12,leading=16,textColor=blue,spaceBefore=4*mm,spaceAfter=3*mm),
        body=ParagraphStyle('Body',fontName='Sans',fontSize=8.7,leading=12,textColor=ink,spaceAfter=3*mm),
        small=ParagraphStyle('Small',fontName='Sans',fontSize=7.5,leading=10,textColor=gray,spaceAfter=2*mm),
        cell=ParagraphStyle('Cell',fontName='Sans',fontSize=7.7,leading=10,textColor=ink),
        code=ParagraphStyle('Code',fontName='Mono',fontSize=7,leading=9,textColor=ink))
    story=[]
    def para(text,style='body'):return Paragraph(text,styles[style])
    def add(text,style='body'):story.append(para(text,style))
    def table(rows,widths):
        t=Table([[para(str(x),'cell') for x in row] for row in rows],colWidths=[v*mm for v in widths],repeatRows=1)
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#edf3f6')),
            ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f7f9fa')]),
            ('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),4),
            ('BOTTOMPADDING',(0,0),(-1,-1),4)]));story.append(t);story.append(Spacer(1,3*mm))
    def image(name,w,h):story.append(Image(str(DATA/name),width=w*mm,height=h*mm))
    add('DIANA: A3-A5 parameter study','title')
    add('Frozen mirrored ternary bank | full +/-90-degree objective | 28 October 2026','small')
    add('<b>Outcome: no acceptable full-band setting found.</b> The selected search candidate '
        'does not meet the monotonicity and dominance requirements and is not adopted. '
        'The accepted 300-Hz settings remain unchanged.')
    add('Objective and test separation','heading')
    add('Tune only role thresholds, common synaptic contribution and common leakage law. '
        'The accepted 8 x 16 ternary bank is unchanged and remains exactly mirror symmetric. '
        'Binary E/I inputs, 8x excitation, 6 us readout, 50 ns release, 22.5 cm spacing and '
        '200 ms count windows remain fixed. Every candidate is evaluated across the full angle range.')
    add('The raw opponent count B = R-L targets one straight line B = k theta through zero. '
        '<b>One neuronal parameter set and one fitted k serve all frequencies.</b> '
        'No frequency-specific calibration, nonlinear decoder, bias subtraction or angle clipping is used. '
        'Fitness includes pooled and worst-frequency angular RMSE, left/right mismatch, backward travel '
        'and incorrect dominance. Both slope signs are allowed.')
    table([['Stage','Frequencies / schedules / angular grid'],
        ['Training',', '.join(f'{f:.2f}' for f in protocol['training_frequencies_hz'])+' Hz; 3 schedules; 15 angles spanning -90 to +90 deg'],
        ['Development',', '.join(f'{f:.2f}' for f in protocol['development_frequencies_hz'])+' Hz; 12 separate schedules; 5-deg grid'],
        ['Calibration','32 separate schedules; five training tones; full 5-deg grid; one zero-intercept slope'],
        ['Test','25 chromatic notes from A3 (220 Hz) to A5 (880 Hz); 64 separate schedules per note; 1-deg grid. '
         '16 notes were withheld from both training and development.']],[32,137])
    add('Held-out results (degrees)','heading')
    table([['Metric','Accepted 300-Hz parameters','New selected parameters'],
        ['Full-angle, all-tone MAE',f"{r['baseline']['global_mae_deg']:.2f}",f"{r['selected']['global_mae_deg']:.2f}"],
        ['Withheld-tone MAE',f"{r['baseline']['held_frequency_mae_deg']:.2f}",f"{r['selected']['held_frequency_mae_deg']:.2f}"],
        ['All-tone pooled RMSE',f"{r['baseline']['global_rmse_deg']:.2f}",f"{r['selected']['global_rmse_deg']:.2f}"],
        ['Worst-frequency RMSE',f"{r['baseline']['worst_frequency_rmse_deg']:.2f}",f"{r['selected']['worst_frequency_rmse_deg']:.2f}"],
        ['5-60 deg MAE, all tones',f"{r['baseline']['core_5_to_60_mae_deg']:.2f}",f"{r['selected']['core_5_to_60_mae_deg']:.2f}"],
        ['61-90 deg MAE, all tones',f"{r['baseline']['outer_61_to_90_mae_deg']:.2f}",f"{r['selected']['outer_61_to_90_mae_deg']:.2f}"]],[65,52,52])
    failures=sum(v>0 for v in r['selected']['five_degree_mean_reversals'])
    worst=min(r['selected']['trial_dominance_fraction'])
    add(f"The best-loss candidate has 5-degree mean reversals at <b>{failures} of 25</b> test frequencies; "
        f"its worst-tone trial dominance rate is <b>{100*worst:.1f}%</b>. "
        'A lower search loss alone does not establish a monotonic full-band bearing response. '
        'The accepted 300-Hz parameter file has been preserved.')

    story.append(PageBreak())
    add('Raw balance across representative tones','heading')
    image('02_raw_balance_errorbars.png',169,153.6)
    add('<b>Figure 1.</b> Raw R-L counts. Selected curves are evaluated every degree; markers '
        'every 5 degrees have +/-1 sample SD bars from 64 paired trial differences (ddof=1). '
        'Gray curves use the accepted 300-Hz parameters with the same frozen bank. The red '
        'line is the same selected calibration line in every panel. The 783.99-Hz tone '
        'was withheld from all parameter selection.','small')
    add('Best-loss candidate (not adopted) and controller load','heading')
    a=selected
    table([['Quantity','Selected value'],
        ['Thresholds: auditory / internal / output',f"{a['auditory_threshold']} / {a['hidden_threshold']} / {a['output_threshold']}"],
        ['Common contribution',str(a['synaptic_gain'])],
        ['Leak tick / probability / step',f"{a['leak_period_ns']/1000:g} us / {a['leak_prob']/65536:.6g} / {a['leak_step']}"],
        ['Shared slope: spikes / 200 ms / degree',f"{r['selected']['slope']:.6f}"],
        ['Maximum queue / maximum wait',f"{s['traffic']['selected']['max_pending']} / {s['traffic']['selected']['max_wait_us']:.2f} us"],
        ['Mean controller busy',f"{100*s['traffic']['selected']['mean_busy']:.2f}%"],
        ['Captured source spikes serviced','All; per-source conservation checked every simulation']],[83,86])

    story.append(PageBreak())
    add('Generalisation and interpretation','heading')
    image('03_frequency_generalisation.png',169,118.3)
    add('<b>Figure 2.</b> Full-angle error and correct dominance by tone. Orange square '
        'outlines identify the 16 notes absent from both training and development. Errors '
        'use the shared calibration slope and include all angles with |theta| &gt;= 5 deg.','small')
    add('Periodic-tone limitation','heading')
    add('In this ideal encoder, tau = (0.225 / 343) sin(theta) seconds. A steady periodic '
        'tone repeats after 1/f seconds. The half-period delay boundary occurs when '
        '|sin(theta)| = 343 / (2 x 0.225 x f). Above approximately 762.22 Hz this boundary '
        'falls within the tested angular range; at 880 Hz it is near 60 degrees. '
        'Steady pure-tone timing can therefore alias large delays into an opposite relative '
        'phase. This is a model-based ambiguity, distinct from merely omitting angles during tuning. '
        'The simulations test the actual network behaviour; the boundary calculation alone '
        'does not prove what onset-dependent internal state can retain.')
    add('Scope and reproduction','heading')
    add('Trials vary initial tone phase, leakage phase and distinct neuron LFSR states. '
        'When the selected leakage probability is one, its seed has no effect on leakage decisions. '
        'No acoustic noise, microphone capture, device variation or RTL timing validation is included. '
        'The bounded search does not prove a global optimum. The old accepted setting and its '
        'report remain separate from this parameter study.')
    add(f"{select['candidates_evaluated']} parameter candidates were evaluated before the test. "
        'The failed-run settings, summary and this report are retained. Standalone angular data '
        'and plots are removed after report compilation; rerunning the optimiser recreates them. '
        'Raw trial arrays are not saved. The fixed map still assigns OL to '
        'columns 13/14 and OR to 15/16 (Exc/Inh, 1-based).','small')
    add('From studies/diana/ternary_six:','small')
    add('OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python optimise_multifrequency.py<br/>'
        'python report_multifrequency.py','code')
    add('Routing SHA-256: '+s['routing_sha256'],'code')
    add('Engine SHA-256: '+s['engine_sha256'],'code')
    def footer(c,doc):
        c.setStrokeColor(colors.HexColor('#ccd6dd'));c.line(20*mm,17*mm,190*mm,17*mm)
        c.setFillColor(gray);c.setFont('Sans',7.5)
        c.drawString(20*mm,12*mm,'EDF | DIANA | fixed-bank multi-frequency parameter study')
        c.drawRightString(190*mm,12*mm,str(doc.page))
    SimpleDocTemplate(str(pdf),pagesize=A4,leftMargin=20*mm,rightMargin=20*mm,
        topMargin=18*mm,bottomMargin=23*mm,title='DIANA A3-A5 full-angle parameter study',
        author='EDF project').build(story,onFirstPage=footer,onLaterPages=footer)
    print(pdf)


if __name__=='__main__':main()
