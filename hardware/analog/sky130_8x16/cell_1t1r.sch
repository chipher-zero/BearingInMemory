v {xschem version=3.4.8 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {One 1T1R cell: follow the wires} 0 -120 0 0 0.7 0.7 {}
T {TE = WL; ReRAM BE = internal D; NMOS source = column BL. Body is tied to VSS.} 0 -65 0 0 0.28 0.28 {}
C {reram_slx_continuous.sym} 300 180 0 0 {name=XMEM Linit="\{Linit\}" Tinit="\{Tinit\}" Tamb="\{Tamb\}"}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 300 420 0 0 {name=SEL W=10 L=0.5 nf=1 mult="1" ad=3 as=3 pd=20.6 ps=20.6 nrd=0 nrs=0 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X format="@spiceprefix@name @pinlist sky130_fd_pr__@model L=@L W=@W m=@mult ad=@ad as=@as pd=@pd ps=@ps nrd=@nrd nrs=@nrs"}
N 70 165 190 165 {lab=WL}
C {devices/iopin.sym} 70 165 0 0 {name=port1 lab=WL}
N 190 195 160 195 {lab=D}
N 160 195 160 320 {lab=D}
N 160 320 320 320 {lab=D}
N 320 320 320 390 {lab=D}
C {devices/lab_pin.sym} 320 340 0 0 {name=l2 lab=D}
N 70 420 280 420 {lab=SL}
C {devices/iopin.sym} 70 420 0 0 {name=port3 lab=SL}
N 320 450 320 540 {lab=BL}
N 320 540 620 540 {lab=BL}
C {devices/iopin.sym} 620 540 0 0 {name=port4 lab=BL}
N 410 165 500 165 {lab=VSS}
C {devices/lab_pin.sym} 500 165 0 0 {name=l5 lab=VSS}
N 320 420 500 420 {lab=VSS}
C {devices/lab_pin.sym} 500 420 0 0 {name=l6 lab=VSS}
C {devices/iopin.sym} 70 620 0 0 {name=port7 lab=VSS}
T {Forward write/read: TE > BE. Erase: BE > TE. SL is only the selector gate.} 70 690 0 0 0.26 0.26 {}
L 4 -100 -180 1500 -180 {}
L 4 1500 -180 1500 780 {}
L 4 1500 780 -100 780 {}
L 4 -100 780 -100 -180 {}
