"""PDF comparison of the separately archived deterministic and stochastic setups."""
import argparse,json
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,TableStyle,Image,Spacer,PageBreak

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'stochastic_noise'


def main():
    global DATA
    parser=argparse.ArgumentParser()
    parser.add_argument('--data',type=Path,default=DATA,help='Completed noise-study directory; never runs simulations')
    DATA=parser.parse_args().data.resolve()
    s=json.loads((DATA/'summary.json').read_text());protocol=json.loads((DATA/'protocol.json').read_text())
    selection=json.loads((DATA/'selection.json').read_text());r=s['results'];p=s['stochastic_parameters']
    layout=s.get('layout')
    pdf=DATA/'output/pdf/diana_stochastic_leak_noise_study.pdf';pdf.parent.mkdir(parents=True,exist_ok=True)
    for name,file in [('Sans','DejaVuSans.ttf'),('Sans-Bold','DejaVuSans-Bold.ttf'),('Mono','DejaVuSansMono.ttf')]:
        pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file))
    pdfmetrics.registerFontFamily('Sans',normal='Sans',bold='Sans-Bold',italic='Sans',boldItalic='Sans-Bold')
    ink=colors.HexColor('#243444');blue=colors.HexColor('#145779');gray=colors.HexColor('#63727e')
    styles=dict(title=ParagraphStyle('Title',fontName='Sans-Bold',fontSize=21,leading=25,textColor=ink,spaceAfter=6*mm),
        heading=ParagraphStyle('Heading',fontName='Sans-Bold',fontSize=12,leading=16,textColor=blue,spaceBefore=4*mm,spaceAfter=3*mm),
        body=ParagraphStyle('Body',fontName='Sans',fontSize=8.8,leading=12.2,textColor=ink,spaceAfter=3*mm),
        small=ParagraphStyle('Small',fontName='Sans',fontSize=7.5,leading=10,textColor=gray,spaceAfter=2*mm),
        cell=ParagraphStyle('Cell',fontName='Sans',fontSize=7.6,leading=10,textColor=ink),
        code=ParagraphStyle('Code',fontName='Mono',fontSize=7,leading=9,textColor=ink))
    story=[]
    def para(text,style='body'):return Paragraph(text,styles[style])
    def add(text,style='body'):story.append(para(text,style))
    def table(rows,widths):
        t=Table([[para(str(x),'cell') for x in row] for row in rows],colWidths=[v*mm for v in widths],repeatRows=1)
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#edf3f6')),
            ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f7f9fa')]),
            ('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
        story.append(t);story.append(Spacer(1,3*mm))
    def image(name,w,h):story.append(Image(str(DATA/name),width=w*mm,height=h*mm))
    def clean_mae(name):return sum(d['full_mae_deg'] for d in s['details'][name][:4])/4
    add('DIANA: stochastic leakage and noise','title')
    add(('Physical-order rerun | frozen weights and parameters | 28 October 2026' if layout else
         'Separate optimisation | frozen mirrored bank | 28 October 2026'),'small')
    add('Purpose and preserved baseline','heading')
    if layout:
        add('Rerun the selected stochastic and deterministic configurations with the '
            'rotationally symmetric physical matrix ordering. Both use the same acoustic '
            'samples as the preceding report. Connectivity, neuronal parameters and '
            'controller timing are unchanged; row addresses, column locations and '
            'physical round-robin order are updated. No optimisation is performed.')
    else:
        add('Replace the probability-one leakage configuration with genuinely LFSR-gated '
        'leakage, while retaining the deterministic setup as an independent archived baseline. '
        'Both networks are tested on the same synthetic acoustic scenes. No new memory weights '
        'are trained in this study.')
    add('The allowed stochastic comparator thresholds are 8192 to 57344, corresponding to '
        'nominal probabilities 0.125 to 0.875. Both zero and probability one are forbidden; '
        'the upper cap also prevents an almost-deterministic endpoint. Each neurone retains '
        'its own nonzero LFSR initial state. A shared recurrence is not assumed to give independent randomness.')
    add('Selected stochastic configuration','heading')
    table([['Parameter','Archived deterministic','New stochastic'],
        ['Thresholds: auditory / internal / output','12 / 3 / 1',f"{p['auditory_threshold']} / {p['hidden_threshold']} / {p['output_threshold']}"],
        ['Common contribution','1',str(p['synaptic_gain'])],
        ['Leak tick','416 us',f"{p['leak_period_ns']/1000:g} us"],
        ['LFSR comparator threshold','65536',str(p['leak_prob'])],
        ['Nominal leak probability','1 (always decays)',f"{p['leak_prob']/65536:.6g}"],
        ['Leak step','1',str(p['leak_step'])],
        ['Shared noise-calibration slope',f"{r['deterministic']['slope']:.6f}",f"{r['stochastic']['slope']:.6f}"]],[65,52,52])
    add('Comparison on 64 matched scenes per condition' if layout else
        'Comparison on 64 new scenes per condition','heading')
    table([['Metric','Deterministic','Stochastic'],
        ['Four clean bands: full-angle MAE',f"{clean_mae('deterministic'):.2f} deg",f"{clean_mae('stochastic'):.2f} deg"],
        ['All eight conditions: full-angle MAE',f"{r['deterministic']['global_mae_deg']:.2f} deg",f"{r['stochastic']['global_mae_deg']:.2f} deg"],
        ['All eight conditions: worst-scene RMSE',f"{r['deterministic']['worst_frequency_rmse_deg']:.2f} deg",f"{r['stochastic']['worst_frequency_rmse_deg']:.2f} deg"],
        ['All-scene 5-deg mean ordering passes',str(r['deterministic']['five_degree_feasible']),str(r['stochastic']['five_degree_feasible'])],
        ['Maximum queue occupancy',str(s['traffic']['deterministic']['max_pending']),str(s['traffic']['stochastic']['max_pending'])],
        ['Maximum queue wait',f"{s['traffic']['deterministic']['max_wait_us']:.2f} us",f"{s['traffic']['stochastic']['max_wait_us']:.2f} us"],
        ['Mean controller busy',f"{100*s['traffic']['deterministic']['mean_busy']:.2f}%",f"{100*s['traffic']['stochastic']['mean_busy']:.2f}%"]],[75,47,47])
    add('The line is B = k theta, with B the raw R-L count over 200 ms. Each model receives '
        'one slope fitted on the same 32 independent clean-noise calibration samples; that '
        'slope is frozen for every band and stress condition. These errors therefore measure '
        'noise-conditioned performance, not reuse of the old 300-Hz calibration. No nonlinear '
        'decoder, frequency-specific gain, offset subtraction or output clipping is used.')
    add(('During the original optimisation, thresholds and contribution were retuned as '
        'well as leakage. Any improvement ' if layout else
        'Thresholds and contribution were retuned as well as leakage. Any improvement ')+
        'compares two complete configurations; it cannot be attributed to stochastic gating alone.','small')
    add(f"{selection['candidates_evaluated']} stochastic candidates were evaluated"+
        (' during the original optimisation. Selection used ' if layout else '. Selection used ')+
        'only clean white/pink bands across the full angular range; background noise and echo '
        'were withheld from parameter selection. The deterministic setup was never an eligible '
        'candidate and was not overwritten.','small')

    story.append(PageBreak())
    if layout:
        add('Physical memory map: rotationally symmetric ordering','heading')
        add('This simulation uses the pictured physical layout, not merely a relabelled figure. '
            'Rows run from aL at address 0 to aR at address 7. Destination pairs run from '
            'OL at the first two columns to OR at the final two columns. Hidden neurones '
            'are ordered N1, N2, N3, N6, N5, N4 on both axes.')
        headers=[para('Source / row','cell')]+[para(f'{name}<br/>{2*j+1}, {2*j+2}','cell')
                    for j,name in enumerate(layout['destinations'])]
        codes={-1:'01',0:'00',1:'10'}
        matrix_style=ParagraphStyle('MatrixCode',parent=styles['code'],fontSize=12,leading=14,alignment=1)
        rows=[headers]+[[para(f'{i}: {name}','cell')]+[Paragraph(codes[v],matrix_style) for v in weights]
                      for i,(name,weights) in enumerate(zip(layout['rows'],layout['weights']))]
        matrix=Table(rows,colWidths=[25*mm]+[18*mm]*8,rowHeights=[12*mm]+[9*mm]*8)
        rules=[('BACKGROUND',(0,0),(-1,0),colors.HexColor('#edf3f6')),
            ('BACKGROUND',(0,1),(0,-1),colors.HexColor('#edf3f6')),
            ('VALIGN',(0,0),(-1,-1),'MIDDLE'),('ALIGN',(1,0),(-1,-1),'CENTER'),
            ('GRID',(0,0),(-1,-1),.6,colors.white),
            ('LINEAFTER',(4,0),(4,-1),1.2,ink),('LINEBELOW',(0,4),(-1,4),1.2,ink)]
        for i,row in enumerate(layout['weights']):
            for j,value in enumerate(row):
                rules.append(('BACKGROUND',(j+1,i+1),(j+1,i+1),
                    colors.HexColor({-1:'#83dcf1',0:'#dddddd',1:'#8bf08b'}[value])))
        matrix.setStyle(TableStyle(rules));story.append(matrix);story.append(Spacer(1,3*mm))
        add('Each cell is written (Exc, Inh): 10 = excitation, 01 = inhibition, '
            '00 = disconnected. Column numbers under each destination are one-based physical '
            'columns; each pair retains Exc first and Inh second. Source addresses are zero-based. '
            'The matrix is exactly invariant under a 180-degree rotation.','small')
        add('Controller mapping and matched rerun','heading')
        add('Auditory spikes enter rows 0 and 7. Internal feedback uses rows 1 through 6 '
            'according to the labels above; OL and OR have no feedback row. Column-pair '
            'readout is mapped explicitly to the corresponding neurone. Logical neurone '
            'identities, role thresholds and individual LFSR states are retained. Oldest-first '
            'service is unchanged; exact timestamp ties use round robin in the new physical '
            'row order, initially pointing to row 0. Thus physical ordering can change service '
            'order for simultaneous spikes.')
        add('No weights or neuronal parameters were optimised again. Both configurations '
            'were rerun using the same 32 calibration samples per clean band and the same '
            '64 test samples per condition as the preceding report. Waveforms, LFSR seeds '
            'and leakage phases are matched. A new global calibration slope is measured '
            'for each configuration under the new layout. These are paired reruns, not '
            'an additional independent validation set.')
        comparison=s['ordering_comparison']
        table([['Configuration','Prior MAE','New-order MAE','Largest mean-count change'],
            *[[name.title(),f"{comparison[name]['prior_mae_deg']:.2f} deg",
               f"{comparison[name]['rerun_mae_deg']:.2f} deg",
               f"{comparison[name]['max_output_mean_change_counts']:.3f} spikes"]
              for name in ['deterministic','stochastic']]],[43,36,38,52])
        add('Mean-count change is the largest absolute change in either output mean '
            'over all 8 conditions and 181 test angles. The network connectivity is '
            'identical after undoing the row/column permutation.','small')
        story.append(PageBreak())
    add('Raw opponent balance with trial error bars','heading')
    image('02_noise_balance_errorbars.png',169,184.4)
    add('<b>Figure 1.</b> Blue: new stochastic setup. Gray dashed: archived deterministic '
        'setup, simulated on the same noise scenes. Neither is an ideal measurement. Orange: '
        'the one shared stochastic calibration line. Curves show 1-degree test means; markers '
        'every 5 degrees have +/-1 sample SD bars of the paired per-trial R-L difference '
        '(ddof=1, n=64). The bars are not standard errors or confidence intervals.','small')
    if layout:
        add('Both curves were recomputed with the physical matrix ordering shown on '
            'the preceding page. "Archived deterministic" identifies the preserved '
            'neuronal parameters; its plotted response is the new-order rerun.','small')
    add('The full sweep is -90 to +90 degrees. Errors and dominance scores omit only '
        '|theta| &lt; 5 degrees. The two channels have matched target intensity and the '
        'bank is exactly mirrored; no output-specific neuronal parameter is introduced.')

    story.append(PageBreak())
    add('Bearing error and robustness by acoustic scene','heading')
    image('03_noise_errors.png',169,107.5)
    add('<b>Figure 2.</b> Same held-out scenes for both models. Each uses its own single '
        'clean-noise calibration slope. All eight cases use the same neuronal parameters '
        'within a model, including the 0-dB and echo stress tests.','small')
    rows=[['Condition','Det. MAE','Stoch. MAE','Stoch. core MAE','Stoch. dominance']]
    for i,(_,label) in enumerate(s['cases']):
        rows.append([label,f"{s['details']['deterministic'][i]['full_mae_deg']:.2f}",
            f"{s['details']['stochastic'][i]['full_mae_deg']:.2f}",
            f"{s['details']['stochastic'][i]['core_mae_deg']:.2f}",
            f"{100*r['stochastic']['trial_dominance_fraction'][i]:.1f}%"])
    table(rows,[65,24,25,28,27])
    add('MAE values are degrees. Full-angle domain: 5-90 degrees on each side. Core: '
        '5-60 degrees on each side. Dominance means that the sign of R-L matches the '
        'source side under one globally fixed slope orientation. Zero-count ties are '
        'not credited as correct dominance.','small')
    reversals=r['stochastic']['five_degree_mean_reversals']
    add('Five-degree mean-curve reversals by scene: '+', '.join(str(v) for v in reversals)+
        '. Nonzero values mean the raw mean response is not strictly monotonic over the '
        'full sweep. SD and angular error must be considered alongside the apparent fit.')

    story.append(PageBreak())
    add('Acoustic construction, controller and reproducibility','heading')
    add('Synthetic waveforms and the binary front end','heading')
    add('Sources are stationary Gaussian noises generated by random complex Fourier '
        'coefficients on a 192-kHz sample grid. White spectra are flat inside 220-440, '
        '220-880 or 440-880 Hz; pink noise has power proportional to 1/f inside 220-880 Hz. '
        'Each source is normalised to unit RMS. There is no spectral power intentionally '
        'placed outside 220-880 Hz.')
    add('The clean ears share the same source waveform. The physical delay is '
        'tau = (0.225 / 343) sin(theta) seconds, rounded to integer nanoseconds. The encoder '
        'restarts a binary Exc pulse train at each positive-going zero crossing, with '
        '12.5 us between pulses while the waveform is positive. Negative portions generate '
        'no raw auditory excitation. This extends the earlier half-wave tone encoder; '
        'no analogue magnitude or four-bit synaptic value enters a neurone.')
    add('For clean scenes, one encoded event train is shifted exactly between ears. '
        'For stress scenes, delayed waveforms are interpolated and mixed before zero-crossing '
        'encoding. Backgrounds are independent between ears, band-limited to 220-880 Hz, '
        'and scaled to constructed 20, 10 or 0 dB RMS SNR. The echo is one amplitude-0.35 '
        'copy, delayed by 3 ms and assigned the opposite arrival angle. This is a stylised '
        'reflection, not a measured room response.')
    add('Training and validation','heading')
    add('Three clean-noise samples per band are used for the coarse search on 15 angles '
        'spanning the full range. Twelve new samples per band select finalists on a 5-degree '
        'grid. Calibration uses 32 further samples per band; the final test uses 64 new '
        'samples per condition on a 1-degree grid. Waveform identities, LFSR seeds and '
        'leakage phases are separated across stages. Target waveforms are matched across '
        'clean and stress conditions for fair paired comparisons.')
    if layout:
        add('The training/development stages above describe the original parameter selection. '
            'This ordering experiment reruns calibration and test only, using those existing '
            'schedules and the selected parameters.','small')
    add('Controller integrity and limits','heading')
    t=s['traffic']['stochastic']
    add(f"The stochastic test serviced every captured source event ({t['source_events']:,} total), "
        f"with maximum queue {t['max_pending']}, maximum wait {t['max_wait_us']:.2f} us and "
        f"mean busy fraction {100*t['mean_busy']:.2f}%. The 6-us settling interval, 50-ns "
        'release hold and event-driven threshold tests are unchanged. Leakage continues '
        'while the controller is idle.')
    if layout:
        add('The simulation retains a 4096-entry queue to detect and measure traffic '
            'without silently dropping events; no change to a 256-entry hardware '
            'capacity is assumed in this rerun.','small')
    add('The worst queue wait exceeds the maximum acoustic ITD of about 656 us. '
        'Capture preserves spikes, but queuing can alter the spacing of downstream valid '
        'updates. Those service delays are included in the simulated response.','small')
    add('These results are controlled synthetic evidence, not real-world acoustic validation. '
        'The front end is sign-based and ideal; level is represented only through its effect '
        'on mixed-waveform crossings. Microphone capture, head shadow, HRTFs, source motion, '
        'measured reverberation, analogue ReRAM variation and RTL timing closure are not tested. '
        'A finite stochastic search does not prove a global optimum.')
    add('Archive and rerun','heading')
    add('Deterministic snapshot: archives/deterministic_12_3_1_416us.tar.gz. It contains '
        'the accepted settings, map, schedules, summaries, source snapshot, report and '
        'a SHA-256 manifest. The working deterministic setup also remains unchanged.','small')
    add('From studies/diana/ternary_six:','small')
    if layout:
        add('OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python rerun_symmetric_order.py<br/>'
            'python report_stochastic_noise.py --data stochastic_noise/symmetric_order','code')
        add('Canonical connectivity SHA-256: '+s['canonical_routing_sha256'],'code')
    else:
        add('OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python optimise_stochastic_noise.py<br/>'
            'python report_stochastic_noise.py','code')
    add('Routing SHA-256: '+s['routing_sha256'],'code')
    add('Engine SHA-256: '+s['engine_sha256'],'code')
    def footer(c,doc):
        c.setStrokeColor(colors.HexColor('#ccd6dd'));c.line(20*mm,17*mm,190*mm,17*mm)
        c.setFillColor(gray);c.setFont('Sans',7.5)
        c.drawString(20*mm,12*mm,'EDF | DIANA | stochastic leakage and synthetic acoustic noise')
        c.drawRightString(190*mm,12*mm,str(doc.page))
    SimpleDocTemplate(str(pdf),pagesize=A4,leftMargin=20*mm,rightMargin=20*mm,
        topMargin=18*mm,bottomMargin=23*mm,title='DIANA stochastic leakage and synthetic-noise study',
        author='EDF project').build(story,onFirstPage=footer,onLaterPages=footer)
    print(pdf)


if __name__=='__main__':main()
