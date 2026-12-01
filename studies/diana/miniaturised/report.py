"""Render the completed miniature-model rerun as comparison plots and a PDF.

Use --plots-only with the simulation Python and --pdf-only with the bundled
PDF runtime when Matplotlib and ReportLab are installed in different runtimes.
"""
import argparse
import csv
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
CASES=[('low_white','White noise, 220-440 Hz'),('full_white','White noise, 220-880 Hz'),
       ('high_white','White noise, 440-880 Hz'),('full_pink','Pink noise, 220-880 Hz'),
       ('snr20','Low-band target + 20 dB background'),('snr10','Low-band target + 10 dB background'),
       ('snr0','Low-band target + 0 dB background'),('echo','Low-band target + opposite-side echo')]


def plots(summary,rows):
    import os
    import tempfile
    os.environ.setdefault('MPLCONFIGDIR',str(Path(tempfile.gettempdir())/'edf_miniaturised_matplotlib'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,
        'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,
        'grid.alpha':.16,'savefig.facecolor':'white'})
    lookup={(int(r['lfsr_bits']),r['case'],float(r['angle_deg'])):r for r in rows}
    angles=np.asarray(summary['angles_deg']);markers=np.arange(0,len(angles),5)
    def values(bits,case,field):
        return np.asarray([float(lookup[bits,case,float(a)][field]) for a in angles])
    fig,axes=plt.subplots(4,2,figsize=(10.5,12.4),sharex=True,layout='constrained')
    for i,(case,label) in enumerate(CASES):
        ax=axes.ravel()[i]
        for field,sd,name,color in [('left_mean','left_sd','Left','#ce672c'),
                                   ('right_mean','right_sd','Right','#11799b')]:
            new=values(8,case,field);old=values(16,case,field)
            ax.plot(angles,old,color=color,ls='--',lw=1,alpha=.65,label=name+' original 16/16')
            ax.plot(angles,new,color=color,lw=1.35,label=name+' miniature 6/8')
            spread=values(8,case,sd)
            ax.fill_between(angles,np.maximum(0,new-spread),new+spread,color=color,alpha=.10)
        ax.set(title=label,ylabel='Output spikes / 200 ms')
    axes[0,0].legend(fontsize=6.5,ncols=2)
    for ax in axes[-1]:ax.set_xlabel('Source angle (degrees)')
    fig.suptitle('Output counts: original and miniaturised neurones\n'
                 'Same 64 acoustic trials per condition; shading is miniature +/-1 trial SD',fontsize=12)
    fig.savefig(ROOT/'01_output_counts.png',dpi=170);plt.close(fig)

    fig,axes=plt.subplots(4,2,figsize=(10.5,12.4),sharex=True,layout='constrained')
    for i,(case,label) in enumerate(CASES):
        ax=axes.ravel()[i]
        ax.plot(angles,values(16,case,'balance_mean'),color='#687581',ls='--',lw=1.3,label='Original 16/16')
        mean=values(8,case,'balance_mean')
        ax.plot(angles,mean,color='#147b9b',lw=1.4,label='Miniature 6/8')
        ax.errorbar(angles[markers],mean[markers],yerr=values(8,case,'balance_sd')[markers],
                    fmt='o',ms=1.8,color='#147b9b',elinewidth=.55,capsize=1.4,alpha=.8)
        ax.plot(angles,summary['slopes'][1]*angles,color='#cf7833',lw=.8,label='Miniature calibration')
        ax.axhline(0,color='#999',lw=.5);ax.axvline(0,color='#999',lw=.5)
        ax.set(title=label,ylabel='R - L spikes / 200 ms')
    axes[0,0].legend(fontsize=7)
    for ax in axes[-1]:ax.set_xlabel('Source angle (degrees)')
    fig.suptitle('Opponent balance is preserved at the application level\n'
                 'Markers every 5 degrees; bars are +/-1 trial SD, n=64 (not confidence intervals)',fontsize=12)
    fig.savefig(ROOT/'02_balance_comparison.png',dpi=170);plt.close(fig)

    fig,axes=plt.subplots(4,2,figsize=(10.5,12.4),sharex=True,layout='constrained')
    for i,(case,label) in enumerate(CASES):
        ax=axes.ravel()[i]
        delta=values(8,case,'balance_mean')-values(16,case,'balance_mean')
        ax.plot(angles,delta,color='#946635',lw=1)
        ax.axhline(0,color='#687581',ls='--',lw=.9)
        ax.set(title=label,ylabel='Change in mean R - L count')
    for ax in axes[-1]:ax.set_xlabel('Source angle (degrees)')
    fig.suptitle('What changes: miniature minus original mean balance\n'
                 'Differences of matched 64-trial means; these are spike counts, not angular errors',fontsize=12)
    fig.savefig(ROOT/'03_mean_balance_changes.png',dpi=170);plt.close(fig)


