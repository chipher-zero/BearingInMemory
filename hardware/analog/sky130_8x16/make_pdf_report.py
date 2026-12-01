#!/usr/bin/env python3
"""Create a standalone verification PDF with vector plots and schematics.

Use the bundled Python runtime (reportlab, pypdf) and installed Inkscape.
Only presentation copies are recoloured; original schematics are untouched.
"""
from pathlib import Path
import io
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, A3, A2, landscape
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from pypdf import PdfReader, PdfWriter, Transformation

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
REV='drive16_ref20mV'
EVIDENCE=ROOT/'build/sky130_operations'/REV
SCHEMATICS=EVIDENCE.parent
TMP=ROOT/'tmp/pdfs/sky130_report'
DEST=ROOT/'reports/SKY130_8x16_SPICE_Verification.pdf'
AUDIT=json.loads((EVIDENCE/'audit_results.json').read_text())
RESULT=json.loads((EVIDENCE/'results.json').read_text())
ENERGY=json.loads((EVIDENCE/'energy/energy_results.json').read_text())
WAKE=json.loads((EVIDENCE/'wakeup/wakeup_summary.json').read_text()) if (EVIDENCE/'wakeup/wakeup_summary.json').exists() else None
TMP.mkdir(parents=True,exist_ok=True);DEST.parent.mkdir(parents=True,exist_ok=True)
FONT='/usr/share/fonts/truetype/dejavu'
pdfmetrics.registerFont(TTFont('Body',FONT+'/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('Strong',FONT+'/DejaVuSans-Bold.ttf'))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Strong',italic='Body',boldItalic='Strong')
INK=HexColor('#20332d');TEAL=HexColor('#09677a');GRAY=HexColor('#536760')
STYLE=ParagraphStyle('Body',fontName='Body',fontSize=10,leading=15,textColor=INK,spaceAfter=8)
SMALL=ParagraphStyle('Small',parent=STYLE,fontSize=8.5,leading=12)
BIG=ParagraphStyle('Big',parent=STYLE,fontName='Strong',fontSize=18,leading=23)
WRITER=PdfWriter()


def paragraph(c,text,x,y,width,style=STYLE):
    p=Paragraph(text,style);_,h=p.wrap(width,2000);p.drawOn(c,x,y-h);return y-h-9


def header(c,size,title,section):
    w,h=size;c.setFillColor(TEAL);c.rect(0,h-9,w,9,fill=1,stroke=0)
    c.setFillColor(GRAY);c.setFont('Strong',8);c.drawString(36,h-33,'SKY130 8 × 16  |  SPICE VERIFICATION  |  30 OCTOBER 2026')
    c.setFont('Strong',18);c.setFillColor(INK);c.drawString(36,h-62,title)
    c.setFont('Body',8.5);c.setFillColor(GRAY);c.drawString(36,21,section+'  |  '+REV)
    c.drawRightString(w-36,21,str(len(WRITER.pages)+1))


def page(size,title,section):
    stream=io.BytesIO();c=canvas.Canvas(stream,pagesize=size)
    header(c,size,title,section);return stream,c


def finish(stream,c):
    c.showPage();c.save();stream.seek(0);WRITER.add_page(PdfReader(stream).pages[0])


def table(c,rows,x,y,width,colwidths=None):
    cells=[[Paragraph(str(v),SMALL) for v in row] for row in rows]
    t=Table(cells,colWidths=colwidths or [width/len(rows[0])]*len(rows[0]))
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),HexColor('#e2eeea')),
        ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),9),
        ('RIGHTPADDING',(0,0),(-1,-1),9),('TOPPADDING',(0,0),(-1,-1),8),
        ('BOTTOMPADDING',(0,0),(-1,-1),8),('LINEBELOW',(0,0),(-1,-1),.4,HexColor('#d9e2de'))]))
    _,h=t.wrap(width,2000);t.drawOn(c,x,y-h);return y-h-15


