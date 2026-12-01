v {xschem version=3.4.8 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {8 x 16 array: visible word, selector and bit-line buses} 0 -120 0 0 0.7 0.7 {}
T {Horizontal WL = cell TE; horizontal SL = selector gates; vertical BL = selector sources. Crossings without a dot are not junctions.} 0 -65 0 0 0.28 0.28 {}
N 30 200 6500 200 {lab=WL0}
C {devices/iopin.sym} 30 200 0 0 {name=port1 lab=WL0}
N 30 420 6500 420 {lab=SL0}
C {devices/iopin.sym} 30 420 0 0 {name=port2 lab=SL0}
C {cell_1t1r.sym} 300 300 0 0 {name=XR0C0 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 190 285 150 285 {lab=WL0}
N 150 285 150 200 {lab=WL0}
N 190 315 170 315 {lab=SL0}
N 170 315 170 420 {lab=SL0}
N 410 285 460 285 {lab=BL0}
N 410 315 435 315 {lab=VSS}
C {devices/lab_pin.sym} 435 315 0 0 {name=l3 lab=VSS}
C {cell_1t1r.sym} 700 300 0 0 {name=XR0C1 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 590 285 550 285 {lab=WL0}
N 550 285 550 200 {lab=WL0}
N 590 315 570 315 {lab=SL0}
N 570 315 570 420 {lab=SL0}
N 810 285 860 285 {lab=BL1}
N 810 315 835 315 {lab=VSS}
C {devices/lab_pin.sym} 835 315 0 0 {name=l4 lab=VSS}
C {cell_1t1r.sym} 1100 300 0 0 {name=XR0C2 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 990 285 950 285 {lab=WL0}
N 950 285 950 200 {lab=WL0}
N 990 315 970 315 {lab=SL0}
N 970 315 970 420 {lab=SL0}
N 1210 285 1260 285 {lab=BL2}
N 1210 315 1235 315 {lab=VSS}
C {devices/lab_pin.sym} 1235 315 0 0 {name=l5 lab=VSS}
C {cell_1t1r.sym} 1500 300 0 0 {name=XR0C3 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 1390 285 1350 285 {lab=WL0}
N 1350 285 1350 200 {lab=WL0}
N 1390 315 1370 315 {lab=SL0}
N 1370 315 1370 420 {lab=SL0}
N 1610 285 1660 285 {lab=BL3}
N 1610 315 1635 315 {lab=VSS}
C {devices/lab_pin.sym} 1635 315 0 0 {name=l6 lab=VSS}
C {cell_1t1r.sym} 1900 300 0 0 {name=XR0C4 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 1790 285 1750 285 {lab=WL0}
N 1750 285 1750 200 {lab=WL0}
N 1790 315 1770 315 {lab=SL0}
N 1770 315 1770 420 {lab=SL0}
N 2010 285 2060 285 {lab=BL4}
N 2010 315 2035 315 {lab=VSS}
C {devices/lab_pin.sym} 2035 315 0 0 {name=l7 lab=VSS}
C {cell_1t1r.sym} 2300 300 0 0 {name=XR0C5 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2190 285 2150 285 {lab=WL0}
N 2150 285 2150 200 {lab=WL0}
N 2190 315 2170 315 {lab=SL0}
N 2170 315 2170 420 {lab=SL0}
N 2410 285 2460 285 {lab=BL5}
N 2410 315 2435 315 {lab=VSS}
C {devices/lab_pin.sym} 2435 315 0 0 {name=l8 lab=VSS}
C {cell_1t1r.sym} 2700 300 0 0 {name=XR0C6 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2590 285 2550 285 {lab=WL0}
N 2550 285 2550 200 {lab=WL0}
N 2590 315 2570 315 {lab=SL0}
N 2570 315 2570 420 {lab=SL0}
N 2810 285 2860 285 {lab=BL6}
N 2810 315 2835 315 {lab=VSS}
C {devices/lab_pin.sym} 2835 315 0 0 {name=l9 lab=VSS}
C {cell_1t1r.sym} 3100 300 0 0 {name=XR0C7 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2990 285 2950 285 {lab=WL0}
N 2950 285 2950 200 {lab=WL0}
N 2990 315 2970 315 {lab=SL0}
N 2970 315 2970 420 {lab=SL0}
N 3210 285 3260 285 {lab=BL7}
N 3210 315 3235 315 {lab=VSS}
C {devices/lab_pin.sym} 3235 315 0 0 {name=l10 lab=VSS}
C {cell_1t1r.sym} 3500 300 0 0 {name=XR0C8 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 3390 285 3350 285 {lab=WL0}
N 3350 285 3350 200 {lab=WL0}
N 3390 315 3370 315 {lab=SL0}
N 3370 315 3370 420 {lab=SL0}
N 3610 285 3660 285 {lab=BL8}
N 3610 315 3635 315 {lab=VSS}
C {devices/lab_pin.sym} 3635 315 0 0 {name=l11 lab=VSS}
C {cell_1t1r.sym} 3900 300 0 0 {name=XR0C9 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 3790 285 3750 285 {lab=WL0}
N 3750 285 3750 200 {lab=WL0}
N 3790 315 3770 315 {lab=SL0}
N 3770 315 3770 420 {lab=SL0}
N 4010 285 4060 285 {lab=BL9}
N 4010 315 4035 315 {lab=VSS}
C {devices/lab_pin.sym} 4035 315 0 0 {name=l12 lab=VSS}
C {cell_1t1r.sym} 4300 300 0 0 {name=XR0C10 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4190 285 4150 285 {lab=WL0}
N 4150 285 4150 200 {lab=WL0}
N 4190 315 4170 315 {lab=SL0}
N 4170 315 4170 420 {lab=SL0}
N 4410 285 4460 285 {lab=BL10}
N 4410 315 4435 315 {lab=VSS}
C {devices/lab_pin.sym} 4435 315 0 0 {name=l13 lab=VSS}
C {cell_1t1r.sym} 4700 300 0 0 {name=XR0C11 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4590 285 4550 285 {lab=WL0}
N 4550 285 4550 200 {lab=WL0}
N 4590 315 4570 315 {lab=SL0}
N 4570 315 4570 420 {lab=SL0}
N 4810 285 4860 285 {lab=BL11}
N 4810 315 4835 315 {lab=VSS}
C {devices/lab_pin.sym} 4835 315 0 0 {name=l14 lab=VSS}
C {cell_1t1r.sym} 5100 300 0 0 {name=XR0C12 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4990 285 4950 285 {lab=WL0}
N 4950 285 4950 200 {lab=WL0}
N 4990 315 4970 315 {lab=SL0}
N 4970 315 4970 420 {lab=SL0}
N 5210 285 5260 285 {lab=BL12}
N 5210 315 5235 315 {lab=VSS}
C {devices/lab_pin.sym} 5235 315 0 0 {name=l15 lab=VSS}
C {cell_1t1r.sym} 5500 300 0 0 {name=XR0C13 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 5390 285 5350 285 {lab=WL0}
N 5350 285 5350 200 {lab=WL0}
N 5390 315 5370 315 {lab=SL0}
N 5370 315 5370 420 {lab=SL0}
N 5610 285 5660 285 {lab=BL13}
N 5610 315 5635 315 {lab=VSS}
C {devices/lab_pin.sym} 5635 315 0 0 {name=l16 lab=VSS}
C {cell_1t1r.sym} 5900 300 0 0 {name=XR0C14 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 5790 285 5750 285 {lab=WL0}
N 5750 285 5750 200 {lab=WL0}
N 5790 315 5770 315 {lab=SL0}
N 5770 315 5770 420 {lab=SL0}
N 6010 285 6060 285 {lab=BL14}
N 6010 315 6035 315 {lab=VSS}
C {devices/lab_pin.sym} 6035 315 0 0 {name=l17 lab=VSS}
C {cell_1t1r.sym} 6300 300 0 0 {name=XR0C15 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 6190 285 6150 285 {lab=WL0}
N 6150 285 6150 200 {lab=WL0}
N 6190 315 6170 315 {lab=SL0}
N 6170 315 6170 420 {lab=SL0}
N 6410 285 6460 285 {lab=BL15}
N 6410 315 6435 315 {lab=VSS}
C {devices/lab_pin.sym} 6435 315 0 0 {name=l18 lab=VSS}
N 30 480 6500 480 {lab=WL1}
C {devices/iopin.sym} 30 480 0 0 {name=port19 lab=WL1}
N 30 700 6500 700 {lab=SL1}
C {devices/iopin.sym} 30 700 0 0 {name=port20 lab=SL1}
C {cell_1t1r.sym} 300 580 0 0 {name=XR1C0 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 190 565 150 565 {lab=WL1}
N 150 565 150 480 {lab=WL1}
N 190 595 170 595 {lab=SL1}
N 170 595 170 700 {lab=SL1}
N 410 565 460 565 {lab=BL0}
N 410 595 435 595 {lab=VSS}
C {devices/lab_pin.sym} 435 595 0 0 {name=l21 lab=VSS}
C {cell_1t1r.sym} 700 580 0 0 {name=XR1C1 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 590 565 550 565 {lab=WL1}
N 550 565 550 480 {lab=WL1}
N 590 595 570 595 {lab=SL1}
N 570 595 570 700 {lab=SL1}
N 810 565 860 565 {lab=BL1}
N 810 595 835 595 {lab=VSS}
C {devices/lab_pin.sym} 835 595 0 0 {name=l22 lab=VSS}
C {cell_1t1r.sym} 1100 580 0 0 {name=XR1C2 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 990 565 950 565 {lab=WL1}
N 950 565 950 480 {lab=WL1}
N 990 595 970 595 {lab=SL1}
N 970 595 970 700 {lab=SL1}
N 1210 565 1260 565 {lab=BL2}
N 1210 595 1235 595 {lab=VSS}
C {devices/lab_pin.sym} 1235 595 0 0 {name=l23 lab=VSS}
C {cell_1t1r.sym} 1500 580 0 0 {name=XR1C3 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 1390 565 1350 565 {lab=WL1}
N 1350 565 1350 480 {lab=WL1}
N 1390 595 1370 595 {lab=SL1}
N 1370 595 1370 700 {lab=SL1}
N 1610 565 1660 565 {lab=BL3}
N 1610 595 1635 595 {lab=VSS}
C {devices/lab_pin.sym} 1635 595 0 0 {name=l24 lab=VSS}
C {cell_1t1r.sym} 1900 580 0 0 {name=XR1C4 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 1790 565 1750 565 {lab=WL1}
N 1750 565 1750 480 {lab=WL1}
N 1790 595 1770 595 {lab=SL1}
N 1770 595 1770 700 {lab=SL1}
N 2010 565 2060 565 {lab=BL4}
N 2010 595 2035 595 {lab=VSS}
C {devices/lab_pin.sym} 2035 595 0 0 {name=l25 lab=VSS}
C {cell_1t1r.sym} 2300 580 0 0 {name=XR1C5 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2190 565 2150 565 {lab=WL1}
N 2150 565 2150 480 {lab=WL1}
N 2190 595 2170 595 {lab=SL1}
N 2170 595 2170 700 {lab=SL1}
N 2410 565 2460 565 {lab=BL5}
N 2410 595 2435 595 {lab=VSS}
C {devices/lab_pin.sym} 2435 595 0 0 {name=l26 lab=VSS}
C {cell_1t1r.sym} 2700 580 0 0 {name=XR1C6 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2590 565 2550 565 {lab=WL1}
N 2550 565 2550 480 {lab=WL1}
N 2590 595 2570 595 {lab=SL1}
N 2570 595 2570 700 {lab=SL1}
N 2810 565 2860 565 {lab=BL6}
N 2810 595 2835 595 {lab=VSS}
C {devices/lab_pin.sym} 2835 595 0 0 {name=l27 lab=VSS}
C {cell_1t1r.sym} 3100 580 0 0 {name=XR1C7 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2990 565 2950 565 {lab=WL1}
N 2950 565 2950 480 {lab=WL1}
N 2990 595 2970 595 {lab=SL1}
N 2970 595 2970 700 {lab=SL1}
N 3210 565 3260 565 {lab=BL7}
N 3210 595 3235 595 {lab=VSS}
C {devices/lab_pin.sym} 3235 595 0 0 {name=l28 lab=VSS}
C {cell_1t1r.sym} 3500 580 0 0 {name=XR1C8 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 3390 565 3350 565 {lab=WL1}
N 3350 565 3350 480 {lab=WL1}
N 3390 595 3370 595 {lab=SL1}
N 3370 595 3370 700 {lab=SL1}
N 3610 565 3660 565 {lab=BL8}
N 3610 595 3635 595 {lab=VSS}
C {devices/lab_pin.sym} 3635 595 0 0 {name=l29 lab=VSS}
C {cell_1t1r.sym} 3900 580 0 0 {name=XR1C9 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 3790 565 3750 565 {lab=WL1}
N 3750 565 3750 480 {lab=WL1}
N 3790 595 3770 595 {lab=SL1}
N 3770 595 3770 700 {lab=SL1}
N 4010 565 4060 565 {lab=BL9}
N 4010 595 4035 595 {lab=VSS}
C {devices/lab_pin.sym} 4035 595 0 0 {name=l30 lab=VSS}
C {cell_1t1r.sym} 4300 580 0 0 {name=XR1C10 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4190 565 4150 565 {lab=WL1}
N 4150 565 4150 480 {lab=WL1}
N 4190 595 4170 595 {lab=SL1}
N 4170 595 4170 700 {lab=SL1}
N 4410 565 4460 565 {lab=BL10}
N 4410 595 4435 595 {lab=VSS}
C {devices/lab_pin.sym} 4435 595 0 0 {name=l31 lab=VSS}
C {cell_1t1r.sym} 4700 580 0 0 {name=XR1C11 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4590 565 4550 565 {lab=WL1}
N 4550 565 4550 480 {lab=WL1}
N 4590 595 4570 595 {lab=SL1}
N 4570 595 4570 700 {lab=SL1}
N 4810 565 4860 565 {lab=BL11}
N 4810 595 4835 595 {lab=VSS}
C {devices/lab_pin.sym} 4835 595 0 0 {name=l32 lab=VSS}
C {cell_1t1r.sym} 5100 580 0 0 {name=XR1C12 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4990 565 4950 565 {lab=WL1}
N 4950 565 4950 480 {lab=WL1}
N 4990 595 4970 595 {lab=SL1}
N 4970 595 4970 700 {lab=SL1}
N 5210 565 5260 565 {lab=BL12}
N 5210 595 5235 595 {lab=VSS}
C {devices/lab_pin.sym} 5235 595 0 0 {name=l33 lab=VSS}
C {cell_1t1r.sym} 5500 580 0 0 {name=XR1C13 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 5390 565 5350 565 {lab=WL1}
N 5350 565 5350 480 {lab=WL1}
N 5390 595 5370 595 {lab=SL1}
N 5370 595 5370 700 {lab=SL1}
N 5610 565 5660 565 {lab=BL13}
N 5610 595 5635 595 {lab=VSS}
C {devices/lab_pin.sym} 5635 595 0 0 {name=l34 lab=VSS}
C {cell_1t1r.sym} 5900 580 0 0 {name=XR1C14 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 5790 565 5750 565 {lab=WL1}
N 5750 565 5750 480 {lab=WL1}
N 5790 595 5770 595 {lab=SL1}
N 5770 595 5770 700 {lab=SL1}
N 6010 565 6060 565 {lab=BL14}
N 6010 595 6035 595 {lab=VSS}
C {devices/lab_pin.sym} 6035 595 0 0 {name=l35 lab=VSS}
C {cell_1t1r.sym} 6300 580 0 0 {name=XR1C15 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 6190 565 6150 565 {lab=WL1}
N 6150 565 6150 480 {lab=WL1}
N 6190 595 6170 595 {lab=SL1}
N 6170 595 6170 700 {lab=SL1}
N 6410 565 6460 565 {lab=BL15}
N 6410 595 6435 595 {lab=VSS}
C {devices/lab_pin.sym} 6435 595 0 0 {name=l36 lab=VSS}
N 30 760 6500 760 {lab=WL2}
C {devices/iopin.sym} 30 760 0 0 {name=port37 lab=WL2}
N 30 980 6500 980 {lab=SL2}
C {devices/iopin.sym} 30 980 0 0 {name=port38 lab=SL2}
C {cell_1t1r.sym} 300 860 0 0 {name=XR2C0 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 190 845 150 845 {lab=WL2}
N 150 845 150 760 {lab=WL2}
N 190 875 170 875 {lab=SL2}
N 170 875 170 980 {lab=SL2}
N 410 845 460 845 {lab=BL0}
N 410 875 435 875 {lab=VSS}
C {devices/lab_pin.sym} 435 875 0 0 {name=l39 lab=VSS}
C {cell_1t1r.sym} 700 860 0 0 {name=XR2C1 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 590 845 550 845 {lab=WL2}
N 550 845 550 760 {lab=WL2}
N 590 875 570 875 {lab=SL2}
N 570 875 570 980 {lab=SL2}
N 810 845 860 845 {lab=BL1}
N 810 875 835 875 {lab=VSS}
C {devices/lab_pin.sym} 835 875 0 0 {name=l40 lab=VSS}
C {cell_1t1r.sym} 1100 860 0 0 {name=XR2C2 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 990 845 950 845 {lab=WL2}
N 950 845 950 760 {lab=WL2}
N 990 875 970 875 {lab=SL2}
N 970 875 970 980 {lab=SL2}
N 1210 845 1260 845 {lab=BL2}
N 1210 875 1235 875 {lab=VSS}
C {devices/lab_pin.sym} 1235 875 0 0 {name=l41 lab=VSS}
C {cell_1t1r.sym} 1500 860 0 0 {name=XR2C3 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 1390 845 1350 845 {lab=WL2}
N 1350 845 1350 760 {lab=WL2}
N 1390 875 1370 875 {lab=SL2}
N 1370 875 1370 980 {lab=SL2}
N 1610 845 1660 845 {lab=BL3}
N 1610 875 1635 875 {lab=VSS}
C {devices/lab_pin.sym} 1635 875 0 0 {name=l42 lab=VSS}
C {cell_1t1r.sym} 1900 860 0 0 {name=XR2C4 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 1790 845 1750 845 {lab=WL2}
N 1750 845 1750 760 {lab=WL2}
N 1790 875 1770 875 {lab=SL2}
N 1770 875 1770 980 {lab=SL2}
N 2010 845 2060 845 {lab=BL4}
N 2010 875 2035 875 {lab=VSS}
C {devices/lab_pin.sym} 2035 875 0 0 {name=l43 lab=VSS}
C {cell_1t1r.sym} 2300 860 0 0 {name=XR2C5 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2190 845 2150 845 {lab=WL2}
N 2150 845 2150 760 {lab=WL2}
N 2190 875 2170 875 {lab=SL2}
N 2170 875 2170 980 {lab=SL2}
N 2410 845 2460 845 {lab=BL5}
N 2410 875 2435 875 {lab=VSS}
C {devices/lab_pin.sym} 2435 875 0 0 {name=l44 lab=VSS}
C {cell_1t1r.sym} 2700 860 0 0 {name=XR2C6 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2590 845 2550 845 {lab=WL2}
N 2550 845 2550 760 {lab=WL2}
N 2590 875 2570 875 {lab=SL2}
N 2570 875 2570 980 {lab=SL2}
N 2810 845 2860 845 {lab=BL6}
N 2810 875 2835 875 {lab=VSS}
C {devices/lab_pin.sym} 2835 875 0 0 {name=l45 lab=VSS}
C {cell_1t1r.sym} 3100 860 0 0 {name=XR2C7 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2990 845 2950 845 {lab=WL2}
N 2950 845 2950 760 {lab=WL2}
N 2990 875 2970 875 {lab=SL2}
N 2970 875 2970 980 {lab=SL2}
N 3210 845 3260 845 {lab=BL7}
N 3210 875 3235 875 {lab=VSS}
C {devices/lab_pin.sym} 3235 875 0 0 {name=l46 lab=VSS}
C {cell_1t1r.sym} 3500 860 0 0 {name=XR2C8 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 3390 845 3350 845 {lab=WL2}
N 3350 845 3350 760 {lab=WL2}
N 3390 875 3370 875 {lab=SL2}
N 3370 875 3370 980 {lab=SL2}
N 3610 845 3660 845 {lab=BL8}
N 3610 875 3635 875 {lab=VSS}
C {devices/lab_pin.sym} 3635 875 0 0 {name=l47 lab=VSS}
C {cell_1t1r.sym} 3900 860 0 0 {name=XR2C9 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 3790 845 3750 845 {lab=WL2}
N 3750 845 3750 760 {lab=WL2}
N 3790 875 3770 875 {lab=SL2}
N 3770 875 3770 980 {lab=SL2}
N 4010 845 4060 845 {lab=BL9}
N 4010 875 4035 875 {lab=VSS}
C {devices/lab_pin.sym} 4035 875 0 0 {name=l48 lab=VSS}
C {cell_1t1r.sym} 4300 860 0 0 {name=XR2C10 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4190 845 4150 845 {lab=WL2}
N 4150 845 4150 760 {lab=WL2}
N 4190 875 4170 875 {lab=SL2}
N 4170 875 4170 980 {lab=SL2}
N 4410 845 4460 845 {lab=BL10}
N 4410 875 4435 875 {lab=VSS}
C {devices/lab_pin.sym} 4435 875 0 0 {name=l49 lab=VSS}
C {cell_1t1r.sym} 4700 860 0 0 {name=XR2C11 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4590 845 4550 845 {lab=WL2}
N 4550 845 4550 760 {lab=WL2}
N 4590 875 4570 875 {lab=SL2}
N 4570 875 4570 980 {lab=SL2}
N 4810 845 4860 845 {lab=BL11}
N 4810 875 4835 875 {lab=VSS}
C {devices/lab_pin.sym} 4835 875 0 0 {name=l50 lab=VSS}
C {cell_1t1r.sym} 5100 860 0 0 {name=XR2C12 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4990 845 4950 845 {lab=WL2}
N 4950 845 4950 760 {lab=WL2}
N 4990 875 4970 875 {lab=SL2}
N 4970 875 4970 980 {lab=SL2}
N 5210 845 5260 845 {lab=BL12}
N 5210 875 5235 875 {lab=VSS}
C {devices/lab_pin.sym} 5235 875 0 0 {name=l51 lab=VSS}
C {cell_1t1r.sym} 5500 860 0 0 {name=XR2C13 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 5390 845 5350 845 {lab=WL2}
N 5350 845 5350 760 {lab=WL2}
N 5390 875 5370 875 {lab=SL2}
N 5370 875 5370 980 {lab=SL2}
N 5610 845 5660 845 {lab=BL13}
N 5610 875 5635 875 {lab=VSS}
C {devices/lab_pin.sym} 5635 875 0 0 {name=l52 lab=VSS}
C {cell_1t1r.sym} 5900 860 0 0 {name=XR2C14 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 5790 845 5750 845 {lab=WL2}
N 5750 845 5750 760 {lab=WL2}
N 5790 875 5770 875 {lab=SL2}
N 5770 875 5770 980 {lab=SL2}
N 6010 845 6060 845 {lab=BL14}
N 6010 875 6035 875 {lab=VSS}
C {devices/lab_pin.sym} 6035 875 0 0 {name=l53 lab=VSS}
C {cell_1t1r.sym} 6300 860 0 0 {name=XR2C15 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 6190 845 6150 845 {lab=WL2}
N 6150 845 6150 760 {lab=WL2}
N 6190 875 6170 875 {lab=SL2}
N 6170 875 6170 980 {lab=SL2}
N 6410 845 6460 845 {lab=BL15}
N 6410 875 6435 875 {lab=VSS}
C {devices/lab_pin.sym} 6435 875 0 0 {name=l54 lab=VSS}
N 30 1040 6500 1040 {lab=WL3}
C {devices/iopin.sym} 30 1040 0 0 {name=port55 lab=WL3}
N 30 1260 6500 1260 {lab=SL3}
C {devices/iopin.sym} 30 1260 0 0 {name=port56 lab=SL3}
C {cell_1t1r.sym} 300 1140 0 0 {name=XR3C0 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 190 1125 150 1125 {lab=WL3}
N 150 1125 150 1040 {lab=WL3}
N 190 1155 170 1155 {lab=SL3}
N 170 1155 170 1260 {lab=SL3}
N 410 1125 460 1125 {lab=BL0}
N 410 1155 435 1155 {lab=VSS}
C {devices/lab_pin.sym} 435 1155 0 0 {name=l57 lab=VSS}
C {cell_1t1r.sym} 700 1140 0 0 {name=XR3C1 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 590 1125 550 1125 {lab=WL3}
N 550 1125 550 1040 {lab=WL3}
N 590 1155 570 1155 {lab=SL3}
N 570 1155 570 1260 {lab=SL3}
N 810 1125 860 1125 {lab=BL1}
N 810 1155 835 1155 {lab=VSS}
C {devices/lab_pin.sym} 835 1155 0 0 {name=l58 lab=VSS}
C {cell_1t1r.sym} 1100 1140 0 0 {name=XR3C2 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 990 1125 950 1125 {lab=WL3}
N 950 1125 950 1040 {lab=WL3}
N 990 1155 970 1155 {lab=SL3}
N 970 1155 970 1260 {lab=SL3}
N 1210 1125 1260 1125 {lab=BL2}
N 1210 1155 1235 1155 {lab=VSS}
C {devices/lab_pin.sym} 1235 1155 0 0 {name=l59 lab=VSS}
C {cell_1t1r.sym} 1500 1140 0 0 {name=XR3C3 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 1390 1125 1350 1125 {lab=WL3}
N 1350 1125 1350 1040 {lab=WL3}
N 1390 1155 1370 1155 {lab=SL3}
N 1370 1155 1370 1260 {lab=SL3}
N 1610 1125 1660 1125 {lab=BL3}
N 1610 1155 1635 1155 {lab=VSS}
C {devices/lab_pin.sym} 1635 1155 0 0 {name=l60 lab=VSS}
C {cell_1t1r.sym} 1900 1140 0 0 {name=XR3C4 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 1790 1125 1750 1125 {lab=WL3}
N 1750 1125 1750 1040 {lab=WL3}
N 1790 1155 1770 1155 {lab=SL3}
N 1770 1155 1770 1260 {lab=SL3}
N 2010 1125 2060 1125 {lab=BL4}
N 2010 1155 2035 1155 {lab=VSS}
C {devices/lab_pin.sym} 2035 1155 0 0 {name=l61 lab=VSS}
C {cell_1t1r.sym} 2300 1140 0 0 {name=XR3C5 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2190 1125 2150 1125 {lab=WL3}
N 2150 1125 2150 1040 {lab=WL3}
N 2190 1155 2170 1155 {lab=SL3}
N 2170 1155 2170 1260 {lab=SL3}
N 2410 1125 2460 1125 {lab=BL5}
N 2410 1155 2435 1155 {lab=VSS}
C {devices/lab_pin.sym} 2435 1155 0 0 {name=l62 lab=VSS}
C {cell_1t1r.sym} 2700 1140 0 0 {name=XR3C6 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2590 1125 2550 1125 {lab=WL3}
N 2550 1125 2550 1040 {lab=WL3}
N 2590 1155 2570 1155 {lab=SL3}
N 2570 1155 2570 1260 {lab=SL3}
N 2810 1125 2860 1125 {lab=BL6}
N 2810 1155 2835 1155 {lab=VSS}
C {devices/lab_pin.sym} 2835 1155 0 0 {name=l63 lab=VSS}
C {cell_1t1r.sym} 3100 1140 0 0 {name=XR3C7 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2990 1125 2950 1125 {lab=WL3}
N 2950 1125 2950 1040 {lab=WL3}
N 2990 1155 2970 1155 {lab=SL3}
N 2970 1155 2970 1260 {lab=SL3}
N 3210 1125 3260 1125 {lab=BL7}
N 3210 1155 3235 1155 {lab=VSS}
C {devices/lab_pin.sym} 3235 1155 0 0 {name=l64 lab=VSS}
C {cell_1t1r.sym} 3500 1140 0 0 {name=XR3C8 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 3390 1125 3350 1125 {lab=WL3}
N 3350 1125 3350 1040 {lab=WL3}
N 3390 1155 3370 1155 {lab=SL3}
N 3370 1155 3370 1260 {lab=SL3}
N 3610 1125 3660 1125 {lab=BL8}
N 3610 1155 3635 1155 {lab=VSS}
C {devices/lab_pin.sym} 3635 1155 0 0 {name=l65 lab=VSS}
C {cell_1t1r.sym} 3900 1140 0 0 {name=XR3C9 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 3790 1125 3750 1125 {lab=WL3}
N 3750 1125 3750 1040 {lab=WL3}
N 3790 1155 3770 1155 {lab=SL3}
N 3770 1155 3770 1260 {lab=SL3}
N 4010 1125 4060 1125 {lab=BL9}
N 4010 1155 4035 1155 {lab=VSS}
C {devices/lab_pin.sym} 4035 1155 0 0 {name=l66 lab=VSS}
C {cell_1t1r.sym} 4300 1140 0 0 {name=XR3C10 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4190 1125 4150 1125 {lab=WL3}
N 4150 1125 4150 1040 {lab=WL3}
N 4190 1155 4170 1155 {lab=SL3}
N 4170 1155 4170 1260 {lab=SL3}
N 4410 1125 4460 1125 {lab=BL10}
N 4410 1155 4435 1155 {lab=VSS}
C {devices/lab_pin.sym} 4435 1155 0 0 {name=l67 lab=VSS}
C {cell_1t1r.sym} 4700 1140 0 0 {name=XR3C11 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4590 1125 4550 1125 {lab=WL3}
N 4550 1125 4550 1040 {lab=WL3}
N 4590 1155 4570 1155 {lab=SL3}
N 4570 1155 4570 1260 {lab=SL3}
N 4810 1125 4860 1125 {lab=BL11}
N 4810 1155 4835 1155 {lab=VSS}
C {devices/lab_pin.sym} 4835 1155 0 0 {name=l68 lab=VSS}
C {cell_1t1r.sym} 5100 1140 0 0 {name=XR3C12 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4990 1125 4950 1125 {lab=WL3}
N 4950 1125 4950 1040 {lab=WL3}
N 4990 1155 4970 1155 {lab=SL3}
N 4970 1155 4970 1260 {lab=SL3}
N 5210 1125 5260 1125 {lab=BL12}
N 5210 1155 5235 1155 {lab=VSS}
C {devices/lab_pin.sym} 5235 1155 0 0 {name=l69 lab=VSS}
C {cell_1t1r.sym} 5500 1140 0 0 {name=XR3C13 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 5390 1125 5350 1125 {lab=WL3}
N 5350 1125 5350 1040 {lab=WL3}
N 5390 1155 5370 1155 {lab=SL3}
N 5370 1155 5370 1260 {lab=SL3}
N 5610 1125 5660 1125 {lab=BL13}
N 5610 1155 5635 1155 {lab=VSS}
C {devices/lab_pin.sym} 5635 1155 0 0 {name=l70 lab=VSS}
C {cell_1t1r.sym} 5900 1140 0 0 {name=XR3C14 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 5790 1125 5750 1125 {lab=WL3}
N 5750 1125 5750 1040 {lab=WL3}
N 5790 1155 5770 1155 {lab=SL3}
N 5770 1155 5770 1260 {lab=SL3}
N 6010 1125 6060 1125 {lab=BL14}
N 6010 1155 6035 1155 {lab=VSS}
C {devices/lab_pin.sym} 6035 1155 0 0 {name=l71 lab=VSS}
C {cell_1t1r.sym} 6300 1140 0 0 {name=XR3C15 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 6190 1125 6150 1125 {lab=WL3}
N 6150 1125 6150 1040 {lab=WL3}
N 6190 1155 6170 1155 {lab=SL3}
N 6170 1155 6170 1260 {lab=SL3}
N 6410 1125 6460 1125 {lab=BL15}
N 6410 1155 6435 1155 {lab=VSS}
C {devices/lab_pin.sym} 6435 1155 0 0 {name=l72 lab=VSS}
N 30 1320 6500 1320 {lab=WL4}
C {devices/iopin.sym} 30 1320 0 0 {name=port73 lab=WL4}
N 30 1540 6500 1540 {lab=SL4}
C {devices/iopin.sym} 30 1540 0 0 {name=port74 lab=SL4}
C {cell_1t1r.sym} 300 1420 0 0 {name=XR4C0 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 190 1405 150 1405 {lab=WL4}
N 150 1405 150 1320 {lab=WL4}
N 190 1435 170 1435 {lab=SL4}
N 170 1435 170 1540 {lab=SL4}
N 410 1405 460 1405 {lab=BL0}
N 410 1435 435 1435 {lab=VSS}
C {devices/lab_pin.sym} 435 1435 0 0 {name=l75 lab=VSS}
C {cell_1t1r.sym} 700 1420 0 0 {name=XR4C1 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 590 1405 550 1405 {lab=WL4}
N 550 1405 550 1320 {lab=WL4}
N 590 1435 570 1435 {lab=SL4}
N 570 1435 570 1540 {lab=SL4}
N 810 1405 860 1405 {lab=BL1}
N 810 1435 835 1435 {lab=VSS}
C {devices/lab_pin.sym} 835 1435 0 0 {name=l76 lab=VSS}
C {cell_1t1r.sym} 1100 1420 0 0 {name=XR4C2 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 990 1405 950 1405 {lab=WL4}
N 950 1405 950 1320 {lab=WL4}
N 990 1435 970 1435 {lab=SL4}
N 970 1435 970 1540 {lab=SL4}
N 1210 1405 1260 1405 {lab=BL2}
N 1210 1435 1235 1435 {lab=VSS}
C {devices/lab_pin.sym} 1235 1435 0 0 {name=l77 lab=VSS}
C {cell_1t1r.sym} 1500 1420 0 0 {name=XR4C3 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 1390 1405 1350 1405 {lab=WL4}
N 1350 1405 1350 1320 {lab=WL4}
N 1390 1435 1370 1435 {lab=SL4}
N 1370 1435 1370 1540 {lab=SL4}
N 1610 1405 1660 1405 {lab=BL3}
N 1610 1435 1635 1435 {lab=VSS}
C {devices/lab_pin.sym} 1635 1435 0 0 {name=l78 lab=VSS}
C {cell_1t1r.sym} 1900 1420 0 0 {name=XR4C4 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 1790 1405 1750 1405 {lab=WL4}
N 1750 1405 1750 1320 {lab=WL4}
N 1790 1435 1770 1435 {lab=SL4}
N 1770 1435 1770 1540 {lab=SL4}
N 2010 1405 2060 1405 {lab=BL4}
N 2010 1435 2035 1435 {lab=VSS}
C {devices/lab_pin.sym} 2035 1435 0 0 {name=l79 lab=VSS}
C {cell_1t1r.sym} 2300 1420 0 0 {name=XR4C5 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2190 1405 2150 1405 {lab=WL4}
N 2150 1405 2150 1320 {lab=WL4}
N 2190 1435 2170 1435 {lab=SL4}
N 2170 1435 2170 1540 {lab=SL4}
N 2410 1405 2460 1405 {lab=BL5}
N 2410 1435 2435 1435 {lab=VSS}
C {devices/lab_pin.sym} 2435 1435 0 0 {name=l80 lab=VSS}
C {cell_1t1r.sym} 2700 1420 0 0 {name=XR4C6 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2590 1405 2550 1405 {lab=WL4}
N 2550 1405 2550 1320 {lab=WL4}
N 2590 1435 2570 1435 {lab=SL4}
N 2570 1435 2570 1540 {lab=SL4}
N 2810 1405 2860 1405 {lab=BL6}
N 2810 1435 2835 1435 {lab=VSS}
C {devices/lab_pin.sym} 2835 1435 0 0 {name=l81 lab=VSS}
C {cell_1t1r.sym} 3100 1420 0 0 {name=XR4C7 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2990 1405 2950 1405 {lab=WL4}
N 2950 1405 2950 1320 {lab=WL4}
N 2990 1435 2970 1435 {lab=SL4}
N 2970 1435 2970 1540 {lab=SL4}
N 3210 1405 3260 1405 {lab=BL7}
N 3210 1435 3235 1435 {lab=VSS}
C {devices/lab_pin.sym} 3235 1435 0 0 {name=l82 lab=VSS}
C {cell_1t1r.sym} 3500 1420 0 0 {name=XR4C8 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 3390 1405 3350 1405 {lab=WL4}
N 3350 1405 3350 1320 {lab=WL4}
N 3390 1435 3370 1435 {lab=SL4}
N 3370 1435 3370 1540 {lab=SL4}
N 3610 1405 3660 1405 {lab=BL8}
N 3610 1435 3635 1435 {lab=VSS}
C {devices/lab_pin.sym} 3635 1435 0 0 {name=l83 lab=VSS}
C {cell_1t1r.sym} 3900 1420 0 0 {name=XR4C9 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 3790 1405 3750 1405 {lab=WL4}
N 3750 1405 3750 1320 {lab=WL4}
N 3790 1435 3770 1435 {lab=SL4}
N 3770 1435 3770 1540 {lab=SL4}
N 4010 1405 4060 1405 {lab=BL9}
N 4010 1435 4035 1435 {lab=VSS}
C {devices/lab_pin.sym} 4035 1435 0 0 {name=l84 lab=VSS}
C {cell_1t1r.sym} 4300 1420 0 0 {name=XR4C10 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4190 1405 4150 1405 {lab=WL4}
N 4150 1405 4150 1320 {lab=WL4}
N 4190 1435 4170 1435 {lab=SL4}
N 4170 1435 4170 1540 {lab=SL4}
N 4410 1405 4460 1405 {lab=BL10}
N 4410 1435 4435 1435 {lab=VSS}
C {devices/lab_pin.sym} 4435 1435 0 0 {name=l85 lab=VSS}
C {cell_1t1r.sym} 4700 1420 0 0 {name=XR4C11 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4590 1405 4550 1405 {lab=WL4}
N 4550 1405 4550 1320 {lab=WL4}
N 4590 1435 4570 1435 {lab=SL4}
N 4570 1435 4570 1540 {lab=SL4}
N 4810 1405 4860 1405 {lab=BL11}
N 4810 1435 4835 1435 {lab=VSS}
C {devices/lab_pin.sym} 4835 1435 0 0 {name=l86 lab=VSS}
C {cell_1t1r.sym} 5100 1420 0 0 {name=XR4C12 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4990 1405 4950 1405 {lab=WL4}
N 4950 1405 4950 1320 {lab=WL4}
N 4990 1435 4970 1435 {lab=SL4}
N 4970 1435 4970 1540 {lab=SL4}
N 5210 1405 5260 1405 {lab=BL12}
N 5210 1435 5235 1435 {lab=VSS}
C {devices/lab_pin.sym} 5235 1435 0 0 {name=l87 lab=VSS}
C {cell_1t1r.sym} 5500 1420 0 0 {name=XR4C13 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 5390 1405 5350 1405 {lab=WL4}
N 5350 1405 5350 1320 {lab=WL4}
N 5390 1435 5370 1435 {lab=SL4}
N 5370 1435 5370 1540 {lab=SL4}
N 5610 1405 5660 1405 {lab=BL13}
N 5610 1435 5635 1435 {lab=VSS}
C {devices/lab_pin.sym} 5635 1435 0 0 {name=l88 lab=VSS}
C {cell_1t1r.sym} 5900 1420 0 0 {name=XR4C14 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 5790 1405 5750 1405 {lab=WL4}
N 5750 1405 5750 1320 {lab=WL4}
N 5790 1435 5770 1435 {lab=SL4}
N 5770 1435 5770 1540 {lab=SL4}
N 6010 1405 6060 1405 {lab=BL14}
N 6010 1435 6035 1435 {lab=VSS}
C {devices/lab_pin.sym} 6035 1435 0 0 {name=l89 lab=VSS}
C {cell_1t1r.sym} 6300 1420 0 0 {name=XR4C15 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 6190 1405 6150 1405 {lab=WL4}
N 6150 1405 6150 1320 {lab=WL4}
N 6190 1435 6170 1435 {lab=SL4}
N 6170 1435 6170 1540 {lab=SL4}
N 6410 1405 6460 1405 {lab=BL15}
N 6410 1435 6435 1435 {lab=VSS}
C {devices/lab_pin.sym} 6435 1435 0 0 {name=l90 lab=VSS}
N 30 1600 6500 1600 {lab=WL5}
C {devices/iopin.sym} 30 1600 0 0 {name=port91 lab=WL5}
N 30 1820 6500 1820 {lab=SL5}
C {devices/iopin.sym} 30 1820 0 0 {name=port92 lab=SL5}
C {cell_1t1r.sym} 300 1700 0 0 {name=XR5C0 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 190 1685 150 1685 {lab=WL5}
N 150 1685 150 1600 {lab=WL5}
N 190 1715 170 1715 {lab=SL5}
N 170 1715 170 1820 {lab=SL5}
N 410 1685 460 1685 {lab=BL0}
N 410 1715 435 1715 {lab=VSS}
C {devices/lab_pin.sym} 435 1715 0 0 {name=l93 lab=VSS}
C {cell_1t1r.sym} 700 1700 0 0 {name=XR5C1 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 590 1685 550 1685 {lab=WL5}
N 550 1685 550 1600 {lab=WL5}
N 590 1715 570 1715 {lab=SL5}
N 570 1715 570 1820 {lab=SL5}
N 810 1685 860 1685 {lab=BL1}
N 810 1715 835 1715 {lab=VSS}
C {devices/lab_pin.sym} 835 1715 0 0 {name=l94 lab=VSS}
C {cell_1t1r.sym} 1100 1700 0 0 {name=XR5C2 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 990 1685 950 1685 {lab=WL5}
N 950 1685 950 1600 {lab=WL5}
N 990 1715 970 1715 {lab=SL5}
N 970 1715 970 1820 {lab=SL5}
N 1210 1685 1260 1685 {lab=BL2}
N 1210 1715 1235 1715 {lab=VSS}
C {devices/lab_pin.sym} 1235 1715 0 0 {name=l95 lab=VSS}
C {cell_1t1r.sym} 1500 1700 0 0 {name=XR5C3 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 1390 1685 1350 1685 {lab=WL5}
N 1350 1685 1350 1600 {lab=WL5}
N 1390 1715 1370 1715 {lab=SL5}
N 1370 1715 1370 1820 {lab=SL5}
N 1610 1685 1660 1685 {lab=BL3}
N 1610 1715 1635 1715 {lab=VSS}
C {devices/lab_pin.sym} 1635 1715 0 0 {name=l96 lab=VSS}
C {cell_1t1r.sym} 1900 1700 0 0 {name=XR5C4 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 1790 1685 1750 1685 {lab=WL5}
N 1750 1685 1750 1600 {lab=WL5}
N 1790 1715 1770 1715 {lab=SL5}
N 1770 1715 1770 1820 {lab=SL5}
N 2010 1685 2060 1685 {lab=BL4}
N 2010 1715 2035 1715 {lab=VSS}
C {devices/lab_pin.sym} 2035 1715 0 0 {name=l97 lab=VSS}
C {cell_1t1r.sym} 2300 1700 0 0 {name=XR5C5 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2190 1685 2150 1685 {lab=WL5}
N 2150 1685 2150 1600 {lab=WL5}
N 2190 1715 2170 1715 {lab=SL5}
N 2170 1715 2170 1820 {lab=SL5}
N 2410 1685 2460 1685 {lab=BL5}
N 2410 1715 2435 1715 {lab=VSS}
C {devices/lab_pin.sym} 2435 1715 0 0 {name=l98 lab=VSS}
C {cell_1t1r.sym} 2700 1700 0 0 {name=XR5C6 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2590 1685 2550 1685 {lab=WL5}
N 2550 1685 2550 1600 {lab=WL5}
N 2590 1715 2570 1715 {lab=SL5}
N 2570 1715 2570 1820 {lab=SL5}
N 2810 1685 2860 1685 {lab=BL6}
N 2810 1715 2835 1715 {lab=VSS}
C {devices/lab_pin.sym} 2835 1715 0 0 {name=l99 lab=VSS}
C {cell_1t1r.sym} 3100 1700 0 0 {name=XR5C7 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2990 1685 2950 1685 {lab=WL5}
N 2950 1685 2950 1600 {lab=WL5}
N 2990 1715 2970 1715 {lab=SL5}
N 2970 1715 2970 1820 {lab=SL5}
N 3210 1685 3260 1685 {lab=BL7}
N 3210 1715 3235 1715 {lab=VSS}
C {devices/lab_pin.sym} 3235 1715 0 0 {name=l100 lab=VSS}
C {cell_1t1r.sym} 3500 1700 0 0 {name=XR5C8 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 3390 1685 3350 1685 {lab=WL5}
N 3350 1685 3350 1600 {lab=WL5}
N 3390 1715 3370 1715 {lab=SL5}
N 3370 1715 3370 1820 {lab=SL5}
N 3610 1685 3660 1685 {lab=BL8}
N 3610 1715 3635 1715 {lab=VSS}
C {devices/lab_pin.sym} 3635 1715 0 0 {name=l101 lab=VSS}
C {cell_1t1r.sym} 3900 1700 0 0 {name=XR5C9 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 3790 1685 3750 1685 {lab=WL5}
N 3750 1685 3750 1600 {lab=WL5}
N 3790 1715 3770 1715 {lab=SL5}
N 3770 1715 3770 1820 {lab=SL5}
N 4010 1685 4060 1685 {lab=BL9}
N 4010 1715 4035 1715 {lab=VSS}
C {devices/lab_pin.sym} 4035 1715 0 0 {name=l102 lab=VSS}
C {cell_1t1r.sym} 4300 1700 0 0 {name=XR5C10 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4190 1685 4150 1685 {lab=WL5}
N 4150 1685 4150 1600 {lab=WL5}
N 4190 1715 4170 1715 {lab=SL5}
N 4170 1715 4170 1820 {lab=SL5}
N 4410 1685 4460 1685 {lab=BL10}
N 4410 1715 4435 1715 {lab=VSS}
C {devices/lab_pin.sym} 4435 1715 0 0 {name=l103 lab=VSS}
C {cell_1t1r.sym} 4700 1700 0 0 {name=XR5C11 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4590 1685 4550 1685 {lab=WL5}
N 4550 1685 4550 1600 {lab=WL5}
N 4590 1715 4570 1715 {lab=SL5}
N 4570 1715 4570 1820 {lab=SL5}
N 4810 1685 4860 1685 {lab=BL11}
N 4810 1715 4835 1715 {lab=VSS}
C {devices/lab_pin.sym} 4835 1715 0 0 {name=l104 lab=VSS}
C {cell_1t1r.sym} 5100 1700 0 0 {name=XR5C12 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4990 1685 4950 1685 {lab=WL5}
N 4950 1685 4950 1600 {lab=WL5}
N 4990 1715 4970 1715 {lab=SL5}
N 4970 1715 4970 1820 {lab=SL5}
N 5210 1685 5260 1685 {lab=BL12}
N 5210 1715 5235 1715 {lab=VSS}
C {devices/lab_pin.sym} 5235 1715 0 0 {name=l105 lab=VSS}
C {cell_1t1r.sym} 5500 1700 0 0 {name=XR5C13 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 5390 1685 5350 1685 {lab=WL5}
N 5350 1685 5350 1600 {lab=WL5}
N 5390 1715 5370 1715 {lab=SL5}
N 5370 1715 5370 1820 {lab=SL5}
N 5610 1685 5660 1685 {lab=BL13}
N 5610 1715 5635 1715 {lab=VSS}
C {devices/lab_pin.sym} 5635 1715 0 0 {name=l106 lab=VSS}
C {cell_1t1r.sym} 5900 1700 0 0 {name=XR5C14 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 5790 1685 5750 1685 {lab=WL5}
N 5750 1685 5750 1600 {lab=WL5}
N 5790 1715 5770 1715 {lab=SL5}
N 5770 1715 5770 1820 {lab=SL5}
N 6010 1685 6060 1685 {lab=BL14}
N 6010 1715 6035 1715 {lab=VSS}
C {devices/lab_pin.sym} 6035 1715 0 0 {name=l107 lab=VSS}
C {cell_1t1r.sym} 6300 1700 0 0 {name=XR5C15 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 6190 1685 6150 1685 {lab=WL5}
N 6150 1685 6150 1600 {lab=WL5}
N 6190 1715 6170 1715 {lab=SL5}
N 6170 1715 6170 1820 {lab=SL5}
N 6410 1685 6460 1685 {lab=BL15}
N 6410 1715 6435 1715 {lab=VSS}
C {devices/lab_pin.sym} 6435 1715 0 0 {name=l108 lab=VSS}
N 30 1880 6500 1880 {lab=WL6}
C {devices/iopin.sym} 30 1880 0 0 {name=port109 lab=WL6}
N 30 2100 6500 2100 {lab=SL6}
C {devices/iopin.sym} 30 2100 0 0 {name=port110 lab=SL6}
C {cell_1t1r.sym} 300 1980 0 0 {name=XR6C0 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 190 1965 150 1965 {lab=WL6}
N 150 1965 150 1880 {lab=WL6}
N 190 1995 170 1995 {lab=SL6}
N 170 1995 170 2100 {lab=SL6}
N 410 1965 460 1965 {lab=BL0}
N 410 1995 435 1995 {lab=VSS}
C {devices/lab_pin.sym} 435 1995 0 0 {name=l111 lab=VSS}
C {cell_1t1r.sym} 700 1980 0 0 {name=XR6C1 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 590 1965 550 1965 {lab=WL6}
N 550 1965 550 1880 {lab=WL6}
N 590 1995 570 1995 {lab=SL6}
N 570 1995 570 2100 {lab=SL6}
N 810 1965 860 1965 {lab=BL1}
N 810 1995 835 1995 {lab=VSS}
C {devices/lab_pin.sym} 835 1995 0 0 {name=l112 lab=VSS}
C {cell_1t1r.sym} 1100 1980 0 0 {name=XR6C2 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 990 1965 950 1965 {lab=WL6}
N 950 1965 950 1880 {lab=WL6}
N 990 1995 970 1995 {lab=SL6}
N 970 1995 970 2100 {lab=SL6}
N 1210 1965 1260 1965 {lab=BL2}
N 1210 1995 1235 1995 {lab=VSS}
C {devices/lab_pin.sym} 1235 1995 0 0 {name=l113 lab=VSS}
C {cell_1t1r.sym} 1500 1980 0 0 {name=XR6C3 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 1390 1965 1350 1965 {lab=WL6}
N 1350 1965 1350 1880 {lab=WL6}
N 1390 1995 1370 1995 {lab=SL6}
N 1370 1995 1370 2100 {lab=SL6}
N 1610 1965 1660 1965 {lab=BL3}
N 1610 1995 1635 1995 {lab=VSS}
C {devices/lab_pin.sym} 1635 1995 0 0 {name=l114 lab=VSS}
C {cell_1t1r.sym} 1900 1980 0 0 {name=XR6C4 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 1790 1965 1750 1965 {lab=WL6}
N 1750 1965 1750 1880 {lab=WL6}
N 1790 1995 1770 1995 {lab=SL6}
N 1770 1995 1770 2100 {lab=SL6}
N 2010 1965 2060 1965 {lab=BL4}
N 2010 1995 2035 1995 {lab=VSS}
C {devices/lab_pin.sym} 2035 1995 0 0 {name=l115 lab=VSS}
C {cell_1t1r.sym} 2300 1980 0 0 {name=XR6C5 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2190 1965 2150 1965 {lab=WL6}
N 2150 1965 2150 1880 {lab=WL6}
N 2190 1995 2170 1995 {lab=SL6}
N 2170 1995 2170 2100 {lab=SL6}
N 2410 1965 2460 1965 {lab=BL5}
N 2410 1995 2435 1995 {lab=VSS}
C {devices/lab_pin.sym} 2435 1995 0 0 {name=l116 lab=VSS}
C {cell_1t1r.sym} 2700 1980 0 0 {name=XR6C6 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2590 1965 2550 1965 {lab=WL6}
N 2550 1965 2550 1880 {lab=WL6}
N 2590 1995 2570 1995 {lab=SL6}
N 2570 1995 2570 2100 {lab=SL6}
N 2810 1965 2860 1965 {lab=BL6}
N 2810 1995 2835 1995 {lab=VSS}
C {devices/lab_pin.sym} 2835 1995 0 0 {name=l117 lab=VSS}
C {cell_1t1r.sym} 3100 1980 0 0 {name=XR6C7 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2990 1965 2950 1965 {lab=WL6}
N 2950 1965 2950 1880 {lab=WL6}
N 2990 1995 2970 1995 {lab=SL6}
N 2970 1995 2970 2100 {lab=SL6}
N 3210 1965 3260 1965 {lab=BL7}
N 3210 1995 3235 1995 {lab=VSS}
C {devices/lab_pin.sym} 3235 1995 0 0 {name=l118 lab=VSS}
C {cell_1t1r.sym} 3500 1980 0 0 {name=XR6C8 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 3390 1965 3350 1965 {lab=WL6}
N 3350 1965 3350 1880 {lab=WL6}
N 3390 1995 3370 1995 {lab=SL6}
N 3370 1995 3370 2100 {lab=SL6}
N 3610 1965 3660 1965 {lab=BL8}
N 3610 1995 3635 1995 {lab=VSS}
C {devices/lab_pin.sym} 3635 1995 0 0 {name=l119 lab=VSS}
C {cell_1t1r.sym} 3900 1980 0 0 {name=XR6C9 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 3790 1965 3750 1965 {lab=WL6}
N 3750 1965 3750 1880 {lab=WL6}
N 3790 1995 3770 1995 {lab=SL6}
N 3770 1995 3770 2100 {lab=SL6}
N 4010 1965 4060 1965 {lab=BL9}
N 4010 1995 4035 1995 {lab=VSS}
C {devices/lab_pin.sym} 4035 1995 0 0 {name=l120 lab=VSS}
C {cell_1t1r.sym} 4300 1980 0 0 {name=XR6C10 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4190 1965 4150 1965 {lab=WL6}
N 4150 1965 4150 1880 {lab=WL6}
N 4190 1995 4170 1995 {lab=SL6}
N 4170 1995 4170 2100 {lab=SL6}
N 4410 1965 4460 1965 {lab=BL10}
N 4410 1995 4435 1995 {lab=VSS}
C {devices/lab_pin.sym} 4435 1995 0 0 {name=l121 lab=VSS}
C {cell_1t1r.sym} 4700 1980 0 0 {name=XR6C11 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4590 1965 4550 1965 {lab=WL6}
N 4550 1965 4550 1880 {lab=WL6}
N 4590 1995 4570 1995 {lab=SL6}
N 4570 1995 4570 2100 {lab=SL6}
N 4810 1965 4860 1965 {lab=BL11}
N 4810 1995 4835 1995 {lab=VSS}
C {devices/lab_pin.sym} 4835 1995 0 0 {name=l122 lab=VSS}
C {cell_1t1r.sym} 5100 1980 0 0 {name=XR6C12 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4990 1965 4950 1965 {lab=WL6}
N 4950 1965 4950 1880 {lab=WL6}
N 4990 1995 4970 1995 {lab=SL6}
N 4970 1995 4970 2100 {lab=SL6}
N 5210 1965 5260 1965 {lab=BL12}
N 5210 1995 5235 1995 {lab=VSS}
C {devices/lab_pin.sym} 5235 1995 0 0 {name=l123 lab=VSS}
C {cell_1t1r.sym} 5500 1980 0 0 {name=XR6C13 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 5390 1965 5350 1965 {lab=WL6}
N 5350 1965 5350 1880 {lab=WL6}
N 5390 1995 5370 1995 {lab=SL6}
N 5370 1995 5370 2100 {lab=SL6}
N 5610 1965 5660 1965 {lab=BL13}
N 5610 1995 5635 1995 {lab=VSS}
C {devices/lab_pin.sym} 5635 1995 0 0 {name=l124 lab=VSS}
C {cell_1t1r.sym} 5900 1980 0 0 {name=XR6C14 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 5790 1965 5750 1965 {lab=WL6}
N 5750 1965 5750 1880 {lab=WL6}
N 5790 1995 5770 1995 {lab=SL6}
N 5770 1995 5770 2100 {lab=SL6}
N 6010 1965 6060 1965 {lab=BL14}
N 6010 1995 6035 1995 {lab=VSS}
C {devices/lab_pin.sym} 6035 1995 0 0 {name=l125 lab=VSS}
C {cell_1t1r.sym} 6300 1980 0 0 {name=XR6C15 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 6190 1965 6150 1965 {lab=WL6}
N 6150 1965 6150 1880 {lab=WL6}
N 6190 1995 6170 1995 {lab=SL6}
N 6170 1995 6170 2100 {lab=SL6}
N 6410 1965 6460 1965 {lab=BL15}
N 6410 1995 6435 1995 {lab=VSS}
C {devices/lab_pin.sym} 6435 1995 0 0 {name=l126 lab=VSS}
N 30 2160 6500 2160 {lab=WL7}
C {devices/iopin.sym} 30 2160 0 0 {name=port127 lab=WL7}
N 30 2380 6500 2380 {lab=SL7}
C {devices/iopin.sym} 30 2380 0 0 {name=port128 lab=SL7}
C {cell_1t1r.sym} 300 2260 0 0 {name=XR7C0 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 190 2245 150 2245 {lab=WL7}
N 150 2245 150 2160 {lab=WL7}
N 190 2275 170 2275 {lab=SL7}
N 170 2275 170 2380 {lab=SL7}
N 410 2245 460 2245 {lab=BL0}
N 410 2275 435 2275 {lab=VSS}
C {devices/lab_pin.sym} 435 2275 0 0 {name=l129 lab=VSS}
C {cell_1t1r.sym} 700 2260 0 0 {name=XR7C1 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 590 2245 550 2245 {lab=WL7}
N 550 2245 550 2160 {lab=WL7}
N 590 2275 570 2275 {lab=SL7}
N 570 2275 570 2380 {lab=SL7}
N 810 2245 860 2245 {lab=BL1}
N 810 2275 835 2275 {lab=VSS}
C {devices/lab_pin.sym} 835 2275 0 0 {name=l130 lab=VSS}
C {cell_1t1r.sym} 1100 2260 0 0 {name=XR7C2 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 990 2245 950 2245 {lab=WL7}
N 950 2245 950 2160 {lab=WL7}
N 990 2275 970 2275 {lab=SL7}
N 970 2275 970 2380 {lab=SL7}
N 1210 2245 1260 2245 {lab=BL2}
N 1210 2275 1235 2275 {lab=VSS}
C {devices/lab_pin.sym} 1235 2275 0 0 {name=l131 lab=VSS}
C {cell_1t1r.sym} 1500 2260 0 0 {name=XR7C3 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 1390 2245 1350 2245 {lab=WL7}
N 1350 2245 1350 2160 {lab=WL7}
N 1390 2275 1370 2275 {lab=SL7}
N 1370 2275 1370 2380 {lab=SL7}
N 1610 2245 1660 2245 {lab=BL3}
N 1610 2275 1635 2275 {lab=VSS}
C {devices/lab_pin.sym} 1635 2275 0 0 {name=l132 lab=VSS}
C {cell_1t1r.sym} 1900 2260 0 0 {name=XR7C4 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 1790 2245 1750 2245 {lab=WL7}
N 1750 2245 1750 2160 {lab=WL7}
N 1790 2275 1770 2275 {lab=SL7}
N 1770 2275 1770 2380 {lab=SL7}
N 2010 2245 2060 2245 {lab=BL4}
N 2010 2275 2035 2275 {lab=VSS}
C {devices/lab_pin.sym} 2035 2275 0 0 {name=l133 lab=VSS}
C {cell_1t1r.sym} 2300 2260 0 0 {name=XR7C5 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2190 2245 2150 2245 {lab=WL7}
N 2150 2245 2150 2160 {lab=WL7}
N 2190 2275 2170 2275 {lab=SL7}
N 2170 2275 2170 2380 {lab=SL7}
N 2410 2245 2460 2245 {lab=BL5}
N 2410 2275 2435 2275 {lab=VSS}
C {devices/lab_pin.sym} 2435 2275 0 0 {name=l134 lab=VSS}
C {cell_1t1r.sym} 2700 2260 0 0 {name=XR7C6 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2590 2245 2550 2245 {lab=WL7}
N 2550 2245 2550 2160 {lab=WL7}
N 2590 2275 2570 2275 {lab=SL7}
N 2570 2275 2570 2380 {lab=SL7}
N 2810 2245 2860 2245 {lab=BL6}
N 2810 2275 2835 2275 {lab=VSS}
C {devices/lab_pin.sym} 2835 2275 0 0 {name=l135 lab=VSS}
C {cell_1t1r.sym} 3100 2260 0 0 {name=XR7C7 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 2990 2245 2950 2245 {lab=WL7}
N 2950 2245 2950 2160 {lab=WL7}
N 2990 2275 2970 2275 {lab=SL7}
N 2970 2275 2970 2380 {lab=SL7}
N 3210 2245 3260 2245 {lab=BL7}
N 3210 2275 3235 2275 {lab=VSS}
C {devices/lab_pin.sym} 3235 2275 0 0 {name=l136 lab=VSS}
C {cell_1t1r.sym} 3500 2260 0 0 {name=XR7C8 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 3390 2245 3350 2245 {lab=WL7}
N 3350 2245 3350 2160 {lab=WL7}
N 3390 2275 3370 2275 {lab=SL7}
N 3370 2275 3370 2380 {lab=SL7}
N 3610 2245 3660 2245 {lab=BL8}
N 3610 2275 3635 2275 {lab=VSS}
C {devices/lab_pin.sym} 3635 2275 0 0 {name=l137 lab=VSS}
C {cell_1t1r.sym} 3900 2260 0 0 {name=XR7C9 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 3790 2245 3750 2245 {lab=WL7}
N 3750 2245 3750 2160 {lab=WL7}
N 3790 2275 3770 2275 {lab=SL7}
N 3770 2275 3770 2380 {lab=SL7}
N 4010 2245 4060 2245 {lab=BL9}
N 4010 2275 4035 2275 {lab=VSS}
C {devices/lab_pin.sym} 4035 2275 0 0 {name=l138 lab=VSS}
C {cell_1t1r.sym} 4300 2260 0 0 {name=XR7C10 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4190 2245 4150 2245 {lab=WL7}
N 4150 2245 4150 2160 {lab=WL7}
N 4190 2275 4170 2275 {lab=SL7}
N 4170 2275 4170 2380 {lab=SL7}
N 4410 2245 4460 2245 {lab=BL10}
N 4410 2275 4435 2275 {lab=VSS}
C {devices/lab_pin.sym} 4435 2275 0 0 {name=l139 lab=VSS}
C {cell_1t1r.sym} 4700 2260 0 0 {name=XR7C11 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4590 2245 4550 2245 {lab=WL7}
N 4550 2245 4550 2160 {lab=WL7}
N 4590 2275 4570 2275 {lab=SL7}
N 4570 2275 4570 2380 {lab=SL7}
N 4810 2245 4860 2245 {lab=BL11}
N 4810 2275 4835 2275 {lab=VSS}
C {devices/lab_pin.sym} 4835 2275 0 0 {name=l140 lab=VSS}
C {cell_1t1r.sym} 5100 2260 0 0 {name=XR7C12 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 4990 2245 4950 2245 {lab=WL7}
N 4950 2245 4950 2160 {lab=WL7}
N 4990 2275 4970 2275 {lab=SL7}
N 4970 2275 4970 2380 {lab=SL7}
N 5210 2245 5260 2245 {lab=BL12}
N 5210 2275 5235 2275 {lab=VSS}
C {devices/lab_pin.sym} 5235 2275 0 0 {name=l141 lab=VSS}
C {cell_1t1r.sym} 5500 2260 0 0 {name=XR7C13 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 5390 2245 5350 2245 {lab=WL7}
N 5350 2245 5350 2160 {lab=WL7}
N 5390 2275 5370 2275 {lab=SL7}
N 5370 2275 5370 2380 {lab=SL7}
N 5610 2245 5660 2245 {lab=BL13}
N 5610 2275 5635 2275 {lab=VSS}
C {devices/lab_pin.sym} 5635 2275 0 0 {name=l142 lab=VSS}
C {cell_1t1r.sym} 5900 2260 0 0 {name=XR7C14 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 5790 2245 5750 2245 {lab=WL7}
N 5750 2245 5750 2160 {lab=WL7}
N 5790 2275 5770 2275 {lab=SL7}
N 5770 2275 5770 2380 {lab=SL7}
N 6010 2245 6060 2245 {lab=BL14}
N 6010 2275 6035 2275 {lab=VSS}
C {devices/lab_pin.sym} 6035 2275 0 0 {name=l143 lab=VSS}
C {cell_1t1r.sym} 6300 2260 0 0 {name=XR7C15 Linit="3.3" Tinit="300.0" Tamb="300.0"}
N 6190 2245 6150 2245 {lab=WL7}
N 6150 2245 6150 2160 {lab=WL7}
N 6190 2275 6170 2275 {lab=SL7}
N 6170 2275 6170 2380 {lab=SL7}
N 6410 2245 6460 2245 {lab=BL15}
N 6410 2275 6435 2275 {lab=VSS}
C {devices/lab_pin.sym} 6435 2275 0 0 {name=l144 lab=VSS}
N 460 100 460 2450 {lab=BL0}
C {devices/iopin.sym} 460 100 0 0 {name=port145 lab=BL0}
N 860 100 860 2450 {lab=BL1}
C {devices/iopin.sym} 860 100 0 0 {name=port146 lab=BL1}
N 1260 100 1260 2450 {lab=BL2}
C {devices/iopin.sym} 1260 100 0 0 {name=port147 lab=BL2}
N 1660 100 1660 2450 {lab=BL3}
C {devices/iopin.sym} 1660 100 0 0 {name=port148 lab=BL3}
N 2060 100 2060 2450 {lab=BL4}
C {devices/iopin.sym} 2060 100 0 0 {name=port149 lab=BL4}
N 2460 100 2460 2450 {lab=BL5}
C {devices/iopin.sym} 2460 100 0 0 {name=port150 lab=BL5}
N 2860 100 2860 2450 {lab=BL6}
C {devices/iopin.sym} 2860 100 0 0 {name=port151 lab=BL6}
N 3260 100 3260 2450 {lab=BL7}
C {devices/iopin.sym} 3260 100 0 0 {name=port152 lab=BL7}
N 3660 100 3660 2450 {lab=BL8}
C {devices/iopin.sym} 3660 100 0 0 {name=port153 lab=BL8}
N 4060 100 4060 2450 {lab=BL9}
C {devices/iopin.sym} 4060 100 0 0 {name=port154 lab=BL9}
N 4460 100 4460 2450 {lab=BL10}
C {devices/iopin.sym} 4460 100 0 0 {name=port155 lab=BL10}
N 4860 100 4860 2450 {lab=BL11}
C {devices/iopin.sym} 4860 100 0 0 {name=port156 lab=BL11}
N 5260 100 5260 2450 {lab=BL12}
C {devices/iopin.sym} 5260 100 0 0 {name=port157 lab=BL12}
N 5660 100 5660 2450 {lab=BL13}
C {devices/iopin.sym} 5660 100 0 0 {name=port158 lab=BL13}
N 6060 100 6060 2450 {lab=BL14}
C {devices/iopin.sym} 6060 100 0 0 {name=port159 lab=BL14}
N 6460 100 6460 2450 {lab=BL15}
C {devices/iopin.sym} 6460 100 0 0 {name=port160 lab=BL15}
C {devices/iopin.sym} 30 2500 0 0 {name=port161 lab=VSS}
L 4 -100 -180 6800 -180 {}
L 4 6800 -180 6800 2600 {}
L 4 6800 2600 -100 2600 {}
L 4 -100 2600 -100 -180 {}