def pdf(summary):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,TableStyle,Image,Spacer,PageBreak
    for name,file in [('Sans','DejaVuSans.ttf'),('Sans-Bold','DejaVuSans-Bold.ttf')]:
        pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file))
    pdfmetrics.registerFontFamily('Sans',normal='Sans',bold='Sans-Bold',italic='Sans',boldItalic='Sans-Bold')
    ink=colors.HexColor('#243444');blue=colors.HexColor('#145779')
    styles=dict(title=ParagraphStyle('Title',fontName='Sans-Bold',fontSize=19,leading=23,textColor=ink,spaceAfter=4*mm),
        heading=ParagraphStyle('Heading',fontName='Sans-Bold',fontSize=11,leading=15,textColor=blue,spaceAfter=3*mm),
        body=ParagraphStyle('Body',fontName='Sans',fontSize=8.4,leading=11.4,textColor=ink,spaceAfter=3*mm),
        small=ParagraphStyle('Small',fontName='Sans',fontSize=7.2,leading=9.7,textColor=colors.HexColor('#63727e'),spaceAfter=2*mm),
        cell=ParagraphStyle('Cell',fontName='Sans',fontSize=7.3,leading=9.3,textColor=ink))
    story=[]
    def p(text,style='body'):return Paragraph(text,styles[style])
    def add(text,style='body'):story.append(p(text,style))
    def table(rows,widths):
        t=Table([[p(str(x),'cell') for x in row] for row in rows],colWidths=[w*mm for w in widths],repeatRows=1)
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#edf3f6')),
            ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f7f9fa')]),
            ('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
        story.extend([t,Spacer(1,3*mm)])
    old,new=summary['results'];t0,t1=summary['traffic']
    add('DIANA: miniaturised-state rerun','title')
    add('6-bit membrane + 8-bit LFSR | final physical-order protocol | 29 October 2026','small')
    add('The bearing response is preserved to within the observed trial variation. '
        'The original 16-bit membrane/16-bit LFSR run is reproduced alongside the explicitly '
        'bounded miniature model. Every miniature membrane write is range-checked before '
        'signed-six-bit encoding. No membrane or intermediate overflow occurred.')
    table([['Metric','Original 16/16','Miniature 6/8'],
        ['Full-angle MAE',f"{old['global_mae_deg']:.6f} deg",f"{new['global_mae_deg']:.6f} deg"],
        ['Full-angle RMSE',f"{old['global_rmse_deg']:.6f} deg",f"{new['global_rmse_deg']:.6f} deg"],
        ['Shared calibration slope',f"{summary['slopes'][0]:.6f}",f"{summary['slopes'][1]:.6f}"],
        ['Maximum queue / wait',f"{t0['max_pending']} / {t0['max_wait_us']:.2f} us",f"{t1['max_pending']} / {t1['max_wait_us']:.2f} us"],
        ['Captured events serviced',f"{t0['source_events']:,} / all",f"{t1['source_events']:,} / all"]],[69,50,50])
    delta=summary['paired_mae_delta_deg'];lo,hi=summary['paired_waveform_bootstrap_95pct_ci_deg']
    add(f'The paired mean MAE change is {delta:+.6f} degree. Its conditional waveform-bootstrap '
        f'95% interval is [{lo:+.6f}, {hi:+.6f}] degree. This small change is not evidence of an accuracy improvement. '
        'Raw spike sequences differ because the shorter LFSR repeats every 79.56 ms.','small')
    add('Error by acoustic condition','heading')
    table([['Condition','Original MAE','Miniature MAE','Change'],*[
        [label,f"{old['per_frequency_mae_deg'][i]:.3f}",f"{new['per_frequency_mae_deg'][i]:.3f}",
         f"{summary['per_condition_mae_delta_deg'][i]:+.3f}"] for i,(_,label) in enumerate(CASES)]],[81,30,32,26])
    add('All errors above are degrees, over |theta| = 5-90 degrees. Parameters remain thresholds '
        '3/7/2, gain 2, floor -16, step 1 and 312-us leak ticks; only state widths and the scaled '
        '8-bit leak comparator (224) change. The 8-by-16 physical map and 6-us settle/50-ns hold '
        'controller timing are unchanged.','small')
    add('Same 32 calibration waveforms per clean band, 64 test waveforms per condition, and 181 '
        'test angles as yesterday. Each configuration receives its own single clean calibration '
        'slope. This is a matched rerun of existing schedules, not a new independent validation set. '
        'The bootstrap resamples whole matched waveform identities; calibration uncertainty is excluded.','small')

    for title,file,caption in [
        ('Output spike counts','01_output_counts.png',
         'Solid lines: explicitly bounded miniature model. Dashed lines: original model. '
         'Colours identify left/right output. Shading is miniature +/-1 sample SD across 64 trials, '
         'not a confidence interval. Both configurations were recomputed.'),
        ('Opponent balance and trial variation','02_balance_comparison.png',
         'The raw R-L count curves retain their overall response. Miniature markers every 5 degrees '
         'show +/-1 sample SD (ddof=1, n=64); the orange line is its single calibration fit. '
         'Neither curve is strictly monotonic everywhere; miniaturisation does not remove the '
         'original nonlinearities or establish precise single-window bearing discrimination.'),
        ('Differences visible at a smaller scale','03_mean_balance_changes.png',
         'Each curve is miniature minus original mean R-L count for the same 64 acoustic trials. '
         'These count differences expose changes hidden by overlapping main curves; they are not '
         'angular errors or uncertainty intervals. Every captured source event was serviced in both runs.')]:
        story.append(PageBreak())
        add(title,'heading')
        story.append(Image(str(ROOT/file),width=169*mm,height=199.6*mm))
        add(caption,'small')
        if file=='03_mean_balance_changes.png':
            add('Reproduce from EDF: studies/diana/miniaturised/rerun.py --workers 6, then '
                'studies/diana/miniaturised/report.py. The directory retains the exact protocol, '
                'summary, source hashes and angular means/SD. Full per-trial arrays are not retained. '
                'Synthetic simulation does not establish microphone performance, physical crossbar '
                'behaviour or RTL timing closure.','small')
    out=ROOT/'output/pdf/diana_miniaturised_rerun.pdf';out.parent.mkdir(parents=True,exist_ok=True)
    doc=SimpleDocTemplate(str(out),pagesize=A4,leftMargin=20*mm,rightMargin=20*mm,topMargin=16*mm,bottomMargin=17*mm,
        title='DIANA: miniaturised-state physical-order rerun',author='EDF project')
    def footer(canvas,doc):
        canvas.setFont('Sans',7);canvas.setFillColor(colors.HexColor('#63727e'))
        canvas.drawString(20*mm,9*mm,'EDF | Miniaturised DIANA | matched physical-order rerun')
        canvas.drawRightString(190*mm,9*mm,str(doc.page))
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    print(out)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--plots-only',action='store_true')
    group.add_argument('--pdf-only',action='store_true')
    args=parser.parse_args()
    summary=json.loads((ROOT/'summary.json').read_text())
    with (ROOT/'angular_summary.csv').open(newline='') as f:rows=list(csv.DictReader(f))
    if not args.pdf_only:plots(summary,rows)
    if not args.plots_only:pdf(summary)


if __name__=='__main__':main()
