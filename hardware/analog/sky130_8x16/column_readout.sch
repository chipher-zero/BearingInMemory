v {xschem version=3.4.8 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Column path: select, inhibit, read and erase} 0 -120 0 0 0.7 0.7 {}
T {Forward: BL goes to the 10k read load. Reverse: BL goes to BIAS. Disabled: BL follows INHIBIT = selected TE voltage.} 0 -65 0 0 0.28 0.28 {}
C {mux2.sym} 300 250 0 0 {name=XPOLARITY DRIVE="1"}
C {mux2.sym} 600 380 0 0 {name=XMUX DRIVE="1"}
C {devices/res.sym} 100 600 0 0 {name=RLOAD value="10k" m=1}
C {opamp1v8.sym} 1050 480 0 0 {name=XAMP}
C {logic_bridge.sym} 1500 600 0 0 {name=XBIT}
N 190 220 50 220 {lab=LOAD}
N 50 220 50 540 {lab=LOAD}
N 50 540 100 540 {lab=LOAD}
N 100 540 100 570 {lab=LOAD}
C {devices/lab_pin.sym} 100 540 0 0 {name=l1 lab=LOAD}
N 100 630 100 700 {lab=VSS}
C {devices/iopin.sym} 100 700 0 0 {name=port2 lab=VSS}
N 190 250 70 250 {lab=BIAS}
C {devices/iopin.sym} 70 250 0 0 {name=port3 lab=BIAS}
N 190 280 150 280 {lab=ROUTE}
N 150 280 150 320 {lab=ROUTE}
N 150 320 450 320 {lab=ROUTE}
N 450 320 450 350 {lab=ROUTE}
N 450 350 490 350 {lab=ROUTE}
C {devices/lab_pin.sym} 450 320 0 0 {name=l4 lab=ROUTE}
N 490 380 350 380 {lab=INHIBIT}
C {devices/iopin.sym} 350 380 0 0 {name=port5 lab=INHIBIT}
N 490 410 470 410 {lab=BL}
N 470 410 470 510 {lab=BL}
N 470 510 800 510 {lab=BL}
N 800 510 800 450 {lab=BL}
N 800 450 940 450 {lab=BL}
C {devices/iopin.sym} 800 510 0 0 {name=port6 lab=BL}
N 940 480 850 480 {lab=REF}
C {devices/iopin.sym} 850 480 0 0 {name=port7 lab=REF}
N 940 510 920 510 {lab=SENSE}
N 920 510 920 600 {lab=SENSE}
N 920 600 1250 600 {lab=SENSE}
N 1250 600 1250 570 {lab=SENSE}
N 1250 570 1390 570 {lab=SENSE}
C {devices/iopin.sym} 1100 600 0 0 {name=port8 lab=SENSE}
N 1390 600 1350 600 {lab=ENABLE}
N 1350 600 1350 660 {lab=ENABLE}
N 1350 660 1250 660 {lab=ENABLE}
C {devices/iopin.sym} 1250 660 0 0 {name=port9 lab=ENABLE}
N 1390 630 1390 750 {lab=BIT}
N 1390 750 1700 750 {lab=BIT}
C {devices/iopin.sym} 1700 750 0 0 {name=port10 lab=BIT}
N 410 220 470 220 {lab=POL}
C {devices/iopin.sym} 470 220 0 0 {name=port11 lab=POL}
N 710 350 770 350 {lab=CTRL}
C {devices/iopin.sym} 770 350 0 0 {name=port12 lab=CTRL}
N 410 250 455 250 {lab=VDD}
C {devices/lab_pin.sym} 455 250 0 0 {name=l13 lab=VDD}
N 410 280 455 280 {lab=VSS}
C {devices/lab_pin.sym} 455 280 0 0 {name=l14 lab=VSS}
N 710 380 755 380 {lab=VDD}
C {devices/lab_pin.sym} 755 380 0 0 {name=l15 lab=VDD}
N 710 410 755 410 {lab=VSS}
C {devices/lab_pin.sym} 755 410 0 0 {name=l16 lab=VSS}
N 1160 450 1205 450 {lab=VREAD}
C {devices/lab_pin.sym} 1205 450 0 0 {name=l17 lab=VREAD}
N 1160 480 1205 480 {lab=VSS}
C {devices/lab_pin.sym} 1205 480 0 0 {name=l18 lab=VSS}
N 1610 570 1655 570 {lab=VREAD}
C {devices/lab_pin.sym} 1655 570 0 0 {name=l19 lab=VREAD}
N 1610 600 1655 600 {lab=VSS}
C {devices/lab_pin.sym} 1655 600 0 0 {name=l20 lab=VSS}
C {devices/iopin.sym} 70 800 0 0 {name=port21 lab=VDD}
C {devices/iopin.sym} 350 800 0 0 {name=port22 lab=VREAD}
T {SENSE is the transistor op-amp output. BIT is a simulation-only logic decision. Sample only during forward READ.} 70 880 0 0 0.26 0.26 {}
L 4 -100 -180 2100 -180 {}
L 4 2100 -180 2100 1000 {}
L 4 2100 1000 -100 1000 {}
L 4 -100 1000 -100 -180 {}
