v {xschem version=3.4.8 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Analogue 2:1 mux / demux: two transmission gates} 0 -120 0 0 0.7 0.7 {}
T {CTLR = 3.3 V selects IN0. CTLR = 0 V selects IN1. Both signal directions are supported.} 0 -65 0 0 0.28 0.28 {}
T {NMOS W/L = 10/0.5 um; PMOS = 7/0.5 um. All multiplicities = DRIVE: 1 per column, 16 on shared TE/rows.} 30 0 0 0 0.26 0.26 {}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 450 520 3 0 {name=M1 W=10 L=0.5 nf=1 mult="\{DRIVE\}" ad=3 as=3 pd=20.6 ps=20.6 nrd=0 nrs=0 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X format="@spiceprefix@name @pinlist sky130_fd_pr__@model L=@L W=@W m=@mult ad=@ad as=@as pd=@pd ps=@ps nrd=@nrd nrs=@nrs" hide_texts=true}
T {XM1 (NMOS)} 495 480 0 0 0.26 0.26 {}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 450 180 1 0 {name=M4 W=7 L=0.5 nf=1 mult="\{DRIVE\}" ad=2.1 as=2.1 pd=14.6 ps=14.6 nrd=0 nrs=0 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X format="@spiceprefix@name @pinlist sky130_fd_pr__@model L=@L W=@W m=@mult ad=@ad as=@as pd=@pd ps=@ps nrd=@nrd nrs=@nrs" hide_texts=true}
T {XM4 (PMOS)} 495 140 0 0 0.26 0.26 {}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 450 1220 3 0 {name=M2 W=10 L=0.5 nf=1 mult="\{DRIVE\}" ad=3 as=3 pd=20.6 ps=20.6 nrd=0 nrs=0 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X format="@spiceprefix@name @pinlist sky130_fd_pr__@model L=@L W=@W m=@mult ad=@ad as=@as pd=@pd ps=@ps nrd=@nrd nrs=@nrs" hide_texts=true}
T {XM2 (NMOS)} 495 1180 0 0 0.26 0.26 {}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 450 880 1 0 {name=M5 W=7 L=0.5 nf=1 mult="\{DRIVE\}" ad=2.1 as=2.1 pd=14.6 ps=14.6 nrd=0 nrs=0 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X format="@spiceprefix@name @pinlist sky130_fd_pr__@model L=@L W=@W m=@mult ad=@ad as=@as pd=@pd ps=@ps nrd=@nrd nrs=@nrs" hide_texts=true}
T {XM5 (PMOS)} 495 840 0 0 0.26 0.26 {}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1100 900 0 0 {name=M3 W=10 L=0.5 nf=1 mult="\{DRIVE\}" ad=3 as=3 pd=20.6 ps=20.6 nrd=0 nrs=0 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X format="@spiceprefix@name @pinlist sky130_fd_pr__@model L=@L W=@W m=@mult ad=@ad as=@as pd=@pd ps=@ps nrd=@nrd nrs=@nrs" hide_texts=true}
T {XM3 (NMOS)} 1145 860 0 0 0.26 0.26 {}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1100 500 0 0 {name=M6 W=7 L=0.5 nf=1 mult="\{DRIVE\}" ad=2.1 as=2.1 pd=14.6 ps=14.6 nrd=0 nrs=0 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X format="@spiceprefix@name @pinlist sky130_fd_pr__@model L=@L W=@W m=@mult ad=@ad as=@as pd=@pd ps=@ps nrd=@nrd nrs=@nrs" hide_texts=true}
T {XM6 (PMOS)} 1145 460 0 0 0.26 0.26 {}
N 150 350 350 350 {lab=IN0}
N 350 350 350 200 {lab=IN0}
N 350 200 420 200 {lab=IN0}
N 350 350 350 500 {lab=IN0}
N 350 500 420 500 {lab=IN0}
C {devices/iopin.sym} 150 350 0 0 {name=port1 lab=IN0}
N 480 200 550 200 {lab=OUT}
N 550 200 550 500 {lab=OUT}
N 550 500 480 500 {lab=OUT}
N 550 350 800 350 {lab=OUT}
N 150 1050 350 1050 {lab=IN1}
N 350 1050 350 900 {lab=IN1}
N 350 900 420 900 {lab=IN1}
N 350 1050 350 1200 {lab=IN1}
N 350 1200 420 1200 {lab=IN1}
C {devices/iopin.sym} 150 1050 0 0 {name=port2 lab=IN1}
N 480 900 550 900 {lab=OUT}
N 550 900 550 1200 {lab=OUT}
N 550 1200 480 1200 {lab=OUT}
N 550 1050 800 1050 {lab=OUT}
N 800 350 800 1050 {lab=OUT}
N 800 700 900 700 {lab=OUT}
C {devices/iopin.sym} 900 700 0 0 {name=port3 lab=OUT}
N 450 160 450 110 {lab=N7}
C {devices/lab_pin.sym} 450 110 0 0 {name=l4 lab=N7}
N 450 540 450 590 {lab=CTLR}
C {devices/lab_pin.sym} 450 590 0 0 {name=l5 lab=CTLR}
N 450 860 450 810 {lab=CTLR}
C {devices/lab_pin.sym} 450 810 0 0 {name=l6 lab=CTLR}
N 450 1240 450 1290 {lab=N7}
C {devices/lab_pin.sym} 450 1290 0 0 {name=l7 lab=N7}
N 450 200 450 240 {lab=VDD}
N 450 240 370 240 {lab=VDD}
C {devices/lab_pin.sym} 370 240 0 0 {name=l8 lab=VDD}
N 450 500 450 460 {lab=VSS}
N 450 460 370 460 {lab=VSS}
C {devices/lab_pin.sym} 370 460 0 0 {name=l9 lab=VSS}
N 450 900 450 940 {lab=VDD}
N 450 940 370 940 {lab=VDD}
C {devices/lab_pin.sym} 370 940 0 0 {name=l10 lab=VDD}
N 450 1200 450 1160 {lab=VSS}
N 450 1160 370 1160 {lab=VSS}
C {devices/lab_pin.sym} 370 1160 0 0 {name=l11 lab=VSS}
N 1120 530 1120 870 {lab=N7}
C {devices/lab_pin.sym} 1120 700 0 0 {name=l12 lab=N7}
N 1080 500 1000 500 {lab=CTLR}
N 1000 500 1000 900 {lab=CTLR}
N 1000 900 1080 900 {lab=CTLR}
N 1000 700 940 700 {lab=CTLR}
N 940 700 940 800 {lab=CTLR}
C {devices/iopin.sym} 940 800 0 0 {name=port13 lab=CTLR}
N 1120 470 1120 400 {lab=VDD}
C {devices/iopin.sym} 1120 400 0 0 {name=port14 lab=VDD}
N 1120 930 1120 1000 {lab=VSS}
C {devices/iopin.sym} 1120 1000 0 0 {name=port15 lab=VSS}
N 1120 500 1200 500 {lab=VDD}
C {devices/lab_pin.sym} 1200 500 0 0 {name=l16 lab=VDD}
N 1120 900 1200 900 {lab=VSS}
C {devices/lab_pin.sym} 1200 900 0 0 {name=l17 lab=VSS}
T {The inverter produces N7 = NOT CTLR.
Power/body labels are shared rails.} 920 1150 0 0 0.26 0.26 {}
L 4 -100 -180 1550 -180 {}
L 4 1550 -180 1550 1400 {}
L 4 1550 1400 -100 1400 {}
L 4 -100 1400 -100 -180 {}
