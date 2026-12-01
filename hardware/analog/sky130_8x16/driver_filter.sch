v {xschem version=3.4.8 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {driver_filter} 0 -120 0 0 0.7 0.7 {}
T {5 V SKY130 MOS families; supply and control high 3.3 V.} 0 -65 0 0 0.28 0.28 {}
C {bvoltage.sym} 150 180 0 0 {name=BCMD value="\{GAIN*V(IN,VSS)\}"}
N 40 180 -15 180 {lab=CMD}
C {devices/lab_pin.sym} -15 180 0 0 {name=l1 lab=CMD}
N 260 180 325 180 {lab=VSS}
C {devices/lab_pin.sym} 325 180 0 0 {name=l2 lab=VSS}
C {devices/res.sym} 750 180 0 0 {name=RF value="1k" m=1}
N 750 150 695 150 {lab=CMD}
C {devices/lab_pin.sym} 695 150 0 0 {name=l3 lab=CMD}
N 750 210 815 210 {lab=FILT}
C {devices/lab_pin.sym} 815 210 0 0 {name=l4 lab=FILT}
C {devices/capa.sym} 150 460 0 0 {name=CF value="\{TAU/1k\}"}
N 150 430 95 430 {lab=FILT}
C {devices/lab_pin.sym} 95 430 0 0 {name=l5 lab=FILT}
N 150 490 215 490 {lab=VSS}
C {devices/lab_pin.sym} 215 490 0 0 {name=l6 lab=VSS}
C {ebuffer.sym} 750 460 0 0 {name=EBUF value="1"}
N 640 445 585 445 {lab=OUT}
C {devices/lab_pin.sym} 585 445 0 0 {name=l7 lab=OUT}
N 640 475 585 475 {lab=VSS}
C {devices/lab_pin.sym} 585 475 0 0 {name=l8 lab=VSS}
N 860 445 925 445 {lab=FILT}
C {devices/lab_pin.sym} 925 445 0 0 {name=l9 lab=FILT}
N 860 475 925 475 {lab=VSS}
C {devices/lab_pin.sym} 925 475 0 0 {name=l10 lab=VSS}
C {devices/iopin.sym} 0 850 0 0 {name=p1 lab=IN}
C {devices/iopin.sym} 220 850 0 0 {name=p2 lab=OUT}
C {devices/iopin.sym} 440 850 0 0 {name=p3 lab=VSS}
L 4 -220 -170 1200 -170 {}
L 4 1200 -170 1200 1100 {}
L 4 1200 1100 -220 1100 {}
L 4 -220 1100 -220 -170 {}
