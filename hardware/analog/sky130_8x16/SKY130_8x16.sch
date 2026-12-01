v {xschem version=3.4.8 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {SKY130_8x16} 0 -120 0 0 0.7 0.7 {}
T {One transistor-level op-amp per column. Inputs SL/EN: 0/1 V logic representations. Sense: physical volts.} 0 -65 0 0 0.28 0.28 {}
C {driver_filter.sym} 200 900 0 0 {name=XWLDRIVE GAIN="1" TAU="1u"}
N 90 885 35 885 {lab=WL}
C {devices/lab_pin.sym} 35 885 0 0 {name=l1 lab=WL}
N 90 915 35 915 {lab=BIAS}
C {devices/lab_pin.sym} 35 915 0 0 {name=l2 lab=BIAS}
N 310 885 375 885 {lab=VSS}
C {devices/lab_pin.sym} 375 885 0 0 {name=l3 lab=VSS}
C {driver_filter.sym} 800 900 0 0 {name=XPOLDRIVE GAIN="3.3" TAU="1u"}
N 690 885 635 885 {lab=FORWARD}
C {devices/lab_pin.sym} 635 885 0 0 {name=l4 lab=FORWARD}
N 690 915 635 915 {lab=POL}
C {devices/lab_pin.sym} 635 915 0 0 {name=l5 lab=POL}
N 910 885 975 885 {lab=VSS}
C {devices/lab_pin.sym} 975 885 0 0 {name=l6 lab=VSS}
C {mux2.sym} 3100 300 0 0 {name=XTEPOL DRIVE="16"}
N 2990 270 2935 270 {lab=BIAS}
C {devices/lab_pin.sym} 2935 270 0 0 {name=l7 lab=BIAS}
N 2990 300 2935 300 {lab=VSS}
C {devices/lab_pin.sym} 2935 300 0 0 {name=l8 lab=VSS}
N 2990 330 2935 330 {lab=TEBUS}
C {devices/lab_pin.sym} 2935 330 0 0 {name=l9 lab=TEBUS}
N 3210 270 3275 270 {lab=POL}
C {devices/lab_pin.sym} 3275 270 0 0 {name=l10 lab=POL}
N 3210 300 3275 300 {lab=VDD}
C {devices/lab_pin.sym} 3275 300 0 0 {name=l11 lab=VDD}
N 3210 330 3275 330 {lab=VSS}
C {devices/lab_pin.sym} 3275 330 0 0 {name=l12 lab=VSS}
C {driver_filter.sym} 1400 900 0 0 {name=XGATE0 GAIN="3.3" TAU="1u"}
N 1290 885 1235 885 {lab=SL0}
C {devices/lab_pin.sym} 1235 885 0 0 {name=l13 lab=SL0}
N 1290 915 1235 915 {lab=GATE0}
C {devices/lab_pin.sym} 1235 915 0 0 {name=l14 lab=GATE0}
N 1510 885 1575 885 {lab=VSS}
C {devices/lab_pin.sym} 1575 885 0 0 {name=l15 lab=VSS}
C {driver_filter.sym} 2000 900 0 0 {name=XROWCTRL0 GAIN="3.3" TAU="1u"}
N 1890 885 1835 885 {lab=SL0}
C {devices/lab_pin.sym} 1835 885 0 0 {name=l16 lab=SL0}
N 1890 915 1835 915 {lab=ROWCTRL0}
C {devices/lab_pin.sym} 1835 915 0 0 {name=l17 lab=ROWCTRL0}
N 2110 885 2175 885 {lab=VSS}
C {devices/lab_pin.sym} 2175 885 0 0 {name=l18 lab=VSS}
C {mux2.sym} 200 200 0 0 {name=XROW0 DRIVE="16"}
N 90 170 35 170 {lab=TEBUS}
C {devices/lab_pin.sym} 35 170 0 0 {name=l19 lab=TEBUS}
N 90 200 35 200 {lab=VSS}
C {devices/lab_pin.sym} 35 200 0 0 {name=l20 lab=VSS}
N 90 230 35 230 {lab=WORD0}
C {devices/lab_pin.sym} 35 230 0 0 {name=l21 lab=WORD0}
N 310 170 375 170 {lab=ROWCTRL0}
C {devices/lab_pin.sym} 375 170 0 0 {name=l22 lab=ROWCTRL0}
N 310 200 375 200 {lab=VDD}
C {devices/lab_pin.sym} 375 200 0 0 {name=l23 lab=VDD}
N 310 230 375 230 {lab=VSS}
C {devices/lab_pin.sym} 375 230 0 0 {name=l24 lab=VSS}
C {driver_filter.sym} 2600 900 0 0 {name=XGATE1 GAIN="3.3" TAU="1u"}
N 2490 885 2435 885 {lab=SL1}
C {devices/lab_pin.sym} 2435 885 0 0 {name=l25 lab=SL1}
N 2490 915 2435 915 {lab=GATE1}
C {devices/lab_pin.sym} 2435 915 0 0 {name=l26 lab=GATE1}
N 2710 885 2775 885 {lab=VSS}
C {devices/lab_pin.sym} 2775 885 0 0 {name=l27 lab=VSS}
C {driver_filter.sym} 3200 900 0 0 {name=XROWCTRL1 GAIN="3.3" TAU="1u"}
N 3090 885 3035 885 {lab=SL1}
C {devices/lab_pin.sym} 3035 885 0 0 {name=l28 lab=SL1}
N 3090 915 3035 915 {lab=ROWCTRL1}
C {devices/lab_pin.sym} 3035 915 0 0 {name=l29 lab=ROWCTRL1}
N 3310 885 3375 885 {lab=VSS}
C {devices/lab_pin.sym} 3375 885 0 0 {name=l30 lab=VSS}
C {mux2.sym} 800 200 0 0 {name=XROW1 DRIVE="16"}
N 690 170 635 170 {lab=TEBUS}
C {devices/lab_pin.sym} 635 170 0 0 {name=l31 lab=TEBUS}
N 690 200 635 200 {lab=VSS}
C {devices/lab_pin.sym} 635 200 0 0 {name=l32 lab=VSS}
N 690 230 635 230 {lab=WORD1}
C {devices/lab_pin.sym} 635 230 0 0 {name=l33 lab=WORD1}
N 910 170 975 170 {lab=ROWCTRL1}
C {devices/lab_pin.sym} 975 170 0 0 {name=l34 lab=ROWCTRL1}
N 910 200 975 200 {lab=VDD}
C {devices/lab_pin.sym} 975 200 0 0 {name=l35 lab=VDD}
N 910 230 975 230 {lab=VSS}
C {devices/lab_pin.sym} 975 230 0 0 {name=l36 lab=VSS}
C {driver_filter.sym} 200 1050 0 0 {name=XGATE2 GAIN="3.3" TAU="1u"}
N 90 1035 35 1035 {lab=SL2}
C {devices/lab_pin.sym} 35 1035 0 0 {name=l37 lab=SL2}
N 90 1065 35 1065 {lab=GATE2}
C {devices/lab_pin.sym} 35 1065 0 0 {name=l38 lab=GATE2}
N 310 1035 375 1035 {lab=VSS}
C {devices/lab_pin.sym} 375 1035 0 0 {name=l39 lab=VSS}
C {driver_filter.sym} 800 1050 0 0 {name=XROWCTRL2 GAIN="3.3" TAU="1u"}
N 690 1035 635 1035 {lab=SL2}
C {devices/lab_pin.sym} 635 1035 0 0 {name=l40 lab=SL2}
N 690 1065 635 1065 {lab=ROWCTRL2}
C {devices/lab_pin.sym} 635 1065 0 0 {name=l41 lab=ROWCTRL2}
N 910 1035 975 1035 {lab=VSS}
C {devices/lab_pin.sym} 975 1035 0 0 {name=l42 lab=VSS}
C {mux2.sym} 1400 200 0 0 {name=XROW2 DRIVE="16"}
N 1290 170 1235 170 {lab=TEBUS}
C {devices/lab_pin.sym} 1235 170 0 0 {name=l43 lab=TEBUS}
N 1290 200 1235 200 {lab=VSS}
C {devices/lab_pin.sym} 1235 200 0 0 {name=l44 lab=VSS}
N 1290 230 1235 230 {lab=WORD2}
C {devices/lab_pin.sym} 1235 230 0 0 {name=l45 lab=WORD2}
N 1510 170 1575 170 {lab=ROWCTRL2}
C {devices/lab_pin.sym} 1575 170 0 0 {name=l46 lab=ROWCTRL2}
N 1510 200 1575 200 {lab=VDD}
C {devices/lab_pin.sym} 1575 200 0 0 {name=l47 lab=VDD}
N 1510 230 1575 230 {lab=VSS}
C {devices/lab_pin.sym} 1575 230 0 0 {name=l48 lab=VSS}
C {driver_filter.sym} 1400 1050 0 0 {name=XGATE3 GAIN="3.3" TAU="1u"}
N 1290 1035 1235 1035 {lab=SL3}
C {devices/lab_pin.sym} 1235 1035 0 0 {name=l49 lab=SL3}
N 1290 1065 1235 1065 {lab=GATE3}
C {devices/lab_pin.sym} 1235 1065 0 0 {name=l50 lab=GATE3}
N 1510 1035 1575 1035 {lab=VSS}
C {devices/lab_pin.sym} 1575 1035 0 0 {name=l51 lab=VSS}
C {driver_filter.sym} 2000 1050 0 0 {name=XROWCTRL3 GAIN="3.3" TAU="1u"}
N 1890 1035 1835 1035 {lab=SL3}
C {devices/lab_pin.sym} 1835 1035 0 0 {name=l52 lab=SL3}
N 1890 1065 1835 1065 {lab=ROWCTRL3}
C {devices/lab_pin.sym} 1835 1065 0 0 {name=l53 lab=ROWCTRL3}
N 2110 1035 2175 1035 {lab=VSS}
C {devices/lab_pin.sym} 2175 1035 0 0 {name=l54 lab=VSS}
C {mux2.sym} 2000 200 0 0 {name=XROW3 DRIVE="16"}
N 1890 170 1835 170 {lab=TEBUS}
C {devices/lab_pin.sym} 1835 170 0 0 {name=l55 lab=TEBUS}
N 1890 200 1835 200 {lab=VSS}
C {devices/lab_pin.sym} 1835 200 0 0 {name=l56 lab=VSS}
N 1890 230 1835 230 {lab=WORD3}
C {devices/lab_pin.sym} 1835 230 0 0 {name=l57 lab=WORD3}
N 2110 170 2175 170 {lab=ROWCTRL3}
C {devices/lab_pin.sym} 2175 170 0 0 {name=l58 lab=ROWCTRL3}
N 2110 200 2175 200 {lab=VDD}
C {devices/lab_pin.sym} 2175 200 0 0 {name=l59 lab=VDD}
N 2110 230 2175 230 {lab=VSS}
C {devices/lab_pin.sym} 2175 230 0 0 {name=l60 lab=VSS}
C {driver_filter.sym} 2600 1050 0 0 {name=XGATE4 GAIN="3.3" TAU="1u"}
N 2490 1035 2435 1035 {lab=SL4}
C {devices/lab_pin.sym} 2435 1035 0 0 {name=l61 lab=SL4}
N 2490 1065 2435 1065 {lab=GATE4}
C {devices/lab_pin.sym} 2435 1065 0 0 {name=l62 lab=GATE4}
N 2710 1035 2775 1035 {lab=VSS}
C {devices/lab_pin.sym} 2775 1035 0 0 {name=l63 lab=VSS}
C {driver_filter.sym} 3200 1050 0 0 {name=XROWCTRL4 GAIN="3.3" TAU="1u"}
N 3090 1035 3035 1035 {lab=SL4}
C {devices/lab_pin.sym} 3035 1035 0 0 {name=l64 lab=SL4}
N 3090 1065 3035 1065 {lab=ROWCTRL4}
C {devices/lab_pin.sym} 3035 1065 0 0 {name=l65 lab=ROWCTRL4}
N 3310 1035 3375 1035 {lab=VSS}
C {devices/lab_pin.sym} 3375 1035 0 0 {name=l66 lab=VSS}
C {mux2.sym} 200 520 0 0 {name=XROW4 DRIVE="16"}
N 90 490 35 490 {lab=TEBUS}
C {devices/lab_pin.sym} 35 490 0 0 {name=l67 lab=TEBUS}
N 90 520 35 520 {lab=VSS}
C {devices/lab_pin.sym} 35 520 0 0 {name=l68 lab=VSS}
N 90 550 35 550 {lab=WORD4}
C {devices/lab_pin.sym} 35 550 0 0 {name=l69 lab=WORD4}
N 310 490 375 490 {lab=ROWCTRL4}
C {devices/lab_pin.sym} 375 490 0 0 {name=l70 lab=ROWCTRL4}
N 310 520 375 520 {lab=VDD}
C {devices/lab_pin.sym} 375 520 0 0 {name=l71 lab=VDD}
N 310 550 375 550 {lab=VSS}
C {devices/lab_pin.sym} 375 550 0 0 {name=l72 lab=VSS}
C {driver_filter.sym} 200 1200 0 0 {name=XGATE5 GAIN="3.3" TAU="1u"}
N 90 1185 35 1185 {lab=SL5}
C {devices/lab_pin.sym} 35 1185 0 0 {name=l73 lab=SL5}
N 90 1215 35 1215 {lab=GATE5}
C {devices/lab_pin.sym} 35 1215 0 0 {name=l74 lab=GATE5}
N 310 1185 375 1185 {lab=VSS}
C {devices/lab_pin.sym} 375 1185 0 0 {name=l75 lab=VSS}
C {driver_filter.sym} 800 1200 0 0 {name=XROWCTRL5 GAIN="3.3" TAU="1u"}
N 690 1185 635 1185 {lab=SL5}
C {devices/lab_pin.sym} 635 1185 0 0 {name=l76 lab=SL5}
N 690 1215 635 1215 {lab=ROWCTRL5}
C {devices/lab_pin.sym} 635 1215 0 0 {name=l77 lab=ROWCTRL5}
N 910 1185 975 1185 {lab=VSS}
C {devices/lab_pin.sym} 975 1185 0 0 {name=l78 lab=VSS}
C {mux2.sym} 800 520 0 0 {name=XROW5 DRIVE="16"}
N 690 490 635 490 {lab=TEBUS}
C {devices/lab_pin.sym} 635 490 0 0 {name=l79 lab=TEBUS}
N 690 520 635 520 {lab=VSS}
C {devices/lab_pin.sym} 635 520 0 0 {name=l80 lab=VSS}
N 690 550 635 550 {lab=WORD5}
C {devices/lab_pin.sym} 635 550 0 0 {name=l81 lab=WORD5}
N 910 490 975 490 {lab=ROWCTRL5}
C {devices/lab_pin.sym} 975 490 0 0 {name=l82 lab=ROWCTRL5}
N 910 520 975 520 {lab=VDD}
C {devices/lab_pin.sym} 975 520 0 0 {name=l83 lab=VDD}
N 910 550 975 550 {lab=VSS}
C {devices/lab_pin.sym} 975 550 0 0 {name=l84 lab=VSS}
C {driver_filter.sym} 1400 1200 0 0 {name=XGATE6 GAIN="3.3" TAU="1u"}
N 1290 1185 1235 1185 {lab=SL6}
C {devices/lab_pin.sym} 1235 1185 0 0 {name=l85 lab=SL6}
N 1290 1215 1235 1215 {lab=GATE6}
C {devices/lab_pin.sym} 1235 1215 0 0 {name=l86 lab=GATE6}
N 1510 1185 1575 1185 {lab=VSS}
C {devices/lab_pin.sym} 1575 1185 0 0 {name=l87 lab=VSS}
C {driver_filter.sym} 2000 1200 0 0 {name=XROWCTRL6 GAIN="3.3" TAU="1u"}
N 1890 1185 1835 1185 {lab=SL6}
C {devices/lab_pin.sym} 1835 1185 0 0 {name=l88 lab=SL6}
N 1890 1215 1835 1215 {lab=ROWCTRL6}
C {devices/lab_pin.sym} 1835 1215 0 0 {name=l89 lab=ROWCTRL6}
N 2110 1185 2175 1185 {lab=VSS}
C {devices/lab_pin.sym} 2175 1185 0 0 {name=l90 lab=VSS}
C {mux2.sym} 1400 520 0 0 {name=XROW6 DRIVE="16"}
N 1290 490 1235 490 {lab=TEBUS}
C {devices/lab_pin.sym} 1235 490 0 0 {name=l91 lab=TEBUS}
N 1290 520 1235 520 {lab=VSS}
C {devices/lab_pin.sym} 1235 520 0 0 {name=l92 lab=VSS}
N 1290 550 1235 550 {lab=WORD6}
C {devices/lab_pin.sym} 1235 550 0 0 {name=l93 lab=WORD6}
N 1510 490 1575 490 {lab=ROWCTRL6}
C {devices/lab_pin.sym} 1575 490 0 0 {name=l94 lab=ROWCTRL6}
N 1510 520 1575 520 {lab=VDD}
C {devices/lab_pin.sym} 1575 520 0 0 {name=l95 lab=VDD}
N 1510 550 1575 550 {lab=VSS}
C {devices/lab_pin.sym} 1575 550 0 0 {name=l96 lab=VSS}
C {driver_filter.sym} 2600 1200 0 0 {name=XGATE7 GAIN="3.3" TAU="1u"}
N 2490 1185 2435 1185 {lab=SL7}
C {devices/lab_pin.sym} 2435 1185 0 0 {name=l97 lab=SL7}
N 2490 1215 2435 1215 {lab=GATE7}
C {devices/lab_pin.sym} 2435 1215 0 0 {name=l98 lab=GATE7}
N 2710 1185 2775 1185 {lab=VSS}
C {devices/lab_pin.sym} 2775 1185 0 0 {name=l99 lab=VSS}
C {driver_filter.sym} 3200 1200 0 0 {name=XROWCTRL7 GAIN="3.3" TAU="1u"}
N 3090 1185 3035 1185 {lab=SL7}
C {devices/lab_pin.sym} 3035 1185 0 0 {name=l100 lab=SL7}
N 3090 1215 3035 1215 {lab=ROWCTRL7}
C {devices/lab_pin.sym} 3035 1215 0 0 {name=l101 lab=ROWCTRL7}
N 3310 1185 3375 1185 {lab=VSS}
C {devices/lab_pin.sym} 3375 1185 0 0 {name=l102 lab=VSS}
C {mux2.sym} 2000 520 0 0 {name=XROW7 DRIVE="16"}
N 1890 490 1835 490 {lab=TEBUS}
C {devices/lab_pin.sym} 1835 490 0 0 {name=l103 lab=TEBUS}
N 1890 520 1835 520 {lab=VSS}
C {devices/lab_pin.sym} 1835 520 0 0 {name=l104 lab=VSS}
N 1890 550 1835 550 {lab=WORD7}
C {devices/lab_pin.sym} 1835 550 0 0 {name=l105 lab=WORD7}
N 2110 490 2175 490 {lab=ROWCTRL7}
C {devices/lab_pin.sym} 2175 490 0 0 {name=l106 lab=ROWCTRL7}
N 2110 520 2175 520 {lab=VDD}
C {devices/lab_pin.sym} 2175 520 0 0 {name=l107 lab=VDD}
N 2110 550 2175 550 {lab=VSS}
C {devices/lab_pin.sym} 2175 550 0 0 {name=l108 lab=VSS}
C {array_8x16.sym} 4000 650 0 0 {name=XARRAY}
N 3890 410 3835 410 {lab=WORD0}
C {devices/lab_pin.sym} 3835 410 0 0 {name=l109 lab=WORD0}
N 3890 440 3835 440 {lab=WORD1}
C {devices/lab_pin.sym} 3835 440 0 0 {name=l110 lab=WORD1}
N 3890 470 3835 470 {lab=WORD2}
C {devices/lab_pin.sym} 3835 470 0 0 {name=l111 lab=WORD2}
N 3890 500 3835 500 {lab=WORD3}
C {devices/lab_pin.sym} 3835 500 0 0 {name=l112 lab=WORD3}
N 3890 530 3835 530 {lab=WORD4}
C {devices/lab_pin.sym} 3835 530 0 0 {name=l113 lab=WORD4}
N 3890 560 3835 560 {lab=WORD5}
C {devices/lab_pin.sym} 3835 560 0 0 {name=l114 lab=WORD5}
N 3890 590 3835 590 {lab=WORD6}
C {devices/lab_pin.sym} 3835 590 0 0 {name=l115 lab=WORD6}
N 3890 620 3835 620 {lab=WORD7}
C {devices/lab_pin.sym} 3835 620 0 0 {name=l116 lab=WORD7}
N 3890 650 3835 650 {lab=GATE0}
C {devices/lab_pin.sym} 3835 650 0 0 {name=l117 lab=GATE0}
N 3890 680 3835 680 {lab=GATE1}
C {devices/lab_pin.sym} 3835 680 0 0 {name=l118 lab=GATE1}
N 3890 710 3835 710 {lab=GATE2}
C {devices/lab_pin.sym} 3835 710 0 0 {name=l119 lab=GATE2}
N 3890 740 3835 740 {lab=GATE3}
C {devices/lab_pin.sym} 3835 740 0 0 {name=l120 lab=GATE3}
N 3890 770 3835 770 {lab=GATE4}
C {devices/lab_pin.sym} 3835 770 0 0 {name=l121 lab=GATE4}
N 3890 800 3835 800 {lab=GATE5}
C {devices/lab_pin.sym} 3835 800 0 0 {name=l122 lab=GATE5}
N 3890 830 3835 830 {lab=GATE6}
C {devices/lab_pin.sym} 3835 830 0 0 {name=l123 lab=GATE6}
N 3890 860 3835 860 {lab=GATE7}
C {devices/lab_pin.sym} 3835 860 0 0 {name=l124 lab=GATE7}
N 3890 890 3835 890 {lab=BL0}
C {devices/lab_pin.sym} 3835 890 0 0 {name=l125 lab=BL0}
N 4110 410 4175 410 {lab=BL1}
C {devices/lab_pin.sym} 4175 410 0 0 {name=l126 lab=BL1}
N 4110 440 4175 440 {lab=BL2}
C {devices/lab_pin.sym} 4175 440 0 0 {name=l127 lab=BL2}
N 4110 470 4175 470 {lab=BL3}
C {devices/lab_pin.sym} 4175 470 0 0 {name=l128 lab=BL3}
N 4110 500 4175 500 {lab=BL4}
C {devices/lab_pin.sym} 4175 500 0 0 {name=l129 lab=BL4}
N 4110 530 4175 530 {lab=BL5}
C {devices/lab_pin.sym} 4175 530 0 0 {name=l130 lab=BL5}
N 4110 560 4175 560 {lab=BL6}
C {devices/lab_pin.sym} 4175 560 0 0 {name=l131 lab=BL6}
N 4110 590 4175 590 {lab=BL7}
C {devices/lab_pin.sym} 4175 590 0 0 {name=l132 lab=BL7}
N 4110 620 4175 620 {lab=BL8}
C {devices/lab_pin.sym} 4175 620 0 0 {name=l133 lab=BL8}
N 4110 650 4175 650 {lab=BL9}
C {devices/lab_pin.sym} 4175 650 0 0 {name=l134 lab=BL9}
N 4110 680 4175 680 {lab=BL10}
C {devices/lab_pin.sym} 4175 680 0 0 {name=l135 lab=BL10}
N 4110 710 4175 710 {lab=BL11}
C {devices/lab_pin.sym} 4175 710 0 0 {name=l136 lab=BL11}
N 4110 740 4175 740 {lab=BL12}
C {devices/lab_pin.sym} 4175 740 0 0 {name=l137 lab=BL12}
N 4110 770 4175 770 {lab=BL13}
C {devices/lab_pin.sym} 4175 770 0 0 {name=l138 lab=BL13}
N 4110 800 4175 800 {lab=BL14}
C {devices/lab_pin.sym} 4175 800 0 0 {name=l139 lab=BL14}
N 4110 830 4175 830 {lab=BL15}
C {devices/lab_pin.sym} 4175 830 0 0 {name=l140 lab=BL15}
N 4110 860 4175 860 {lab=VSS}
C {devices/lab_pin.sym} 4175 860 0 0 {name=l141 lab=VSS}
C {driver_filter.sym} 200 1350 0 0 {name=XCOLCTRL0 GAIN="3.3" TAU="1u"}
N 90 1335 35 1335 {lab=EN0}
C {devices/lab_pin.sym} 35 1335 0 0 {name=l142 lab=EN0}
N 90 1365 35 1365 {lab=COLCTRL0}
C {devices/lab_pin.sym} 35 1365 0 0 {name=l143 lab=COLCTRL0}
N 310 1335 375 1335 {lab=VSS}
C {devices/lab_pin.sym} 375 1335 0 0 {name=l144 lab=VSS}
C {column_readout.sym} 200 1900 0 0 {name=XCOL0}
N 90 1825 35 1825 {lab=BL0}
C {devices/lab_pin.sym} 35 1825 0 0 {name=l145 lab=BL0}
N 90 1855 35 1855 {lab=REF}
C {devices/lab_pin.sym} 35 1855 0 0 {name=l146 lab=REF}
N 90 1885 35 1885 {lab=TEBUS}
C {devices/lab_pin.sym} 35 1885 0 0 {name=l147 lab=TEBUS}
N 90 1915 35 1915 {lab=BIAS}
C {devices/lab_pin.sym} 35 1915 0 0 {name=l148 lab=BIAS}
N 90 1945 35 1945 {lab=POL}
C {devices/lab_pin.sym} 35 1945 0 0 {name=l149 lab=POL}
N 90 1975 35 1975 {lab=COLCTRL0}
C {devices/lab_pin.sym} 35 1975 0 0 {name=l150 lab=COLCTRL0}
N 310 1825 375 1825 {lab=EN0}
C {devices/lab_pin.sym} 375 1825 0 0 {name=l151 lab=EN0}
N 310 1855 375 1855 {lab=SENSE0}
C {devices/lab_pin.sym} 375 1855 0 0 {name=l152 lab=SENSE0}
N 310 1885 375 1885 {lab=READ0}
C {devices/lab_pin.sym} 375 1885 0 0 {name=l153 lab=READ0}
N 310 1915 375 1915 {lab=VDD}
C {devices/lab_pin.sym} 375 1915 0 0 {name=l154 lab=VDD}
N 310 1945 375 1945 {lab=VREAD}
C {devices/lab_pin.sym} 375 1945 0 0 {name=l155 lab=VREAD}
N 310 1975 375 1975 {lab=VSS}
C {devices/lab_pin.sym} 375 1975 0 0 {name=l156 lab=VSS}
C {driver_filter.sym} 800 1350 0 0 {name=XCOLCTRL1 GAIN="3.3" TAU="1u"}
N 690 1335 635 1335 {lab=EN1}
C {devices/lab_pin.sym} 635 1335 0 0 {name=l157 lab=EN1}
N 690 1365 635 1365 {lab=COLCTRL1}
C {devices/lab_pin.sym} 635 1365 0 0 {name=l158 lab=COLCTRL1}
N 910 1335 975 1335 {lab=VSS}
C {devices/lab_pin.sym} 975 1335 0 0 {name=l159 lab=VSS}
C {column_readout.sym} 800 1900 0 0 {name=XCOL1}
N 690 1825 635 1825 {lab=BL1}
C {devices/lab_pin.sym} 635 1825 0 0 {name=l160 lab=BL1}
N 690 1855 635 1855 {lab=REF}
C {devices/lab_pin.sym} 635 1855 0 0 {name=l161 lab=REF}
N 690 1885 635 1885 {lab=TEBUS}
C {devices/lab_pin.sym} 635 1885 0 0 {name=l162 lab=TEBUS}
N 690 1915 635 1915 {lab=BIAS}
C {devices/lab_pin.sym} 635 1915 0 0 {name=l163 lab=BIAS}
N 690 1945 635 1945 {lab=POL}
C {devices/lab_pin.sym} 635 1945 0 0 {name=l164 lab=POL}
N 690 1975 635 1975 {lab=COLCTRL1}
C {devices/lab_pin.sym} 635 1975 0 0 {name=l165 lab=COLCTRL1}
N 910 1825 975 1825 {lab=EN1}
C {devices/lab_pin.sym} 975 1825 0 0 {name=l166 lab=EN1}
N 910 1855 975 1855 {lab=SENSE1}
C {devices/lab_pin.sym} 975 1855 0 0 {name=l167 lab=SENSE1}
N 910 1885 975 1885 {lab=READ1}
C {devices/lab_pin.sym} 975 1885 0 0 {name=l168 lab=READ1}
N 910 1915 975 1915 {lab=VDD}
C {devices/lab_pin.sym} 975 1915 0 0 {name=l169 lab=VDD}
N 910 1945 975 1945 {lab=VREAD}
C {devices/lab_pin.sym} 975 1945 0 0 {name=l170 lab=VREAD}
N 910 1975 975 1975 {lab=VSS}
C {devices/lab_pin.sym} 975 1975 0 0 {name=l171 lab=VSS}
C {driver_filter.sym} 1400 1350 0 0 {name=XCOLCTRL2 GAIN="3.3" TAU="1u"}
N 1290 1335 1235 1335 {lab=EN2}
C {devices/lab_pin.sym} 1235 1335 0 0 {name=l172 lab=EN2}
N 1290 1365 1235 1365 {lab=COLCTRL2}
C {devices/lab_pin.sym} 1235 1365 0 0 {name=l173 lab=COLCTRL2}
N 1510 1335 1575 1335 {lab=VSS}
C {devices/lab_pin.sym} 1575 1335 0 0 {name=l174 lab=VSS}
C {column_readout.sym} 1400 1900 0 0 {name=XCOL2}
N 1290 1825 1235 1825 {lab=BL2}
C {devices/lab_pin.sym} 1235 1825 0 0 {name=l175 lab=BL2}
N 1290 1855 1235 1855 {lab=REF}
C {devices/lab_pin.sym} 1235 1855 0 0 {name=l176 lab=REF}
N 1290 1885 1235 1885 {lab=TEBUS}
C {devices/lab_pin.sym} 1235 1885 0 0 {name=l177 lab=TEBUS}
N 1290 1915 1235 1915 {lab=BIAS}
C {devices/lab_pin.sym} 1235 1915 0 0 {name=l178 lab=BIAS}
N 1290 1945 1235 1945 {lab=POL}
C {devices/lab_pin.sym} 1235 1945 0 0 {name=l179 lab=POL}
N 1290 1975 1235 1975 {lab=COLCTRL2}
C {devices/lab_pin.sym} 1235 1975 0 0 {name=l180 lab=COLCTRL2}
N 1510 1825 1575 1825 {lab=EN2}
C {devices/lab_pin.sym} 1575 1825 0 0 {name=l181 lab=EN2}
N 1510 1855 1575 1855 {lab=SENSE2}
C {devices/lab_pin.sym} 1575 1855 0 0 {name=l182 lab=SENSE2}
N 1510 1885 1575 1885 {lab=READ2}
C {devices/lab_pin.sym} 1575 1885 0 0 {name=l183 lab=READ2}
N 1510 1915 1575 1915 {lab=VDD}
C {devices/lab_pin.sym} 1575 1915 0 0 {name=l184 lab=VDD}
N 1510 1945 1575 1945 {lab=VREAD}
C {devices/lab_pin.sym} 1575 1945 0 0 {name=l185 lab=VREAD}
N 1510 1975 1575 1975 {lab=VSS}
C {devices/lab_pin.sym} 1575 1975 0 0 {name=l186 lab=VSS}
C {driver_filter.sym} 2000 1350 0 0 {name=XCOLCTRL3 GAIN="3.3" TAU="1u"}
N 1890 1335 1835 1335 {lab=EN3}
C {devices/lab_pin.sym} 1835 1335 0 0 {name=l187 lab=EN3}
N 1890 1365 1835 1365 {lab=COLCTRL3}
C {devices/lab_pin.sym} 1835 1365 0 0 {name=l188 lab=COLCTRL3}
N 2110 1335 2175 1335 {lab=VSS}
C {devices/lab_pin.sym} 2175 1335 0 0 {name=l189 lab=VSS}
C {column_readout.sym} 2000 1900 0 0 {name=XCOL3}
N 1890 1825 1835 1825 {lab=BL3}
C {devices/lab_pin.sym} 1835 1825 0 0 {name=l190 lab=BL3}
N 1890 1855 1835 1855 {lab=REF}
C {devices/lab_pin.sym} 1835 1855 0 0 {name=l191 lab=REF}
N 1890 1885 1835 1885 {lab=TEBUS}
C {devices/lab_pin.sym} 1835 1885 0 0 {name=l192 lab=TEBUS}
N 1890 1915 1835 1915 {lab=BIAS}
C {devices/lab_pin.sym} 1835 1915 0 0 {name=l193 lab=BIAS}
N 1890 1945 1835 1945 {lab=POL}
C {devices/lab_pin.sym} 1835 1945 0 0 {name=l194 lab=POL}
N 1890 1975 1835 1975 {lab=COLCTRL3}
C {devices/lab_pin.sym} 1835 1975 0 0 {name=l195 lab=COLCTRL3}
N 2110 1825 2175 1825 {lab=EN3}
C {devices/lab_pin.sym} 2175 1825 0 0 {name=l196 lab=EN3}
N 2110 1855 2175 1855 {lab=SENSE3}
C {devices/lab_pin.sym} 2175 1855 0 0 {name=l197 lab=SENSE3}
N 2110 1885 2175 1885 {lab=READ3}
C {devices/lab_pin.sym} 2175 1885 0 0 {name=l198 lab=READ3}
N 2110 1915 2175 1915 {lab=VDD}
C {devices/lab_pin.sym} 2175 1915 0 0 {name=l199 lab=VDD}
N 2110 1945 2175 1945 {lab=VREAD}
C {devices/lab_pin.sym} 2175 1945 0 0 {name=l200 lab=VREAD}
N 2110 1975 2175 1975 {lab=VSS}
C {devices/lab_pin.sym} 2175 1975 0 0 {name=l201 lab=VSS}
C {driver_filter.sym} 2600 1350 0 0 {name=XCOLCTRL4 GAIN="3.3" TAU="1u"}
N 2490 1335 2435 1335 {lab=EN4}
C {devices/lab_pin.sym} 2435 1335 0 0 {name=l202 lab=EN4}
N 2490 1365 2435 1365 {lab=COLCTRL4}
C {devices/lab_pin.sym} 2435 1365 0 0 {name=l203 lab=COLCTRL4}
N 2710 1335 2775 1335 {lab=VSS}
C {devices/lab_pin.sym} 2775 1335 0 0 {name=l204 lab=VSS}
C {column_readout.sym} 200 2330 0 0 {name=XCOL4}
N 90 2255 35 2255 {lab=BL4}
C {devices/lab_pin.sym} 35 2255 0 0 {name=l205 lab=BL4}
N 90 2285 35 2285 {lab=REF}
C {devices/lab_pin.sym} 35 2285 0 0 {name=l206 lab=REF}
N 90 2315 35 2315 {lab=TEBUS}
C {devices/lab_pin.sym} 35 2315 0 0 {name=l207 lab=TEBUS}
N 90 2345 35 2345 {lab=BIAS}
C {devices/lab_pin.sym} 35 2345 0 0 {name=l208 lab=BIAS}
N 90 2375 35 2375 {lab=POL}
C {devices/lab_pin.sym} 35 2375 0 0 {name=l209 lab=POL}
N 90 2405 35 2405 {lab=COLCTRL4}
C {devices/lab_pin.sym} 35 2405 0 0 {name=l210 lab=COLCTRL4}
N 310 2255 375 2255 {lab=EN4}
C {devices/lab_pin.sym} 375 2255 0 0 {name=l211 lab=EN4}
N 310 2285 375 2285 {lab=SENSE4}
C {devices/lab_pin.sym} 375 2285 0 0 {name=l212 lab=SENSE4}
N 310 2315 375 2315 {lab=READ4}
C {devices/lab_pin.sym} 375 2315 0 0 {name=l213 lab=READ4}
N 310 2345 375 2345 {lab=VDD}
C {devices/lab_pin.sym} 375 2345 0 0 {name=l214 lab=VDD}
N 310 2375 375 2375 {lab=VREAD}
C {devices/lab_pin.sym} 375 2375 0 0 {name=l215 lab=VREAD}
N 310 2405 375 2405 {lab=VSS}
C {devices/lab_pin.sym} 375 2405 0 0 {name=l216 lab=VSS}
C {driver_filter.sym} 3200 1350 0 0 {name=XCOLCTRL5 GAIN="3.3" TAU="1u"}
N 3090 1335 3035 1335 {lab=EN5}
C {devices/lab_pin.sym} 3035 1335 0 0 {name=l217 lab=EN5}
N 3090 1365 3035 1365 {lab=COLCTRL5}
C {devices/lab_pin.sym} 3035 1365 0 0 {name=l218 lab=COLCTRL5}
N 3310 1335 3375 1335 {lab=VSS}
C {devices/lab_pin.sym} 3375 1335 0 0 {name=l219 lab=VSS}
C {column_readout.sym} 800 2330 0 0 {name=XCOL5}
N 690 2255 635 2255 {lab=BL5}
C {devices/lab_pin.sym} 635 2255 0 0 {name=l220 lab=BL5}
N 690 2285 635 2285 {lab=REF}
C {devices/lab_pin.sym} 635 2285 0 0 {name=l221 lab=REF}
N 690 2315 635 2315 {lab=TEBUS}
C {devices/lab_pin.sym} 635 2315 0 0 {name=l222 lab=TEBUS}
N 690 2345 635 2345 {lab=BIAS}
C {devices/lab_pin.sym} 635 2345 0 0 {name=l223 lab=BIAS}
N 690 2375 635 2375 {lab=POL}
C {devices/lab_pin.sym} 635 2375 0 0 {name=l224 lab=POL}
N 690 2405 635 2405 {lab=COLCTRL5}
C {devices/lab_pin.sym} 635 2405 0 0 {name=l225 lab=COLCTRL5}
N 910 2255 975 2255 {lab=EN5}
C {devices/lab_pin.sym} 975 2255 0 0 {name=l226 lab=EN5}
N 910 2285 975 2285 {lab=SENSE5}
C {devices/lab_pin.sym} 975 2285 0 0 {name=l227 lab=SENSE5}
N 910 2315 975 2315 {lab=READ5}
C {devices/lab_pin.sym} 975 2315 0 0 {name=l228 lab=READ5}
N 910 2345 975 2345 {lab=VDD}
C {devices/lab_pin.sym} 975 2345 0 0 {name=l229 lab=VDD}
N 910 2375 975 2375 {lab=VREAD}
C {devices/lab_pin.sym} 975 2375 0 0 {name=l230 lab=VREAD}
N 910 2405 975 2405 {lab=VSS}
C {devices/lab_pin.sym} 975 2405 0 0 {name=l231 lab=VSS}
C {driver_filter.sym} 200 1500 0 0 {name=XCOLCTRL6 GAIN="3.3" TAU="1u"}
N 90 1485 35 1485 {lab=EN6}
C {devices/lab_pin.sym} 35 1485 0 0 {name=l232 lab=EN6}
N 90 1515 35 1515 {lab=COLCTRL6}
C {devices/lab_pin.sym} 35 1515 0 0 {name=l233 lab=COLCTRL6}
N 310 1485 375 1485 {lab=VSS}
C {devices/lab_pin.sym} 375 1485 0 0 {name=l234 lab=VSS}
C {column_readout.sym} 1400 2330 0 0 {name=XCOL6}
N 1290 2255 1235 2255 {lab=BL6}
C {devices/lab_pin.sym} 1235 2255 0 0 {name=l235 lab=BL6}
N 1290 2285 1235 2285 {lab=REF}
C {devices/lab_pin.sym} 1235 2285 0 0 {name=l236 lab=REF}
N 1290 2315 1235 2315 {lab=TEBUS}
C {devices/lab_pin.sym} 1235 2315 0 0 {name=l237 lab=TEBUS}
N 1290 2345 1235 2345 {lab=BIAS}
C {devices/lab_pin.sym} 1235 2345 0 0 {name=l238 lab=BIAS}
N 1290 2375 1235 2375 {lab=POL}
C {devices/lab_pin.sym} 1235 2375 0 0 {name=l239 lab=POL}
N 1290 2405 1235 2405 {lab=COLCTRL6}
C {devices/lab_pin.sym} 1235 2405 0 0 {name=l240 lab=COLCTRL6}
N 1510 2255 1575 2255 {lab=EN6}
C {devices/lab_pin.sym} 1575 2255 0 0 {name=l241 lab=EN6}
N 1510 2285 1575 2285 {lab=SENSE6}
C {devices/lab_pin.sym} 1575 2285 0 0 {name=l242 lab=SENSE6}
N 1510 2315 1575 2315 {lab=READ6}
C {devices/lab_pin.sym} 1575 2315 0 0 {name=l243 lab=READ6}
N 1510 2345 1575 2345 {lab=VDD}
C {devices/lab_pin.sym} 1575 2345 0 0 {name=l244 lab=VDD}
N 1510 2375 1575 2375 {lab=VREAD}
C {devices/lab_pin.sym} 1575 2375 0 0 {name=l245 lab=VREAD}
N 1510 2405 1575 2405 {lab=VSS}
C {devices/lab_pin.sym} 1575 2405 0 0 {name=l246 lab=VSS}
C {driver_filter.sym} 800 1500 0 0 {name=XCOLCTRL7 GAIN="3.3" TAU="1u"}
N 690 1485 635 1485 {lab=EN7}
C {devices/lab_pin.sym} 635 1485 0 0 {name=l247 lab=EN7}
N 690 1515 635 1515 {lab=COLCTRL7}
C {devices/lab_pin.sym} 635 1515 0 0 {name=l248 lab=COLCTRL7}
N 910 1485 975 1485 {lab=VSS}
C {devices/lab_pin.sym} 975 1485 0 0 {name=l249 lab=VSS}
C {column_readout.sym} 2000 2330 0 0 {name=XCOL7}
N 1890 2255 1835 2255 {lab=BL7}
C {devices/lab_pin.sym} 1835 2255 0 0 {name=l250 lab=BL7}
N 1890 2285 1835 2285 {lab=REF}
C {devices/lab_pin.sym} 1835 2285 0 0 {name=l251 lab=REF}
N 1890 2315 1835 2315 {lab=TEBUS}
C {devices/lab_pin.sym} 1835 2315 0 0 {name=l252 lab=TEBUS}
N 1890 2345 1835 2345 {lab=BIAS}
C {devices/lab_pin.sym} 1835 2345 0 0 {name=l253 lab=BIAS}
N 1890 2375 1835 2375 {lab=POL}
C {devices/lab_pin.sym} 1835 2375 0 0 {name=l254 lab=POL}
N 1890 2405 1835 2405 {lab=COLCTRL7}
C {devices/lab_pin.sym} 1835 2405 0 0 {name=l255 lab=COLCTRL7}
N 2110 2255 2175 2255 {lab=EN7}
C {devices/lab_pin.sym} 2175 2255 0 0 {name=l256 lab=EN7}
N 2110 2285 2175 2285 {lab=SENSE7}
C {devices/lab_pin.sym} 2175 2285 0 0 {name=l257 lab=SENSE7}
N 2110 2315 2175 2315 {lab=READ7}
C {devices/lab_pin.sym} 2175 2315 0 0 {name=l258 lab=READ7}
N 2110 2345 2175 2345 {lab=VDD}
C {devices/lab_pin.sym} 2175 2345 0 0 {name=l259 lab=VDD}
N 2110 2375 2175 2375 {lab=VREAD}
C {devices/lab_pin.sym} 2175 2375 0 0 {name=l260 lab=VREAD}
N 2110 2405 2175 2405 {lab=VSS}
C {devices/lab_pin.sym} 2175 2405 0 0 {name=l261 lab=VSS}
C {driver_filter.sym} 1400 1500 0 0 {name=XCOLCTRL8 GAIN="3.3" TAU="1u"}
N 1290 1485 1235 1485 {lab=EN8}
C {devices/lab_pin.sym} 1235 1485 0 0 {name=l262 lab=EN8}
N 1290 1515 1235 1515 {lab=COLCTRL8}
C {devices/lab_pin.sym} 1235 1515 0 0 {name=l263 lab=COLCTRL8}
N 1510 1485 1575 1485 {lab=VSS}
C {devices/lab_pin.sym} 1575 1485 0 0 {name=l264 lab=VSS}
C {column_readout.sym} 200 2760 0 0 {name=XCOL8}
N 90 2685 35 2685 {lab=BL8}
C {devices/lab_pin.sym} 35 2685 0 0 {name=l265 lab=BL8}
N 90 2715 35 2715 {lab=REF}
C {devices/lab_pin.sym} 35 2715 0 0 {name=l266 lab=REF}
N 90 2745 35 2745 {lab=TEBUS}
C {devices/lab_pin.sym} 35 2745 0 0 {name=l267 lab=TEBUS}
N 90 2775 35 2775 {lab=BIAS}
C {devices/lab_pin.sym} 35 2775 0 0 {name=l268 lab=BIAS}
N 90 2805 35 2805 {lab=POL}
C {devices/lab_pin.sym} 35 2805 0 0 {name=l269 lab=POL}
N 90 2835 35 2835 {lab=COLCTRL8}
C {devices/lab_pin.sym} 35 2835 0 0 {name=l270 lab=COLCTRL8}
N 310 2685 375 2685 {lab=EN8}
C {devices/lab_pin.sym} 375 2685 0 0 {name=l271 lab=EN8}
N 310 2715 375 2715 {lab=SENSE8}
C {devices/lab_pin.sym} 375 2715 0 0 {name=l272 lab=SENSE8}
N 310 2745 375 2745 {lab=READ8}
C {devices/lab_pin.sym} 375 2745 0 0 {name=l273 lab=READ8}
N 310 2775 375 2775 {lab=VDD}
C {devices/lab_pin.sym} 375 2775 0 0 {name=l274 lab=VDD}
N 310 2805 375 2805 {lab=VREAD}
C {devices/lab_pin.sym} 375 2805 0 0 {name=l275 lab=VREAD}
N 310 2835 375 2835 {lab=VSS}
C {devices/lab_pin.sym} 375 2835 0 0 {name=l276 lab=VSS}
C {driver_filter.sym} 2000 1500 0 0 {name=XCOLCTRL9 GAIN="3.3" TAU="1u"}
N 1890 1485 1835 1485 {lab=EN9}
C {devices/lab_pin.sym} 1835 1485 0 0 {name=l277 lab=EN9}
N 1890 1515 1835 1515 {lab=COLCTRL9}
C {devices/lab_pin.sym} 1835 1515 0 0 {name=l278 lab=COLCTRL9}
N 2110 1485 2175 1485 {lab=VSS}
C {devices/lab_pin.sym} 2175 1485 0 0 {name=l279 lab=VSS}
C {column_readout.sym} 800 2760 0 0 {name=XCOL9}
N 690 2685 635 2685 {lab=BL9}
C {devices/lab_pin.sym} 635 2685 0 0 {name=l280 lab=BL9}
N 690 2715 635 2715 {lab=REF}
C {devices/lab_pin.sym} 635 2715 0 0 {name=l281 lab=REF}
N 690 2745 635 2745 {lab=TEBUS}
C {devices/lab_pin.sym} 635 2745 0 0 {name=l282 lab=TEBUS}
N 690 2775 635 2775 {lab=BIAS}
C {devices/lab_pin.sym} 635 2775 0 0 {name=l283 lab=BIAS}
N 690 2805 635 2805 {lab=POL}
C {devices/lab_pin.sym} 635 2805 0 0 {name=l284 lab=POL}
N 690 2835 635 2835 {lab=COLCTRL9}
C {devices/lab_pin.sym} 635 2835 0 0 {name=l285 lab=COLCTRL9}
N 910 2685 975 2685 {lab=EN9}
C {devices/lab_pin.sym} 975 2685 0 0 {name=l286 lab=EN9}
N 910 2715 975 2715 {lab=SENSE9}
C {devices/lab_pin.sym} 975 2715 0 0 {name=l287 lab=SENSE9}
N 910 2745 975 2745 {lab=READ9}
C {devices/lab_pin.sym} 975 2745 0 0 {name=l288 lab=READ9}
N 910 2775 975 2775 {lab=VDD}
C {devices/lab_pin.sym} 975 2775 0 0 {name=l289 lab=VDD}
N 910 2805 975 2805 {lab=VREAD}
C {devices/lab_pin.sym} 975 2805 0 0 {name=l290 lab=VREAD}
N 910 2835 975 2835 {lab=VSS}
C {devices/lab_pin.sym} 975 2835 0 0 {name=l291 lab=VSS}
C {driver_filter.sym} 2600 1500 0 0 {name=XCOLCTRL10 GAIN="3.3" TAU="1u"}
N 2490 1485 2435 1485 {lab=EN10}
C {devices/lab_pin.sym} 2435 1485 0 0 {name=l292 lab=EN10}
N 2490 1515 2435 1515 {lab=COLCTRL10}
C {devices/lab_pin.sym} 2435 1515 0 0 {name=l293 lab=COLCTRL10}
N 2710 1485 2775 1485 {lab=VSS}
C {devices/lab_pin.sym} 2775 1485 0 0 {name=l294 lab=VSS}
C {column_readout.sym} 1400 2760 0 0 {name=XCOL10}
N 1290 2685 1235 2685 {lab=BL10}
C {devices/lab_pin.sym} 1235 2685 0 0 {name=l295 lab=BL10}
N 1290 2715 1235 2715 {lab=REF}
C {devices/lab_pin.sym} 1235 2715 0 0 {name=l296 lab=REF}
N 1290 2745 1235 2745 {lab=TEBUS}
C {devices/lab_pin.sym} 1235 2745 0 0 {name=l297 lab=TEBUS}
N 1290 2775 1235 2775 {lab=BIAS}
C {devices/lab_pin.sym} 1235 2775 0 0 {name=l298 lab=BIAS}
N 1290 2805 1235 2805 {lab=POL}
C {devices/lab_pin.sym} 1235 2805 0 0 {name=l299 lab=POL}
N 1290 2835 1235 2835 {lab=COLCTRL10}
C {devices/lab_pin.sym} 1235 2835 0 0 {name=l300 lab=COLCTRL10}
N 1510 2685 1575 2685 {lab=EN10}
C {devices/lab_pin.sym} 1575 2685 0 0 {name=l301 lab=EN10}
N 1510 2715 1575 2715 {lab=SENSE10}
C {devices/lab_pin.sym} 1575 2715 0 0 {name=l302 lab=SENSE10}
N 1510 2745 1575 2745 {lab=READ10}
C {devices/lab_pin.sym} 1575 2745 0 0 {name=l303 lab=READ10}
N 1510 2775 1575 2775 {lab=VDD}
C {devices/lab_pin.sym} 1575 2775 0 0 {name=l304 lab=VDD}
N 1510 2805 1575 2805 {lab=VREAD}
C {devices/lab_pin.sym} 1575 2805 0 0 {name=l305 lab=VREAD}
N 1510 2835 1575 2835 {lab=VSS}
C {devices/lab_pin.sym} 1575 2835 0 0 {name=l306 lab=VSS}
C {driver_filter.sym} 3200 1500 0 0 {name=XCOLCTRL11 GAIN="3.3" TAU="1u"}
N 3090 1485 3035 1485 {lab=EN11}
C {devices/lab_pin.sym} 3035 1485 0 0 {name=l307 lab=EN11}
N 3090 1515 3035 1515 {lab=COLCTRL11}
C {devices/lab_pin.sym} 3035 1515 0 0 {name=l308 lab=COLCTRL11}
N 3310 1485 3375 1485 {lab=VSS}
C {devices/lab_pin.sym} 3375 1485 0 0 {name=l309 lab=VSS}
C {column_readout.sym} 2000 2760 0 0 {name=XCOL11}
N 1890 2685 1835 2685 {lab=BL11}
C {devices/lab_pin.sym} 1835 2685 0 0 {name=l310 lab=BL11}
N 1890 2715 1835 2715 {lab=REF}
C {devices/lab_pin.sym} 1835 2715 0 0 {name=l311 lab=REF}
N 1890 2745 1835 2745 {lab=TEBUS}
C {devices/lab_pin.sym} 1835 2745 0 0 {name=l312 lab=TEBUS}
N 1890 2775 1835 2775 {lab=BIAS}
C {devices/lab_pin.sym} 1835 2775 0 0 {name=l313 lab=BIAS}
N 1890 2805 1835 2805 {lab=POL}
C {devices/lab_pin.sym} 1835 2805 0 0 {name=l314 lab=POL}
N 1890 2835 1835 2835 {lab=COLCTRL11}
C {devices/lab_pin.sym} 1835 2835 0 0 {name=l315 lab=COLCTRL11}
N 2110 2685 2175 2685 {lab=EN11}
C {devices/lab_pin.sym} 2175 2685 0 0 {name=l316 lab=EN11}
N 2110 2715 2175 2715 {lab=SENSE11}
C {devices/lab_pin.sym} 2175 2715 0 0 {name=l317 lab=SENSE11}
N 2110 2745 2175 2745 {lab=READ11}
C {devices/lab_pin.sym} 2175 2745 0 0 {name=l318 lab=READ11}
N 2110 2775 2175 2775 {lab=VDD}
C {devices/lab_pin.sym} 2175 2775 0 0 {name=l319 lab=VDD}
N 2110 2805 2175 2805 {lab=VREAD}
C {devices/lab_pin.sym} 2175 2805 0 0 {name=l320 lab=VREAD}
N 2110 2835 2175 2835 {lab=VSS}
C {devices/lab_pin.sym} 2175 2835 0 0 {name=l321 lab=VSS}
C {driver_filter.sym} 200 1650 0 0 {name=XCOLCTRL12 GAIN="3.3" TAU="1u"}
N 90 1635 35 1635 {lab=EN12}
C {devices/lab_pin.sym} 35 1635 0 0 {name=l322 lab=EN12}
N 90 1665 35 1665 {lab=COLCTRL12}
C {devices/lab_pin.sym} 35 1665 0 0 {name=l323 lab=COLCTRL12}
N 310 1635 375 1635 {lab=VSS}
C {devices/lab_pin.sym} 375 1635 0 0 {name=l324 lab=VSS}
C {column_readout.sym} 200 3190 0 0 {name=XCOL12}
N 90 3115 35 3115 {lab=BL12}
C {devices/lab_pin.sym} 35 3115 0 0 {name=l325 lab=BL12}
N 90 3145 35 3145 {lab=REF}
C {devices/lab_pin.sym} 35 3145 0 0 {name=l326 lab=REF}
N 90 3175 35 3175 {lab=TEBUS}
C {devices/lab_pin.sym} 35 3175 0 0 {name=l327 lab=TEBUS}
N 90 3205 35 3205 {lab=BIAS}
C {devices/lab_pin.sym} 35 3205 0 0 {name=l328 lab=BIAS}
N 90 3235 35 3235 {lab=POL}
C {devices/lab_pin.sym} 35 3235 0 0 {name=l329 lab=POL}
N 90 3265 35 3265 {lab=COLCTRL12}
C {devices/lab_pin.sym} 35 3265 0 0 {name=l330 lab=COLCTRL12}
N 310 3115 375 3115 {lab=EN12}
C {devices/lab_pin.sym} 375 3115 0 0 {name=l331 lab=EN12}
N 310 3145 375 3145 {lab=SENSE12}
C {devices/lab_pin.sym} 375 3145 0 0 {name=l332 lab=SENSE12}
N 310 3175 375 3175 {lab=READ12}
C {devices/lab_pin.sym} 375 3175 0 0 {name=l333 lab=READ12}
N 310 3205 375 3205 {lab=VDD}
C {devices/lab_pin.sym} 375 3205 0 0 {name=l334 lab=VDD}
N 310 3235 375 3235 {lab=VREAD}
C {devices/lab_pin.sym} 375 3235 0 0 {name=l335 lab=VREAD}
N 310 3265 375 3265 {lab=VSS}
C {devices/lab_pin.sym} 375 3265 0 0 {name=l336 lab=VSS}
C {driver_filter.sym} 800 1650 0 0 {name=XCOLCTRL13 GAIN="3.3" TAU="1u"}
N 690 1635 635 1635 {lab=EN13}
C {devices/lab_pin.sym} 635 1635 0 0 {name=l337 lab=EN13}
N 690 1665 635 1665 {lab=COLCTRL13}
C {devices/lab_pin.sym} 635 1665 0 0 {name=l338 lab=COLCTRL13}
N 910 1635 975 1635 {lab=VSS}
C {devices/lab_pin.sym} 975 1635 0 0 {name=l339 lab=VSS}
C {column_readout.sym} 800 3190 0 0 {name=XCOL13}
N 690 3115 635 3115 {lab=BL13}
C {devices/lab_pin.sym} 635 3115 0 0 {name=l340 lab=BL13}
N 690 3145 635 3145 {lab=REF}
C {devices/lab_pin.sym} 635 3145 0 0 {name=l341 lab=REF}
N 690 3175 635 3175 {lab=TEBUS}
C {devices/lab_pin.sym} 635 3175 0 0 {name=l342 lab=TEBUS}
N 690 3205 635 3205 {lab=BIAS}
C {devices/lab_pin.sym} 635 3205 0 0 {name=l343 lab=BIAS}
N 690 3235 635 3235 {lab=POL}
C {devices/lab_pin.sym} 635 3235 0 0 {name=l344 lab=POL}
N 690 3265 635 3265 {lab=COLCTRL13}
C {devices/lab_pin.sym} 635 3265 0 0 {name=l345 lab=COLCTRL13}
N 910 3115 975 3115 {lab=EN13}
C {devices/lab_pin.sym} 975 3115 0 0 {name=l346 lab=EN13}
N 910 3145 975 3145 {lab=SENSE13}
C {devices/lab_pin.sym} 975 3145 0 0 {name=l347 lab=SENSE13}
N 910 3175 975 3175 {lab=READ13}
C {devices/lab_pin.sym} 975 3175 0 0 {name=l348 lab=READ13}
N 910 3205 975 3205 {lab=VDD}
C {devices/lab_pin.sym} 975 3205 0 0 {name=l349 lab=VDD}
N 910 3235 975 3235 {lab=VREAD}
C {devices/lab_pin.sym} 975 3235 0 0 {name=l350 lab=VREAD}
N 910 3265 975 3265 {lab=VSS}
C {devices/lab_pin.sym} 975 3265 0 0 {name=l351 lab=VSS}
C {driver_filter.sym} 1400 1650 0 0 {name=XCOLCTRL14 GAIN="3.3" TAU="1u"}
N 1290 1635 1235 1635 {lab=EN14}
C {devices/lab_pin.sym} 1235 1635 0 0 {name=l352 lab=EN14}
N 1290 1665 1235 1665 {lab=COLCTRL14}
C {devices/lab_pin.sym} 1235 1665 0 0 {name=l353 lab=COLCTRL14}
N 1510 1635 1575 1635 {lab=VSS}
C {devices/lab_pin.sym} 1575 1635 0 0 {name=l354 lab=VSS}
C {column_readout.sym} 1400 3190 0 0 {name=XCOL14}
N 1290 3115 1235 3115 {lab=BL14}
C {devices/lab_pin.sym} 1235 3115 0 0 {name=l355 lab=BL14}
N 1290 3145 1235 3145 {lab=REF}
C {devices/lab_pin.sym} 1235 3145 0 0 {name=l356 lab=REF}
N 1290 3175 1235 3175 {lab=TEBUS}
C {devices/lab_pin.sym} 1235 3175 0 0 {name=l357 lab=TEBUS}
N 1290 3205 1235 3205 {lab=BIAS}
C {devices/lab_pin.sym} 1235 3205 0 0 {name=l358 lab=BIAS}
N 1290 3235 1235 3235 {lab=POL}
C {devices/lab_pin.sym} 1235 3235 0 0 {name=l359 lab=POL}
N 1290 3265 1235 3265 {lab=COLCTRL14}
C {devices/lab_pin.sym} 1235 3265 0 0 {name=l360 lab=COLCTRL14}
N 1510 3115 1575 3115 {lab=EN14}
C {devices/lab_pin.sym} 1575 3115 0 0 {name=l361 lab=EN14}
N 1510 3145 1575 3145 {lab=SENSE14}
C {devices/lab_pin.sym} 1575 3145 0 0 {name=l362 lab=SENSE14}
N 1510 3175 1575 3175 {lab=READ14}
C {devices/lab_pin.sym} 1575 3175 0 0 {name=l363 lab=READ14}
N 1510 3205 1575 3205 {lab=VDD}
C {devices/lab_pin.sym} 1575 3205 0 0 {name=l364 lab=VDD}
N 1510 3235 1575 3235 {lab=VREAD}
C {devices/lab_pin.sym} 1575 3235 0 0 {name=l365 lab=VREAD}
N 1510 3265 1575 3265 {lab=VSS}
C {devices/lab_pin.sym} 1575 3265 0 0 {name=l366 lab=VSS}
C {driver_filter.sym} 2000 1650 0 0 {name=XCOLCTRL15 GAIN="3.3" TAU="1u"}
N 1890 1635 1835 1635 {lab=EN15}
C {devices/lab_pin.sym} 1835 1635 0 0 {name=l367 lab=EN15}
N 1890 1665 1835 1665 {lab=COLCTRL15}
C {devices/lab_pin.sym} 1835 1665 0 0 {name=l368 lab=COLCTRL15}
N 2110 1635 2175 1635 {lab=VSS}
C {devices/lab_pin.sym} 2175 1635 0 0 {name=l369 lab=VSS}
C {column_readout.sym} 2000 3190 0 0 {name=XCOL15}
N 1890 3115 1835 3115 {lab=BL15}
C {devices/lab_pin.sym} 1835 3115 0 0 {name=l370 lab=BL15}
N 1890 3145 1835 3145 {lab=REF}
C {devices/lab_pin.sym} 1835 3145 0 0 {name=l371 lab=REF}
N 1890 3175 1835 3175 {lab=TEBUS}
C {devices/lab_pin.sym} 1835 3175 0 0 {name=l372 lab=TEBUS}
N 1890 3205 1835 3205 {lab=BIAS}
C {devices/lab_pin.sym} 1835 3205 0 0 {name=l373 lab=BIAS}
N 1890 3235 1835 3235 {lab=POL}
C {devices/lab_pin.sym} 1835 3235 0 0 {name=l374 lab=POL}
N 1890 3265 1835 3265 {lab=COLCTRL15}
C {devices/lab_pin.sym} 1835 3265 0 0 {name=l375 lab=COLCTRL15}
N 2110 3115 2175 3115 {lab=EN15}
C {devices/lab_pin.sym} 2175 3115 0 0 {name=l376 lab=EN15}
N 2110 3145 2175 3145 {lab=SENSE15}
C {devices/lab_pin.sym} 2175 3145 0 0 {name=l377 lab=SENSE15}
N 2110 3175 2175 3175 {lab=READ15}
C {devices/lab_pin.sym} 2175 3175 0 0 {name=l378 lab=READ15}
N 2110 3205 2175 3205 {lab=VDD}
C {devices/lab_pin.sym} 2175 3205 0 0 {name=l379 lab=VDD}
N 2110 3235 2175 3235 {lab=VREAD}
C {devices/lab_pin.sym} 2175 3235 0 0 {name=l380 lab=VREAD}
N 2110 3265 2175 3265 {lab=VSS}
C {devices/lab_pin.sym} 2175 3265 0 0 {name=l381 lab=VSS}
C {devices/res.sym} 3100 1900 0 0 {name=RREF value="240k" m=1}
N 3100 1870 3045 1870 {lab=BIAS}
C {devices/lab_pin.sym} 3045 1870 0 0 {name=l382 lab=BIAS}
N 3100 1930 3165 1930 {lab=REF}
C {devices/lab_pin.sym} 3165 1930 0 0 {name=l383 lab=REF}
C {devices/res.sym} 3600 1900 0 0 {name=RREFLOAD value="10k" m=1}
N 3600 1870 3545 1870 {lab=REF}
C {devices/lab_pin.sym} 3545 1870 0 0 {name=l384 lab=REF}
N 3600 1930 3665 1930 {lab=VSS}
C {devices/lab_pin.sym} 3665 1930 0 0 {name=l385 lab=VSS}
C {devices/capa.sym} 4100 1900 0 0 {name=CINHIBIT value="1p"}
N 4100 1870 4045 1870 {lab=TEBUS}
C {devices/lab_pin.sym} 4045 1870 0 0 {name=l386 lab=TEBUS}
N 4100 1930 4165 1930 {lab=VSS}
C {devices/lab_pin.sym} 4165 1930 0 0 {name=l387 lab=VSS}
C {ebuffer.sym} 3100 2080 0 0 {name=EEXC0 value="1"}
N 2990 2065 2935 2065 {lab=EXC0}
C {devices/lab_pin.sym} 2935 2065 0 0 {name=l388 lab=EXC0}
N 2990 2095 2935 2095 {lab=VSS}
C {devices/lab_pin.sym} 2935 2095 0 0 {name=l389 lab=VSS}
N 3210 2065 3275 2065 {lab=READ0}
C {devices/lab_pin.sym} 3275 2065 0 0 {name=l390 lab=READ0}
N 3210 2095 3275 2095 {lab=VSS}
C {devices/lab_pin.sym} 3275 2095 0 0 {name=l391 lab=VSS}
C {ebuffer.sym} 3600 2080 0 0 {name=EINH0 value="1"}
N 3490 2065 3435 2065 {lab=INH0}
C {devices/lab_pin.sym} 3435 2065 0 0 {name=l392 lab=INH0}
N 3490 2095 3435 2095 {lab=VSS}
C {devices/lab_pin.sym} 3435 2095 0 0 {name=l393 lab=VSS}
N 3710 2065 3775 2065 {lab=READ1}
C {devices/lab_pin.sym} 3775 2065 0 0 {name=l394 lab=READ1}
N 3710 2095 3775 2095 {lab=VSS}
C {devices/lab_pin.sym} 3775 2095 0 0 {name=l395 lab=VSS}
C {ebuffer.sym} 4100 2080 0 0 {name=EEXC1 value="1"}
N 3990 2065 3935 2065 {lab=EXC1}
C {devices/lab_pin.sym} 3935 2065 0 0 {name=l396 lab=EXC1}
N 3990 2095 3935 2095 {lab=VSS}
C {devices/lab_pin.sym} 3935 2095 0 0 {name=l397 lab=VSS}
N 4210 2065 4275 2065 {lab=READ2}
C {devices/lab_pin.sym} 4275 2065 0 0 {name=l398 lab=READ2}
N 4210 2095 4275 2095 {lab=VSS}
C {devices/lab_pin.sym} 4275 2095 0 0 {name=l399 lab=VSS}
C {ebuffer.sym} 3100 2260 0 0 {name=EINH1 value="1"}
N 2990 2245 2935 2245 {lab=INH1}
C {devices/lab_pin.sym} 2935 2245 0 0 {name=l400 lab=INH1}
N 2990 2275 2935 2275 {lab=VSS}
C {devices/lab_pin.sym} 2935 2275 0 0 {name=l401 lab=VSS}
N 3210 2245 3275 2245 {lab=READ3}
C {devices/lab_pin.sym} 3275 2245 0 0 {name=l402 lab=READ3}
N 3210 2275 3275 2275 {lab=VSS}
C {devices/lab_pin.sym} 3275 2275 0 0 {name=l403 lab=VSS}
C {ebuffer.sym} 3600 2260 0 0 {name=EEXC2 value="1"}
N 3490 2245 3435 2245 {lab=EXC2}
C {devices/lab_pin.sym} 3435 2245 0 0 {name=l404 lab=EXC2}
N 3490 2275 3435 2275 {lab=VSS}
C {devices/lab_pin.sym} 3435 2275 0 0 {name=l405 lab=VSS}
N 3710 2245 3775 2245 {lab=READ4}
C {devices/lab_pin.sym} 3775 2245 0 0 {name=l406 lab=READ4}
N 3710 2275 3775 2275 {lab=VSS}
C {devices/lab_pin.sym} 3775 2275 0 0 {name=l407 lab=VSS}
C {ebuffer.sym} 4100 2260 0 0 {name=EINH2 value="1"}
N 3990 2245 3935 2245 {lab=INH2}
C {devices/lab_pin.sym} 3935 2245 0 0 {name=l408 lab=INH2}
N 3990 2275 3935 2275 {lab=VSS}
C {devices/lab_pin.sym} 3935 2275 0 0 {name=l409 lab=VSS}
N 4210 2245 4275 2245 {lab=READ5}
C {devices/lab_pin.sym} 4275 2245 0 0 {name=l410 lab=READ5}
N 4210 2275 4275 2275 {lab=VSS}
C {devices/lab_pin.sym} 4275 2275 0 0 {name=l411 lab=VSS}
C {ebuffer.sym} 3100 2440 0 0 {name=EEXC3 value="1"}
N 2990 2425 2935 2425 {lab=EXC3}
C {devices/lab_pin.sym} 2935 2425 0 0 {name=l412 lab=EXC3}
N 2990 2455 2935 2455 {lab=VSS}
C {devices/lab_pin.sym} 2935 2455 0 0 {name=l413 lab=VSS}
N 3210 2425 3275 2425 {lab=READ6}
C {devices/lab_pin.sym} 3275 2425 0 0 {name=l414 lab=READ6}
N 3210 2455 3275 2455 {lab=VSS}
C {devices/lab_pin.sym} 3275 2455 0 0 {name=l415 lab=VSS}
C {ebuffer.sym} 3600 2440 0 0 {name=EINH3 value="1"}
N 3490 2425 3435 2425 {lab=INH3}
C {devices/lab_pin.sym} 3435 2425 0 0 {name=l416 lab=INH3}
N 3490 2455 3435 2455 {lab=VSS}
C {devices/lab_pin.sym} 3435 2455 0 0 {name=l417 lab=VSS}
N 3710 2425 3775 2425 {lab=READ7}
C {devices/lab_pin.sym} 3775 2425 0 0 {name=l418 lab=READ7}
N 3710 2455 3775 2455 {lab=VSS}
C {devices/lab_pin.sym} 3775 2455 0 0 {name=l419 lab=VSS}
C {ebuffer.sym} 4100 2440 0 0 {name=EEXC4 value="1"}
N 3990 2425 3935 2425 {lab=EXC4}
C {devices/lab_pin.sym} 3935 2425 0 0 {name=l420 lab=EXC4}
N 3990 2455 3935 2455 {lab=VSS}
C {devices/lab_pin.sym} 3935 2455 0 0 {name=l421 lab=VSS}
N 4210 2425 4275 2425 {lab=READ8}
C {devices/lab_pin.sym} 4275 2425 0 0 {name=l422 lab=READ8}
N 4210 2455 4275 2455 {lab=VSS}
C {devices/lab_pin.sym} 4275 2455 0 0 {name=l423 lab=VSS}
C {ebuffer.sym} 3100 2620 0 0 {name=EINH4 value="1"}
N 2990 2605 2935 2605 {lab=INH4}
C {devices/lab_pin.sym} 2935 2605 0 0 {name=l424 lab=INH4}
N 2990 2635 2935 2635 {lab=VSS}
C {devices/lab_pin.sym} 2935 2635 0 0 {name=l425 lab=VSS}
N 3210 2605 3275 2605 {lab=READ9}
C {devices/lab_pin.sym} 3275 2605 0 0 {name=l426 lab=READ9}
N 3210 2635 3275 2635 {lab=VSS}
C {devices/lab_pin.sym} 3275 2635 0 0 {name=l427 lab=VSS}
C {ebuffer.sym} 3600 2620 0 0 {name=EEXC5 value="1"}
N 3490 2605 3435 2605 {lab=EXC5}
C {devices/lab_pin.sym} 3435 2605 0 0 {name=l428 lab=EXC5}
N 3490 2635 3435 2635 {lab=VSS}
C {devices/lab_pin.sym} 3435 2635 0 0 {name=l429 lab=VSS}
N 3710 2605 3775 2605 {lab=READ10}
C {devices/lab_pin.sym} 3775 2605 0 0 {name=l430 lab=READ10}
N 3710 2635 3775 2635 {lab=VSS}
C {devices/lab_pin.sym} 3775 2635 0 0 {name=l431 lab=VSS}
C {ebuffer.sym} 4100 2620 0 0 {name=EINH5 value="1"}
N 3990 2605 3935 2605 {lab=INH5}
C {devices/lab_pin.sym} 3935 2605 0 0 {name=l432 lab=INH5}
N 3990 2635 3935 2635 {lab=VSS}
C {devices/lab_pin.sym} 3935 2635 0 0 {name=l433 lab=VSS}
N 4210 2605 4275 2605 {lab=READ11}
C {devices/lab_pin.sym} 4275 2605 0 0 {name=l434 lab=READ11}
N 4210 2635 4275 2635 {lab=VSS}
C {devices/lab_pin.sym} 4275 2635 0 0 {name=l435 lab=VSS}
C {ebuffer.sym} 3100 2800 0 0 {name=EEXC6 value="1"}
N 2990 2785 2935 2785 {lab=EXC6}
C {devices/lab_pin.sym} 2935 2785 0 0 {name=l436 lab=EXC6}
N 2990 2815 2935 2815 {lab=VSS}
C {devices/lab_pin.sym} 2935 2815 0 0 {name=l437 lab=VSS}
N 3210 2785 3275 2785 {lab=READ12}
C {devices/lab_pin.sym} 3275 2785 0 0 {name=l438 lab=READ12}
N 3210 2815 3275 2815 {lab=VSS}
C {devices/lab_pin.sym} 3275 2815 0 0 {name=l439 lab=VSS}
C {ebuffer.sym} 3600 2800 0 0 {name=EINH6 value="1"}
N 3490 2785 3435 2785 {lab=INH6}
C {devices/lab_pin.sym} 3435 2785 0 0 {name=l440 lab=INH6}
N 3490 2815 3435 2815 {lab=VSS}
C {devices/lab_pin.sym} 3435 2815 0 0 {name=l441 lab=VSS}
N 3710 2785 3775 2785 {lab=READ13}
C {devices/lab_pin.sym} 3775 2785 0 0 {name=l442 lab=READ13}
N 3710 2815 3775 2815 {lab=VSS}
C {devices/lab_pin.sym} 3775 2815 0 0 {name=l443 lab=VSS}
C {ebuffer.sym} 4100 2800 0 0 {name=EEXC7 value="1"}
N 3990 2785 3935 2785 {lab=EXC7}
C {devices/lab_pin.sym} 3935 2785 0 0 {name=l444 lab=EXC7}
N 3990 2815 3935 2815 {lab=VSS}
C {devices/lab_pin.sym} 3935 2815 0 0 {name=l445 lab=VSS}
N 4210 2785 4275 2785 {lab=READ14}
C {devices/lab_pin.sym} 4275 2785 0 0 {name=l446 lab=READ14}
N 4210 2815 4275 2815 {lab=VSS}
C {devices/lab_pin.sym} 4275 2815 0 0 {name=l447 lab=VSS}
C {ebuffer.sym} 3100 2980 0 0 {name=EINH7 value="1"}
N 2990 2965 2935 2965 {lab=INH7}
C {devices/lab_pin.sym} 2935 2965 0 0 {name=l448 lab=INH7}
N 2990 2995 2935 2995 {lab=VSS}
C {devices/lab_pin.sym} 2935 2995 0 0 {name=l449 lab=VSS}
N 3210 2965 3275 2965 {lab=READ15}
C {devices/lab_pin.sym} 3275 2965 0 0 {name=l450 lab=READ15}
N 3210 2995 3275 2995 {lab=VSS}
C {devices/lab_pin.sym} 3275 2995 0 0 {name=l451 lab=VSS}
C {devices/iopin.sym} 0 3800 0 0 {name=p1 lab=WL}
C {devices/iopin.sym} 220 3800 0 0 {name=p2 lab=FORWARD}
C {devices/iopin.sym} 440 3800 0 0 {name=p3 lab=SL0}
C {devices/iopin.sym} 660 3800 0 0 {name=p4 lab=SL1}
C {devices/iopin.sym} 880 3800 0 0 {name=p5 lab=SL2}
C {devices/iopin.sym} 1100 3800 0 0 {name=p6 lab=SL3}
C {devices/iopin.sym} 1320 3800 0 0 {name=p7 lab=SL4}
C {devices/iopin.sym} 1540 3800 0 0 {name=p8 lab=SL5}
C {devices/iopin.sym} 0 3845 0 0 {name=p9 lab=SL6}
C {devices/iopin.sym} 220 3845 0 0 {name=p10 lab=SL7}
C {devices/iopin.sym} 440 3845 0 0 {name=p11 lab=EN0}
C {devices/iopin.sym} 660 3845 0 0 {name=p12 lab=EN1}
C {devices/iopin.sym} 880 3845 0 0 {name=p13 lab=EN2}
C {devices/iopin.sym} 1100 3845 0 0 {name=p14 lab=EN3}
C {devices/iopin.sym} 1320 3845 0 0 {name=p15 lab=EN4}
C {devices/iopin.sym} 1540 3845 0 0 {name=p16 lab=EN5}
C {devices/iopin.sym} 0 3890 0 0 {name=p17 lab=EN6}
C {devices/iopin.sym} 220 3890 0 0 {name=p18 lab=EN7}
C {devices/iopin.sym} 440 3890 0 0 {name=p19 lab=EN8}
C {devices/iopin.sym} 660 3890 0 0 {name=p20 lab=EN9}
C {devices/iopin.sym} 880 3890 0 0 {name=p21 lab=EN10}
C {devices/iopin.sym} 1100 3890 0 0 {name=p22 lab=EN11}
C {devices/iopin.sym} 1320 3890 0 0 {name=p23 lab=EN12}
C {devices/iopin.sym} 1540 3890 0 0 {name=p24 lab=EN13}
C {devices/iopin.sym} 0 3935 0 0 {name=p25 lab=EN14}
C {devices/iopin.sym} 220 3935 0 0 {name=p26 lab=EN15}
C {devices/iopin.sym} 440 3935 0 0 {name=p27 lab=VDD}
C {devices/iopin.sym} 660 3935 0 0 {name=p28 lab=VREAD}
C {devices/iopin.sym} 880 3935 0 0 {name=p29 lab=VSS}
C {devices/iopin.sym} 1100 3935 0 0 {name=p30 lab=SENSE0}
C {devices/iopin.sym} 1320 3935 0 0 {name=p31 lab=SENSE1}
C {devices/iopin.sym} 1540 3935 0 0 {name=p32 lab=SENSE2}
C {devices/iopin.sym} 0 3980 0 0 {name=p33 lab=SENSE3}
C {devices/iopin.sym} 220 3980 0 0 {name=p34 lab=SENSE4}
C {devices/iopin.sym} 440 3980 0 0 {name=p35 lab=SENSE5}
C {devices/iopin.sym} 660 3980 0 0 {name=p36 lab=SENSE6}
C {devices/iopin.sym} 880 3980 0 0 {name=p37 lab=SENSE7}
C {devices/iopin.sym} 1100 3980 0 0 {name=p38 lab=SENSE8}
C {devices/iopin.sym} 1320 3980 0 0 {name=p39 lab=SENSE9}
C {devices/iopin.sym} 1540 3980 0 0 {name=p40 lab=SENSE10}
C {devices/iopin.sym} 0 4025 0 0 {name=p41 lab=SENSE11}
C {devices/iopin.sym} 220 4025 0 0 {name=p42 lab=SENSE12}
C {devices/iopin.sym} 440 4025 0 0 {name=p43 lab=SENSE13}
C {devices/iopin.sym} 660 4025 0 0 {name=p44 lab=SENSE14}
C {devices/iopin.sym} 880 4025 0 0 {name=p45 lab=SENSE15}
C {devices/iopin.sym} 1100 4025 0 0 {name=p46 lab=READ0}
C {devices/iopin.sym} 1320 4025 0 0 {name=p47 lab=READ1}
C {devices/iopin.sym} 1540 4025 0 0 {name=p48 lab=READ2}
C {devices/iopin.sym} 0 4070 0 0 {name=p49 lab=READ3}
C {devices/iopin.sym} 220 4070 0 0 {name=p50 lab=READ4}
C {devices/iopin.sym} 440 4070 0 0 {name=p51 lab=READ5}
C {devices/iopin.sym} 660 4070 0 0 {name=p52 lab=READ6}
C {devices/iopin.sym} 880 4070 0 0 {name=p53 lab=READ7}
C {devices/iopin.sym} 1100 4070 0 0 {name=p54 lab=READ8}
C {devices/iopin.sym} 1320 4070 0 0 {name=p55 lab=READ9}
C {devices/iopin.sym} 1540 4070 0 0 {name=p56 lab=READ10}
C {devices/iopin.sym} 0 4115 0 0 {name=p57 lab=READ11}
C {devices/iopin.sym} 220 4115 0 0 {name=p58 lab=READ12}
C {devices/iopin.sym} 440 4115 0 0 {name=p59 lab=READ13}
C {devices/iopin.sym} 660 4115 0 0 {name=p60 lab=READ14}
C {devices/iopin.sym} 880 4115 0 0 {name=p61 lab=READ15}
C {devices/iopin.sym} 1100 4115 0 0 {name=p62 lab=EXC0}
C {devices/iopin.sym} 1320 4115 0 0 {name=p63 lab=EXC1}
C {devices/iopin.sym} 1540 4115 0 0 {name=p64 lab=EXC2}
C {devices/iopin.sym} 0 4160 0 0 {name=p65 lab=EXC3}
C {devices/iopin.sym} 220 4160 0 0 {name=p66 lab=EXC4}
C {devices/iopin.sym} 440 4160 0 0 {name=p67 lab=EXC5}
C {devices/iopin.sym} 660 4160 0 0 {name=p68 lab=EXC6}
C {devices/iopin.sym} 880 4160 0 0 {name=p69 lab=EXC7}
C {devices/iopin.sym} 1100 4160 0 0 {name=p70 lab=INH0}
C {devices/iopin.sym} 1320 4160 0 0 {name=p71 lab=INH1}
C {devices/iopin.sym} 1540 4160 0 0 {name=p72 lab=INH2}
C {devices/iopin.sym} 0 4205 0 0 {name=p73 lab=INH3}
C {devices/iopin.sym} 220 4205 0 0 {name=p74 lab=INH4}
C {devices/iopin.sym} 440 4205 0 0 {name=p75 lab=INH5}
C {devices/iopin.sym} 660 4205 0 0 {name=p76 lab=INH6}
C {devices/iopin.sym} 880 4205 0 0 {name=p77 lab=INH7}
L 4 -220 -170 5000 -170 {}
L 4 5000 -170 5000 4300 {}
L 4 5000 4300 -220 4300 {}
L 4 -220 4300 -220 -170 {}
