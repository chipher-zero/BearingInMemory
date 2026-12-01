v {xschem version=3.4.8 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {SKY130 PMOS-input op-amp / open-loop comparator} 0 -120 0 0 0.7 0.7 {}
T {Actual g5v0d10v5 devices. VDD = 3.3 V. Nominal sizing candidate; not a qualified foundry op-amp macro.} 0 -65 0 0 0.28 0.28 {}
L 4 -100 -160 1250 -160 {}
L 4 1250 -160 1250 850 {}
L 4 1250 850 -100 850 {}
L 4 -100 850 -100 -160 {}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 300 400 0 0 {name=M1 W=20 L=1 nf=1 mult="1" ad=6 as=6 pd=40.6 ps=40.6 nrd=0 nrs=0 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X format="@spiceprefix@name @pinlist sky130_fd_pr__@model L=@L W=@W m=@mult ad=@ad as=@as pd=@pd ps=@ps nrd=@nrd nrs=@nrs"}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 600 400 0 0 {name=M2 W=20 L=1 nf=1 mult="1" ad=6 as=6 pd=40.6 ps=40.6 nrd=0 nrs=0 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X format="@spiceprefix@name @pinlist sky130_fd_pr__@model L=@L W=@W m=@mult ad=@ad as=@as pd=@pd ps=@ps nrd=@nrd nrs=@nrs"}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 300 600 0 0 {name=M3 W=10 L=1 nf=1 mult="1" ad=3 as=3 pd=20.6 ps=20.6 nrd=0 nrs=0 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X format="@spiceprefix@name @pinlist sky130_fd_pr__@model L=@L W=@W m=@mult ad=@ad as=@as pd=@pd ps=@ps nrd=@nrd nrs=@nrs"}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 600 600 0 0 {name=M4 W=10 L=1 nf=1 mult="1" ad=3 as=3 pd=20.6 ps=20.6 nrd=0 nrs=0 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X format="@spiceprefix@name @pinlist sky130_fd_pr__@model L=@L W=@W m=@mult ad=@ad as=@as pd=@pd ps=@ps nrd=@nrd nrs=@nrs"}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 450 180 0 0 {name=M5 W=14 L=1 nf=1 mult="1" ad=4.2 as=4.2 pd=28.6 ps=28.6 nrd=0 nrs=0 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X format="@spiceprefix@name @pinlist sky130_fd_pr__@model L=@L W=@W m=@mult ad=@ad as=@as pd=@pd ps=@ps nrd=@nrd nrs=@nrs"}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 950 600 0 0 {name=M6 W=10 L=1 nf=1 mult="10" ad=3 as=3 pd=20.6 ps=20.6 nrd=0 nrs=0 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X format="@spiceprefix@name @pinlist sky130_fd_pr__@model L=@L W=@W m=@mult ad=@ad as=@as pd=@pd ps=@ps nrd=@nrd nrs=@nrs"}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 950 180 0 0 {name=M7 W=7 L=1 nf=1 mult="10" ad=2.1 as=2.1 pd=14.6 ps=14.6 nrd=0 nrs=0 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X format="@spiceprefix@name @pinlist sky130_fd_pr__@model L=@L W=@W m=@mult ad=@ad as=@as pd=@pd ps=@ps nrd=@nrd nrs=@nrs"}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 100 180 0 0 {name=M8 W=7 L=1 nf=1 mult="1" ad=2.1 as=2.1 pd=14.6 ps=14.6 nrd=0 nrs=0 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X format="@spiceprefix@name @pinlist sky130_fd_pr__@model L=@L W=@W m=@mult ad=@ad as=@as pd=@pd ps=@ps nrd=@nrd nrs=@nrs"}
C {devices/res.sym} 120 500 0 0 {name=RBIAS value="220k" m=1}
C {devices/capa.sym} 800 350 0 0 {name=CC value="500f"}
N 120 100 970 100 {lab=VDD}
N 120 100 120 150 {lab=VDD}
N 470 100 470 150 {lab=VDD}
N 970 100 970 150 {lab=VDD}
N 120 700 970 700 {lab=VSS}
N 120 530 120 700 {lab=VSS}
N 320 630 320 700 {lab=VSS}
N 620 630 620 700 {lab=VSS}
N 970 630 970 700 {lab=VSS}
N 470 210 470 300 {lab=TAIL}
N 320 300 620 300 {lab=TAIL}
N 320 300 320 370 {lab=TAIL}
N 620 300 620 370 {lab=TAIL}
N 320 430 320 570 {lab=N1}
N 620 430 620 570 {lab=N2}
N 320 500 250 500 {lab=N1}
N 250 500 250 600 {lab=N1}
N 250 600 280 600 {lab=N1}
N 250 550 550 550 {lab=N1}
N 550 550 550 600 {lab=N1}
N 550 600 580 600 {lab=N1}
N 620 500 800 500 {lab=N2}
N 800 500 800 600 {lab=N2}
N 800 600 930 600 {lab=N2}
N 120 210 120 470 {lab=BIAS}
N 80 180 60 180 {lab=BIAS}
N 60 180 60 240 {lab=BIAS}
N 60 240 120 240 {lab=BIAS}
N 120 240 400 240 {lab=BIAS}
N 830 180 930 180 {lab=BIAS}
C {devices/lab_pin.sym} 830 180 0 0 {name=l1 lab=BIAS}
N 400 240 400 180 {lab=BIAS}
N 400 180 430 180 {lab=BIAS}
N 970 210 970 570 {lab=OUT}
N 970 400 1120 400 {lab=OUT}
N 620 500 730 500 {lab=N2}
N 730 500 730 280 {lab=N2}
N 730 280 800 280 {lab=N2}
N 800 280 800 320 {lab=N2}
N 800 380 800 400 {lab=OUT}
N 800 400 970 400 {lab=OUT}
N 120 180 220 180 {lab=VDD}
C {devices/lab_pin.sym} 220 180 0 0 {name=l2 lab=VDD}
N 470 180 570 180 {lab=VDD}
C {devices/lab_pin.sym} 570 180 0 0 {name=l3 lab=VDD}
N 970 180 1070 180 {lab=VDD}
C {devices/lab_pin.sym} 1070 180 0 0 {name=l4 lab=VDD}
N 320 400 420 400 {lab=VDD}
C {devices/lab_pin.sym} 420 400 0 0 {name=l5 lab=VDD}
N 620 400 720 400 {lab=VDD}
C {devices/lab_pin.sym} 720 400 0 0 {name=l6 lab=VDD}
N 320 600 420 600 {lab=VSS}
C {devices/lab_pin.sym} 420 600 0 0 {name=l7 lab=VSS}
N 620 600 720 600 {lab=VSS}
C {devices/lab_pin.sym} 720 600 0 0 {name=l8 lab=VSS}
N 970 600 1070 600 {lab=VSS}
C {devices/lab_pin.sym} 1070 600 0 0 {name=l9 lab=VSS}
N 180 400 280 400 {lab=INN}
C {devices/lab_pin.sym} 180 400 0 0 {name=l10 lab=INN}
N 480 400 580 400 {lab=INP}
C {devices/lab_pin.sym} 480 400 0 0 {name=l11 lab=INP}
C {devices/lab_pin.sym} 1120 400 0 0 {name=l12 lab=OUT}
C {devices/lab_pin.sym} 120 100 0 0 {name=l13 lab=VDD}
C {devices/lab_pin.sym} 120 700 0 0 {name=l14 lab=VSS}
C {devices/lab_pin.sym} 320 500 0 0 {name=l15 lab=N1}
C {devices/lab_pin.sym} 620 500 0 0 {name=l16 lab=N2}
C {devices/lab_pin.sym} 470 300 0 0 {name=l17 lab=TAIL}
C {devices/lab_pin.sym} 120 240 0 0 {name=l18 lab=BIAS}
C {devices/iopin.sym} 50 790 0 0 {name=p1 lab=INP}
C {devices/iopin.sym} 270 790 0 0 {name=p2 lab=INN}
C {devices/iopin.sym} 490 790 0 0 {name=p3 lab=OUT}
C {devices/iopin.sym} 710 790 0 0 {name=p4 lab=VDD}
C {devices/iopin.sym} 930 790 0 0 {name=p5 lab=VSS}