def to_vector(name,source,schematic=False,area=None):
    out=TMP/(name+'.svg');text=source.read_text()
    if name=='matrix_readback':
        # Replace imshow's embedded bitmap tiles with equivalent vector cells.
        # This preserves the measured numbers and avoids image-loader failures
        # in the SVG-to-PDF conversion.
        tree=ET.fromstring(text);ns='{http://www.w3.org/2000/svg}'
        observations=RESULT['programmed_matrix']['observations']
        panels=[]
        for phase in ['write_pattern','overwrite_inverse','erase_all']:
            group=[o for o in observations if o['phase']==phase]
            for key in ['expected','observed']:panels.append([o[key] for o in group])
        number=0
        for parent in tree.iter():
            for el in list(parent):
                if el.tag!=ns+'image':continue
                xx=float(el.get('x'));yy=-float(el.get('y'))
                ww=float(el.get('width'));hh=float(el.get('height'))
                group=ET.Element(ns+'g')
                for r in range(8):
                    for col in range(16):
                        ET.SubElement(group,ns+'rect',{'x':str(xx+col*ww/16),
                            'y':str(yy+r*hh/8),'width':str(ww/16+.01),'height':str(hh/8+.01),
                            'fill':'#08306b' if panels[number][r][col] else '#f7fbff'})
                index=list(parent).index(el);parent.remove(el);parent.insert(index,group);number+=1
        assert number==6
        text=ET.tostring(tree,encoding='unicode')
    if schematic:
        palette={'#000000':'#ffffff','#ffffff':'#25323a','#cccccc':'#25323a',
          '#00ddff':'#005e78','#88dd00':'#294d32','#bb2200':'#9a3320',
          '#ffff00':'#704d00','#4f4f4f':'#53636b','#00aaff':'#005e78',
          '#ff0000':'#9b2929','#aaaa00':'#706019'}
        text=re.sub(r'#[a-fA-F0-9]{6}',lambda m:palette.get(m[0].lower(),m[0]),text)
        text=re.sub(r'fill-opacity:\s*[\d.]+','fill-opacity: 1',text)
        tree=ET.fromstring(text)
        if name.startswith('array'):
            # Separate repeated external rail labels from the symbol's own
            # VSS pin text in these magnified presentation copies.
            for el in tree.iter():
                if el.tag.endswith('text') and (el.text or '').strip()=='VSS' and el.get('fill')=='#005e78':
                    m=re.fullmatch(r'translate\(([-\d.]+),\s*([-\d.]+)\)',el.get('transform',''))
                    if m and float(m[1])>60:
                        el.set('transform',f'translate({float(m[1])+4.5}, {float(m[2])+3.5})')
        for el in list(tree):
            if el.tag.endswith('rect') and el.attrib.get('class')=='l0':tree.remove(el)
        if area:
            x,y,w,h=area;tree.set('viewBox',f'{x} {y} {w} {h}')
            tree.set('width',str(w));tree.set('height',str(h))
        text=ET.tostring(tree,encoding='unicode')
    out.write_text(text)
    target=out.with_suffix('.pdf')
    args=['inkscape',str(out),'--export-type=pdf',f'--export-filename={target}',
          '--export-area-page' if area else '--export-area-drawing']
    result=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    if result.returncode:raise RuntimeError(result.stderr)
    return target


def illustration(pdf,size,title,caption,section):
    stream,c=page(size,title,section);w,h=size
    y=paragraph(c,caption,36,h-82,w-72,SMALL)
    c.showPage();c.save();stream.seek(0)
    base=PdfReader(stream).pages[0];source=PdfReader(pdf).pages[0]
    sw=float(source.mediabox.width);sh=float(source.mediabox.height)
    box=(36,46,w-72,y-52)
    scale=min(box[2]/sw,box[3]/sh)
    x=box[0]+(box[2]-sw*scale)/2;yy=box[1]+(box[3]-sh*scale)/2
    source.add_transformation(Transformation().translate(-float(source.mediabox.left),-float(source.mediabox.bottom)))
    base.merge_transformed_page(source,Transformation().scale(scale).translate(x,yy))
    WRITER.add_page(base)


def summary():
    stream,c=page(A4,'Functional verification: PASS','Results and operating conditions')
    w,h=A4;y=h-92
    y=paragraph(c,'128 NMOS-selected ReRAM cells, analogue routing and one transistor-level op-amp comparator per column.',36,y,w-72,BIG)
    y=paragraph(c,'The programmed pattern, inverse overwrite and erase sequence produced <b>384 / 384 correct read decisions</b>. The independent audit also passed E/I mapping, raw op-amp levels, state bounds, unselected-cell retention and native schematic connectivity.',36,y,w-72)
    y=table(c,[['Measured check','Result'],
      ['Write / read / reverse erase','0 → 1 → 0 on an addressed cell in the full array'],
      ['Simultaneous 16-column write','PASS; weakest later read BL = 110.008 mV'],
      ['Initialized checkerboard read','128 / 128 correct, with E/I mapping'],
      ['Programming / inverse overwrite / erase','384 / 384 correct'],
      ['Smallest nominal read input margin','18.098 mV'],
      ['Largest unselected filament change','1.01 × 10<super>-12</super> nm at recorded precision'],
      ['Comparator variation screens','40 / 40 corner cases; 32 / 32 preliminary mismatch samples']],36,y,w-72,[210,w-282])
    y=paragraph(c,'The array simulations use actual SKY130B MOS models at TT / 300 K and a 3.3 V supply. Comparator-only corner screening covers TT/FF/SS/FS/SF, -40/26.85/85/125 °C and 3.0/3.3 V supplies. The 32-seed TT mismatch screen is preliminary and does not establish yield.',36,y,w-72,SMALL)
    paragraph(c,'<b>Scope:</b> schematic-level functional verification. The ReRAM, command buffers and logic bridges remain simulation models. Full-array PVT, statistical yield, physical passives/drivers, extracted layout and tapeout signoff remain separate work.',36,y,w-72,SMALL)
    finish(stream,c)


def operating():
    stream,c=page(A4,'Pulse sequence and circuit corrections','How to inspect the results')
    w,h=A4;y=h-88
    y=table(c,[['Operation','FORWARD','Drive','Flat pulse'],['Write / SET','1','2.0 V','100 µs'],
        ['Erase / RESET','0','2.5 V','100 µs'],['Read','1','0.5 V','50 µs']],36,y,w-72,[160,80,105,w-417])
    y=paragraph(c,'<b>Control convention.</b> SL, EN and FORWARD are 0/1 V command representations. Driver models generate physical 0/3.3 V controls. Change routes at zero drive, allow 20 µs setup, pulse, then return drive to zero before changing selection. Command edges are 100 ns, followed by retained 1 µs filters. The applied voltage is not identical to the voltage across the loaded ReRAM.',36,y,w-72)
    for title,body in [
      ('Bounded ReRAM integration','Replaced the capacitor/conditional-source state approximation, which failed during a 2 V write, with a bounded XSPICE integrator. The rate equation and 3.3-4.9 nm filament limits are retained.'),
      ('TE / BE polarity routing','FORWARD high routes the pulse toward TE. FORWARD low routes the pulse through the column NMOS toward BE and grounds TE. Unselected columns follow the selected TE drive for inhibit; unselected rows are grounded with gates off.'),
      ('Shared drive strength','The global TE mux and eight row muxes use DRIVE=16 to supply sixteen columns. Per-column muxes remain DRIVE=1. The 128 cell selector NMOSs remain unchanged.'),
      ('Comparator reference','A 240 kΩ / 10 kΩ divider produces 20 mV at a 0.5 V read. The original 4.95 mV reference failed 6 of 32 preliminary mismatch samples; the revised reference passed the repeated screen.')]:
        y=paragraph(c,'<b>'+title+'.</b> '+body,36,y,w-72,SMALL)
    y=paragraph(c,'<b>Voltage audit.</b> Applied supplies and commands remain ≤3.3 V. Saved physical nodes span -6.393 mV to 3.300242 V, including a recorded 0.242 mV transient peak above the nominal rail. Numerical state/rate voltages are excluded. This is not complete transistor terminal-stress qualification.',36,y,w-72,SMALL)
    paragraph(c,'<b>Model boundary.</b> The source SLX files and CBRAM_Crossbar repository were not edited. The SPICE port still omits the two Simulink numerical delays; full programming-transient equivalence to SLX has not been proved. Read bits are valid only during READ windows, not during write, erase or route changes.',36,y,w-72,SMALL)
    finish(stream,c)


def energy_results():
    stream,c=page(landscape(A4),'Power and energy per operation','Electrical energy measurements')
    w,h=landscape(A4);y=h-88
    y=paragraph(c,'<b>Nominal TT, 300 K, 3.3 V; all sixteen op-amp comparators remain powered.</b> '
        'Net energy includes the 3.3 V rail and work delivered by every ideal analogue/control output buffer. '
        'These are schematic simulation estimates, not measured silicon or a complete chip supply prediction.',36,y,w-72)
    rows=[['Operation','Cells','Window<br/>µs','Average<br/>mW','Peak<br/>mW','Net energy<br/>nJ','Energy/cell<br/>nJ']]
    operations=ENERGY['operations']
    chosen=[r for r in operations if r['operation']!='Full single-address sequence' and 'checkerboard' not in r['operation']]
    for r in chosen:
        rows.append([r['operation'],r['addressed_cells'],f"{r['duration_s']*1e6:.0f}",
            f"{r['net_average_W']*1e3:.3f}",f"{r['net_peak_W']*1e3:.3f}",
            f"{r['net_energy_J']*1e9:.2f}",f"{r['net_energy_per_addressed_cell_J']*1e9:.2f}"])
    checker=[r for r in operations if 'checkerboard' in r['operation']]
    mean=sum(r['net_energy_J'] for r in checker)/8
    rows.append(['Read 16 mixed HRS/LRS cells<br/>(eight-row mean)',16,'80',f'{mean/80e-6*1e3:.3f}',
        f"{max(r['net_peak_W'] for r in checker)*1e3:.3f}",f'{mean*1e9:.2f}',f'{mean/16*1e9:.2f}'])
    y=table(c,rows,36,y,w-72,[180,45,80,105,105,125,w-712])
    y=paragraph(c,'<b>Window definition.</b> Single-address and all-LRS sixteen-column windows begin at the pulse rise and '
        'include both 100 ns command edges, the flat 100 µs write/erase or 50 µs read, and 9.8 µs recovery. '
        'Address controls are already selected; polarity setup is outside these windows. The mixed-state row read '
        'uses the complete 80 µs scan slot, including row switching, setup and recovery. Its peak is the maximum '
        'over eight slots. Thus its timing overhead differs from the 60 µs read windows.',36,y,w-72,SMALL)
    idle=ENERGY['idle']
    y=paragraph(c,f"<b>Idle baseline:</b> {idle['net_average_W']*1e3:.3f} mW "
        f"({idle['rail_average_W']/3.3*1e3:.3f} mA from VDD), averaged from 5 to 15 µs with zero analogue drive, "
        'R0/C0 selected and forward routing. This is biased idle, not power-down leakage. '
        'No idle subtraction is applied: comparator operating points change with mode, so this baseline cannot '
        'be subtracted indiscriminately from active operations.',36,y,w-72,SMALL)
    assert y>40,y
    finish(stream,c)


def energy_breakdown():
    stream,c=page(A4,'Where the energy goes','Energy components and complete workload')
    w,h=A4;y=h-88
    y=paragraph(c,'The op-amps dominate the present circuit. The cell-only programming energy is a useful device metric, '
        'but it must be reported alongside array and peripheral energy.',36,y,w-72)
    rows=[['Operation','VDD rail<br/>nJ','Ideal analogue<br/>port nJ','All ReRAM<br/>nJ','Op-amps<br/>nJ']]
    chosen=[r for r in ENERGY['operations'] if r['operation'] in ['Write one cell','Erase one cell','Read HRS (before write)',
        'Read LRS','Write 16 cells','Read 16 LRS cells']]
    for r in chosen:
        rows.append([r['operation'],f"{r['rail_energy_J']*1e9:.3f}",f"{r['analog_energy_J']*1e9:.3f}",
            f"{r['cell_energy_J']*1e9:.4f}",f"{r['amp_energy_J']*1e9:.3f}"])
    y=table(c,rows,36,y,w-72,[145,87,100,95,w-499])
    y=paragraph(c,'Op-amp energy is a <b>subset of VDD rail energy</b>; ReRAM dissipation is a subset of electrical '
        'network consumption. These columns must not be added together. Net total = VDD + analogue output work + '
        'control output work. The component CSV retains signed control work, positive supplied energy, returned '
        'energy, load-resistor and reference-divider dissipation. Negative output-port work means energy flows '
        'back into an ideal buffer; it does not establish physical supply energy recovery.',36,y,w-72,SMALL)
    seq=next(r for r in ENERGY['operations'] if r['operation']=='Full single-address sequence')
    y=paragraph(c,f"<b>Complete single-address fixture:</b> {seq['duration_s']*1e6:.0f} µs; "
        f"{seq['net_energy_J']*1e6:.3f} µJ net; {seq['net_average_W']*1e3:.3f} mW average; "
        f"{seq['net_peak_W']*1e3:.3f} mW sampled peak. This includes three reads, one write, one erase, "
        'inter-operation waits and polarity transitions. Row/column selection was established by the DC initial '
        'condition, so its initial charging and supply power-up energy are excluded.',36,y,w-72)
    matrix=ENERGY['matrix_rail_only']
    y=paragraph(c,f"<b>384-decision programmed-matrix workload:</b> {matrix['duration_s']*1e3:.4f} ms; "
        f"{matrix['rail_energy_J']*1e6:.3f} µJ from VDD; {matrix['rail_average_W']*1e3:.3f} mW rail average; "
        f"{matrix['rail_peak_W']*1e3:.3f} mW sampled rail peak. All ReRAM elements dissipate "
        f"{matrix['reram_energy_J']*1e6:.3f} µJ. The original full-matrix trace lacks ideal buffer currents; "
        'its rail figure excludes driver output work and must not be labelled total workload energy.',36,y,w-72)
    paragraph(c,'<b>Normalization:</b> divide by one for a single addressed cell, and by sixteen only for sixteen '
        'simultaneously addressed cells. A 128-cell array does not imply that every single-cell operation can be '
        'divided by 128. Parallel results include shared peripheral energy amortized over the addressed cells.',36,y,w-72,SMALL)
    finish(stream,c)


def energy_method():
    stream,c=page(A4,'Energy method and reproducibility','Measurement boundaries for publication')
    w,h=A4;y=h-88
    y=paragraph(c,'<b>Definitions.</b> SPICE source current is positive into the positive source terminal. '
        'Delivered rail power is P<sub>VDD</sub>(t) = -3.3 × I(VDD). Each ideal output buffer contributes '
        'P<sub>j</sub>(t) = -V<sub>out,j</sub>(t) × I(EBUF<sub>j</sub>). '
        'P<sub>net</sub> is their sum, E = integral P dt, and average power = E / window duration. '
        '1 mW = 10<super>-3</super> W; 1 nJ = 10<super>-9</super> J.',36,y,w-72)
    y=paragraph(c,'<b>Probes.</b> All 34 ideal driver output currents are recorded: one analogue pulse output, '
        'one polarity output, eight cell-gate outputs, eight row-mux control outputs and sixteen column controls. '
        'Sixteen zero-volt series ammeters in disposable op-amp test copies measure their share of VDD. '
        'The saved schematics and electrical model sources are unchanged. Instrumented runs preserve the '
        'single-address 0 → 1 → 0 readback, sixteen-column write readback and 128-bit checkerboard scan.',36,y,w-72)
    y=paragraph(c,'<b>Cell dissipation.</b> For each of the 128 elements, P = V<sub>TE-BE</sub><super>2</super> / '
        'max(10 kΩ, R(V,L)), evaluated from its saved terminal voltages and filament state using the exact BCELL '
        'resistance equation. The thermal BHEAT source uses an unfloored resistance; it is a numerical heating '
        'model and is deliberately excluded from electrical energy totals.',36,y,w-72)
    sensitivity=ENERGY['step_sensitivity']
    de=max(s['net_energy_relative_change'] for s in sensitivity)*100
    dc=max(s['reram_energy_relative_change'] for s in sensitivity)*100
    dp=max(s['peak_power_relative_change'] for s in sensitivity)*100
    y=paragraph(c,f'<b>Numerical check.</b> Integrate nonuniform saved timesteps by trapezoidal quadrature, '
        'interpolating at exact window boundaries. Instrumented traces use a 100 ns maximum step. Repeating '
        f'the single-address cycle at 50 ns changes net window energy by at most {de:.3f}%, '
        f'ReRAM energy by {dc:.3f}%, and sampled peak power by {dp:.3f}%. '
        'This is a limited timestep sensitivity check; parallel/scan peaks have not undergone a separate '
        'step convergence sweep. Peaks are sampled schematic estimates, not a package-current or bandwidth qualification.',36,y,w-72)
    y=paragraph(c,'<b>Not included:</b> transistor implementation and losses of pulse/control drivers, DAC/regulator '
        'efficiency, physical digital logic and output loading, clock/RTL activity, pad/ESD circuits, extracted '
        'interconnect and package parasitics. The RC command filters, ReRAM state integrator and thermal network '
        'are numerical models; their mathematical source work is excluded. No power gating or startup sequence '
        'is simulated. Energy at other PVT corners, mismatch distributions and measured-device calibration remain uncharacterized.',36,y,w-72,SMALL)
    y=paragraph(c,'<b>Evidence and regeneration.</b> In hardware/analog/sky130_8x16: run <b>run_eda.sh python3 measure_energy.py</b>; '
        'repeat array_requested_pulses with <b>--step-ns 50</b>; then run <b>report_energy.py</b> and '
        '<b>make_pdf_report.py</b> with their respective Python dependencies. Results, exact decks, warning-free '
        'logs, sampled currents, per-operation SI-unit CSV and SHA-256 manifest are in '
        '<b>build/sky130_operations/drive16_ref20mV/energy/</b>. Main files: energy_results.json, '
        'operation_energy.csv and energy_manifest.json.',36,y,w-72,SMALL)
    assert y>35,y
    finish(stream,c)


def wakeup_results():
    assert WAKE['passed']
    stream,c=page(A4,'Floating supplies: comparator wake-up','Supply reconnection experiment; no latch')
    w,h=A4;y=h-88
    y=paragraph(c,'<b>Both comparator supply pins disconnect, then reconnect to 3.3 V and ground.</b> '
        'The existing eight-MOS continuous comparator, 220 kΩ bias and 500 fF compensation capacitor are unchanged. '
        'No latch, sample/hold, internal reset or bias reduction is introduced.',36,y,w-72)
    rows=[['Measured case','Latest valid output'],
        ['Discharged initial state, nominal TT',f"{WAKE['nominal_cold']['ready_s']*1e6:.3f} µs"],
        ['Opposite prior decision, nominal TT',f"{WAKE['nominal_retained']['ready_s']*1e6:.3f} µs"],
        ['Worst of 40 isolated corner / temperature / capacitance fixtures',f"{WAKE['corner_worst']['ready_s']*1e6:.3f} µs; SS, -40 °C"],
        ['TT off-time / load / resistance / rail-skew sensitivity sweep',f"{WAKE['sensitivity_worst']['ready_s']*1e6:.3f} µs"],
        ['All sixteen comparators on the actual 8 × 16 array, TT',f"{WAKE['array_worst']['ready_s']*1e6:.3f} µs"]]
    y=table(c,rows,36,y,w-72,[350,w-422])
    y=paragraph(c,'<b>Timing definition.</b> Start at the beginning of the specified 100 ns reconnection edge. '
        'Ready means both supply pins are within 1% of their rails and the correct output is below 0.33 V or '
        'above 2.97 V, remaining valid to the end of the trace with at least 5 µs of observation. '
        'These are saved-sample upper bounds. Standalone HRS/LRS inputs are 1.902/110.008 mV against 20 mV.',36,y,w-72,SMALL)
    y=paragraph(c,'<b>Floating means retained charge.</b> Nominal tests cover discharged startup and same/opposite '
        'prior decisions, with 0 or 10 pF extra rail capacitance. Corner tests cover TT/FF/SS/FS/SF at '
        '-40/26.85/85/125 °C, 3.3 V, opposite prior decisions and both capacitances. Sensitivity tests include '
        '1 ms off time, 1 pF output loading, 100 pF rail capacitance, 100 Ω connections, ±100 ns rail skew and '
        'lower numerical leakage. Halving the isolated maximum timestep to 5 ns changes measured ready '
        f"times by at most {WAKE['max_timestep_ready_change_s']*1e9:.2f} ns.",36,y,w-72,SMALL)
    y=paragraph(c,'<b>Actual array test.</b> Sixteen comparator supplies share floating rails with 160 pF added '
        'capacitance. Disconnect at 5 µs, select the opposite checkerboard row while off, and reconnect at '
        '25 µs. The actual muxes, ReRAM cells, 10 kΩ loads and shared 240 kΩ/10 kΩ reference remain connected. '
        f"Supply pins settle in {WAKE['array_rail_settling_s']*1e6:.3f} µs. Reference reconnection kick reaches "
        f"{WAKE['array_reference_min_V']*1e3:.1f} mV, then recovers within 1% of 20 mV in "
        f"{WAKE['array_reference_settling_1percent_s']*1e6:.3f} µs. All sixteen decisions are correct by "
        f"{WAKE['array_worst']['ready_s']*1e6:.3f} µs. Outputs are invalid during disconnection and startup.",36,y,w-72,SMALL)
    y=paragraph(c,'<b>Interpretation.</b> A <b>1 µs initial wake-up allowance</b> covers these tested cases for the '
        'present comparator. This is conditional on the connection model: 1 Ω on resistance, 1 TΩ off resistance '
        'and a smooth 100 ns conductance edge. Physical header/footer switches, well isolation, extracted loads, '
        'full-array PVT/mismatch and startup-induced read disturb remain unqualified. This experiment measures '
        'reconnection readiness; it does not establish the in-memory computing transfer function or a new '
        'energy-saving implementation.',36,y,w-72,SMALL)
    y=paragraph(c,'<b>Evidence:</b> build/sky130_operations/drive16_ref20mV/wakeup/ contains exact decks, accepted '
        'logs, traces, wakeup_measurements.csv, wakeup_summary.json and wakeup_manifest.json. Run '
        'verify_wakeup.py with nominal, corners, sensitivity or array through run_eda.sh; then report_wakeup.py. '
        'The 61 unique fixtures contain 136 channel measurements; duplicate TT baseline fixtures are counted once.',36,y,w-72,SMALL)
    assert y>35,y
    finish(stream,c)


def main():
    assert AUDIT['passed'] and ENERGY['passed'];summary();operating()
    energy_results();energy_breakdown();energy_method()
    illustration(to_vector('power_energy_cycle',EVIDENCE/'energy/power_energy_cycle.svg'),A3,
      'Power and accumulated energy: full-array cycle',
      'Same R0C0 write/read/erase sequence, with current probes in test copies. Full-scale power includes route-transition peaks; '
      'the expanded panel shows sustained draw. Net electrical power sums VDD and ideal buffer output work. '
      'Accumulated energy includes waits and polarity transitions; it excludes physical driver losses and supply startup.',
      'Measured power and energy')
    illustration(to_vector('measured_cycle',EVIDENCE/'measured_cycle.svg'),A3,
      'Measured full-array write / read / erase cycle',
      'R0C0 addressed; other 127 states monitored. Positive TE-BE writes; negative TE-BE erases. Read decisions are checked near the end of each shaded READ interval. The bit sequence is 0 → 1 → 0. All traces are measured SPICE outputs.',
      'Measured waveforms')
    illustration(to_vector('matrix_readback',EVIDENCE/'matrix_readback.svg'),landscape(A3),
      'All 128 cells: expected and measured readback',
      'All cells start HRS. Actual pulses program a unique pattern, overwrite its inverse and erase all cells. Each row is read after its programming operations. No desired states are injected between phases. All 384 read decisions match.',
      'Complete matrix readback')
    specs=[
      ('cell_1t1r','One 1T1R cell','TE is WL. ReRAM BE is internal D; the NMOS source is BL and its body is VSS. A positive SL turns on the NMOS selector.'),
      ('mux2','Transistor-level analogue mux / demux','CTLR = 3.3 V selects IN0; CTLR = 0 V selects IN1. Six actual PDK MOSFETs form two transmission gates and an inverter. DRIVE controls the parallel multiplicity.'),
      ('column_readout','Column readout and BE erase routing','Forward: BL routes to the 10 kΩ load. Reverse: BL routes to BIAS. Disabled: BL follows INHIBIT. The actual op-amp compares BL against REF; BIT is a behavioural logic interface.'),
      ('opamp1v8','SKY130 1.8 V comparator','Current baseline: 01v8 PMOS input pair, NMOS mirror, second gain stage and 50 fF compensation. VREAD supplies 1.8 V. Historical results elsewhere in this report retain their original circuit conditions.'),
      ('driver_filter','Command filter and driver model','The 1 µs filter and ideal output buffer are simulation models. GAIN=3.3 converts 0/1 V logic commands into physical 0/3.3 V controls; the WL analogue drive uses GAIN=1.')]
    for name,title,caption in specs:
        illustration(to_vector(name,SCHEMATICS/(name+'.svg'),True),landscape(A3),title,caption,'Wired schematic: '+name+'.sch')
    for name,title,caption in [
      ('SKY130_8x16','Complete 8 × 16 hierarchy',
       'Full driver, routing, 128-cell array, sixteen readouts and E/I mapping. This overview retains named control nets. Detailed wired subcircuits are on preceding pages. Zoom this vector page to inspect labels.'),
      ('array_8x16','128-cell array: complete wired buses',
       'Horizontal WL buses feed TE; horizontal SL buses control selector gates; vertical BL buses connect selector sources. Crossings without a junction dot are not connections. Enlarged 4 × 4 sections follow.')]:
        illustration(to_vector(name,SCHEMATICS/(name+'.svg'),True),landscape(A2),title,caption,'Full schematic overview: '+name+'.sch')
    scale=970/6900
    for firstrow in [0,4]:
        for firstcol in [0,4,8,12]:
            left=0 if firstcol==0 else 120+400*firstcol
            right=1685+400*firstcol
            top=150 if firstrow==0 else 1270
            bottom=1285 if firstrow==0 else 2405
            area=(15+(left+100)*scale,154.594+(top+180)*scale,(right-left)*scale,(bottom-top)*scale)
            name=f'array_rows{firstrow}_{firstrow+3}_cols{firstcol}_{firstcol+3}'
            pdf=to_vector(name,SCHEMATICS/'array_8x16.svg',True,area)
            illustration(pdf,landscape(A3),f'Array detail: rows {firstrow}-{firstrow+3}, columns {firstcol}-{firstcol+3}',
              'Enlargement of the actual array schematic, not a separate circuit. XRrCc identifies row r, column c. Horizontal WL/SL and vertical BL buses continue beyond this crop; VSS labels share the body/reference rail.',
              'Array schematic enlargement')
    if WAKE:
        wakeup_results()
        illustration(to_vector('wakeup_waveforms',EVIDENCE/'wakeup/wakeup_waveforms.svg'),A3,
          'Supply reconnection: measured live comparator outputs',
          'Top three panels: all sixteen comparators reconnect on the actual array; representative columns 0 and 1 are shown. '
          'Bottom: slowest isolated screened fixture, SS / -40 °C, opposite prior decisions, intrinsic rail capacitance. '
          'Zero is the start of reconnection; shading marks its 100 ns edge. Dotted levels are 0.33/2.97 V. No latch or reset is present.',
          'Measured comparator wake-up')
    WRITER.add_metadata({'/Title':'SKY130 8x16 SPICE Verification and Schematics',
      '/Author':'EDF project','/Subject':'Functional verification, power and energy, measured waveforms and wired vector schematics',
      '/Keywords':'SKY130, 1T1R, ReRAM, CBRAM, ngspice, xschem, '+REV})
    for number,title in enumerate(['Verification summary','Pulse sequence and corrections',
        'Power and energy per operation','Energy breakdown and workload','Energy measurement method','Power and energy waveforms',
        'Measured waveforms','Matrix readback','1T1R cell','Transistor mux',
        'Column readout','Op-amp comparator','Command driver','Complete hierarchy',
        'Complete array','Rows 0-3, columns 0-3','Rows 0-3, columns 4-7',
        'Rows 0-3, columns 8-11','Rows 0-3, columns 12-15',
        'Rows 4-7, columns 0-3','Rows 4-7, columns 4-7',
        'Rows 4-7, columns 8-11','Rows 4-7, columns 12-15']):
        WRITER.add_outline_item(title,number)
    if WAKE:
        WRITER.add_outline_item('Floating supplies: comparator wake-up',23)
        WRITER.add_outline_item('Supply reconnection waveforms',24)
    with DEST.open('wb') as out:WRITER.write(out)
    print(f'{DEST}\n{len(WRITER.pages)} pages; {DEST.stat().st_size:,} bytes')


if __name__=='__main__':main()
