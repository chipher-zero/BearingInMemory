* Actual installed SKY130B TT, 300 K. Monte Carlo switches disabled.
.param mc_mm_switch=0 mc_pr_switch=0
.param sky130_fd_pr__nfet_g5v0d10v5__dlc_rotweak=0
.param sky130_fd_pr__pfet_g5v0d10v5__dlc_rotweak=0
.param sky130_fd_pr__nfet_01v8__dlc_rotweak=0
.param sky130_fd_pr__pfet_01v8__dlc_rotweak=0
.include /headless/pdk/share/pdk/sky130B/libs.tech/ngspice/parameters/lod.spice
.include /headless/pdk/share/pdk/sky130B/libs.ref/sky130_fd_pr/spice/sky130_fd_pr__nfet_g5v0d10v5__tt.corner.spice
.include /headless/pdk/share/pdk/sky130B/libs.ref/sky130_fd_pr/spice/sky130_fd_pr__nfet_g5v0d10v5__mismatch.corner.spice
.include /headless/pdk/share/pdk/sky130B/libs.ref/sky130_fd_pr/spice/sky130_fd_pr__pfet_g5v0d10v5__tt.corner.spice
.include /headless/pdk/share/pdk/sky130B/libs.ref/sky130_fd_pr/spice/sky130_fd_pr__pfet_g5v0d10v5__mismatch.corner.spice
.include /headless/pdk/share/pdk/sky130B/libs.ref/sky130_fd_pr/spice/sky130_fd_pr__nfet_01v8__tt.corner.spice
.include /headless/pdk/share/pdk/sky130B/libs.ref/sky130_fd_pr/spice/sky130_fd_pr__nfet_01v8__mismatch.corner.spice
.include /headless/pdk/share/pdk/sky130B/libs.ref/sky130_fd_pr/spice/sky130_fd_pr__pfet_01v8__tt.corner.spice
.include /headless/pdk/share/pdk/sky130B/libs.ref/sky130_fd_pr/spice/sky130_fd_pr__pfet_01v8__mismatch.corner.spice
.option scale=1e-6 reltol=1e-5 abstol=1e-13 vntol=1e-7 method=gear
.temp 26.85

.include /foss/designs/build/energy_1v8_baseline_20261201/model.spice
.subckt SKY130_8x16 WL FORWARD SL0 SL1 SL2 SL3 SL4 SL5 SL6 SL7 EN0 EN1 EN2 EN3 EN4 EN5 EN6 EN7 EN8 EN9 EN10 EN11 EN12 EN13 EN14
+ EN15 VDD VREAD VSS SENSE0 SENSE1 SENSE2 SENSE3 SENSE4 SENSE5 SENSE6 SENSE7 SENSE8 SENSE9 SENSE10 SENSE11 SENSE12 SENSE13 SENSE14
+ SENSE15 READ0 READ1 READ2 READ3 READ4 READ5 READ6 READ7 READ8 READ9 READ10 READ11 READ12 READ13 READ14 READ15 EXC0 EXC1 EXC2 EXC3 EXC4
+ EXC5 EXC6 EXC7 INH0 INH1 INH2 INH3 INH4 INH5 INH6 INH7
*.iopin WL
*.iopin FORWARD
*.iopin SL0
*.iopin SL1
*.iopin SL2
*.iopin SL3
*.iopin SL4
*.iopin SL5
*.iopin SL6
*.iopin SL7
*.iopin EN0
*.iopin EN1
*.iopin EN2
*.iopin EN3
*.iopin EN4
*.iopin EN5
*.iopin EN6
*.iopin EN7
*.iopin EN8
*.iopin EN9
*.iopin EN10
*.iopin EN11
*.iopin EN12
*.iopin EN13
*.iopin EN14
*.iopin EN15
*.iopin VDD
*.iopin VREAD
*.iopin VSS
*.iopin SENSE0
*.iopin SENSE1
*.iopin SENSE2
*.iopin SENSE3
*.iopin SENSE4
*.iopin SENSE5
*.iopin SENSE6
*.iopin SENSE7
*.iopin SENSE8
*.iopin SENSE9
*.iopin SENSE10
*.iopin SENSE11
*.iopin SENSE12
*.iopin SENSE13
*.iopin SENSE14
*.iopin SENSE15
*.iopin READ0
*.iopin READ1
*.iopin READ2
*.iopin READ3
*.iopin READ4
*.iopin READ5
*.iopin READ6
*.iopin READ7
*.iopin READ8
*.iopin READ9
*.iopin READ10
*.iopin READ11
*.iopin READ12
*.iopin READ13
*.iopin READ14
*.iopin READ15
*.iopin EXC0
*.iopin EXC1
*.iopin EXC2
*.iopin EXC3
*.iopin EXC4
*.iopin EXC5
*.iopin EXC6
*.iopin EXC7
*.iopin INH0
*.iopin INH1
*.iopin INH2
*.iopin INH3
*.iopin INH4
*.iopin INH5
*.iopin INH6
*.iopin INH7
XWLDRIVE WL BIAS VSS driver_filter GAIN=1 TAU=1u
XPOLDRIVE FORWARD POL VSS driver_filter GAIN=3.3 TAU=1u
XTEPOL BIAS VSS TEBUS POL VDD VSS mux2 DRIVE=16
XGATE0 SL0 GATE0 VSS driver_filter GAIN=3.3 TAU=1u
XROWCTRL0 SL0 ROWCTRL0 VSS driver_filter GAIN=3.3 TAU=1u
XROW0 TEBUS VSS WORD0 ROWCTRL0 VDD VSS mux2 DRIVE=16
XGATE1 SL1 GATE1 VSS driver_filter GAIN=3.3 TAU=1u
XROWCTRL1 SL1 ROWCTRL1 VSS driver_filter GAIN=3.3 TAU=1u
XROW1 TEBUS VSS WORD1 ROWCTRL1 VDD VSS mux2 DRIVE=16
XGATE2 SL2 GATE2 VSS driver_filter GAIN=3.3 TAU=1u
XROWCTRL2 SL2 ROWCTRL2 VSS driver_filter GAIN=3.3 TAU=1u
XROW2 TEBUS VSS WORD2 ROWCTRL2 VDD VSS mux2 DRIVE=16
XGATE3 SL3 GATE3 VSS driver_filter GAIN=3.3 TAU=1u
XROWCTRL3 SL3 ROWCTRL3 VSS driver_filter GAIN=3.3 TAU=1u
XROW3 TEBUS VSS WORD3 ROWCTRL3 VDD VSS mux2 DRIVE=16
XGATE4 SL4 GATE4 VSS driver_filter GAIN=3.3 TAU=1u
XROWCTRL4 SL4 ROWCTRL4 VSS driver_filter GAIN=3.3 TAU=1u
XROW4 TEBUS VSS WORD4 ROWCTRL4 VDD VSS mux2 DRIVE=16
XGATE5 SL5 GATE5 VSS driver_filter GAIN=3.3 TAU=1u
XROWCTRL5 SL5 ROWCTRL5 VSS driver_filter GAIN=3.3 TAU=1u
XROW5 TEBUS VSS WORD5 ROWCTRL5 VDD VSS mux2 DRIVE=16
XGATE6 SL6 GATE6 VSS driver_filter GAIN=3.3 TAU=1u
XROWCTRL6 SL6 ROWCTRL6 VSS driver_filter GAIN=3.3 TAU=1u
XROW6 TEBUS VSS WORD6 ROWCTRL6 VDD VSS mux2 DRIVE=16
XGATE7 SL7 GATE7 VSS driver_filter GAIN=3.3 TAU=1u
XROWCTRL7 SL7 ROWCTRL7 VSS driver_filter GAIN=3.3 TAU=1u
XROW7 TEBUS VSS WORD7 ROWCTRL7 VDD VSS mux2 DRIVE=16
XARRAY WORD0 WORD1 WORD2 WORD3 WORD4 WORD5 WORD6 WORD7 GATE0 GATE1 GATE2 GATE3 GATE4 GATE5 GATE6 GATE7 BL0 BL1 BL2 BL3 BL4 BL5 BL6
+ BL7 BL8 BL9 BL10 BL11 BL12 BL13 BL14 BL15 VSS array_8x16
XCOLCTRL0 EN0 COLCTRL0 VSS driver_filter GAIN=3.3 TAU=1u
XCOL0 BL0 REF TEBUS BIAS POL COLCTRL0 EN0 SENSE0 READ0 VDD VREAD VSS column_readout
XCOLCTRL1 EN1 COLCTRL1 VSS driver_filter GAIN=3.3 TAU=1u
XCOL1 BL1 REF TEBUS BIAS POL COLCTRL1 EN1 SENSE1 READ1 VDD VREAD VSS column_readout
XCOLCTRL2 EN2 COLCTRL2 VSS driver_filter GAIN=3.3 TAU=1u
XCOL2 BL2 REF TEBUS BIAS POL COLCTRL2 EN2 SENSE2 READ2 VDD VREAD VSS column_readout
XCOLCTRL3 EN3 COLCTRL3 VSS driver_filter GAIN=3.3 TAU=1u
XCOL3 BL3 REF TEBUS BIAS POL COLCTRL3 EN3 SENSE3 READ3 VDD VREAD VSS column_readout
XCOLCTRL4 EN4 COLCTRL4 VSS driver_filter GAIN=3.3 TAU=1u
XCOL4 BL4 REF TEBUS BIAS POL COLCTRL4 EN4 SENSE4 READ4 VDD VREAD VSS column_readout
XCOLCTRL5 EN5 COLCTRL5 VSS driver_filter GAIN=3.3 TAU=1u
XCOL5 BL5 REF TEBUS BIAS POL COLCTRL5 EN5 SENSE5 READ5 VDD VREAD VSS column_readout
XCOLCTRL6 EN6 COLCTRL6 VSS driver_filter GAIN=3.3 TAU=1u
XCOL6 BL6 REF TEBUS BIAS POL COLCTRL6 EN6 SENSE6 READ6 VDD VREAD VSS column_readout
XCOLCTRL7 EN7 COLCTRL7 VSS driver_filter GAIN=3.3 TAU=1u
XCOL7 BL7 REF TEBUS BIAS POL COLCTRL7 EN7 SENSE7 READ7 VDD VREAD VSS column_readout
XCOLCTRL8 EN8 COLCTRL8 VSS driver_filter GAIN=3.3 TAU=1u
XCOL8 BL8 REF TEBUS BIAS POL COLCTRL8 EN8 SENSE8 READ8 VDD VREAD VSS column_readout
XCOLCTRL9 EN9 COLCTRL9 VSS driver_filter GAIN=3.3 TAU=1u
XCOL9 BL9 REF TEBUS BIAS POL COLCTRL9 EN9 SENSE9 READ9 VDD VREAD VSS column_readout
XCOLCTRL10 EN10 COLCTRL10 VSS driver_filter GAIN=3.3 TAU=1u
XCOL10 BL10 REF TEBUS BIAS POL COLCTRL10 EN10 SENSE10 READ10 VDD VREAD VSS column_readout
XCOLCTRL11 EN11 COLCTRL11 VSS driver_filter GAIN=3.3 TAU=1u
XCOL11 BL11 REF TEBUS BIAS POL COLCTRL11 EN11 SENSE11 READ11 VDD VREAD VSS column_readout
XCOLCTRL12 EN12 COLCTRL12 VSS driver_filter GAIN=3.3 TAU=1u
XCOL12 BL12 REF TEBUS BIAS POL COLCTRL12 EN12 SENSE12 READ12 VDD VREAD VSS column_readout
XCOLCTRL13 EN13 COLCTRL13 VSS driver_filter GAIN=3.3 TAU=1u
XCOL13 BL13 REF TEBUS BIAS POL COLCTRL13 EN13 SENSE13 READ13 VDD VREAD VSS column_readout
XCOLCTRL14 EN14 COLCTRL14 VSS driver_filter GAIN=3.3 TAU=1u
XCOL14 BL14 REF TEBUS BIAS POL COLCTRL14 EN14 SENSE14 READ14 VDD VREAD VSS column_readout
XCOLCTRL15 EN15 COLCTRL15 VSS driver_filter GAIN=3.3 TAU=1u
XCOL15 BL15 REF TEBUS BIAS POL COLCTRL15 EN15 SENSE15 READ15 VDD VREAD VSS column_readout
RREF BIAS REF 240k
RREFLOAD REF VSS 10k
CINHIBIT TEBUS VSS 1p
EEXC0 EXC0 VSS READ0 VSS 1
EINH0 INH0 VSS READ1 VSS 1
EEXC1 EXC1 VSS READ2 VSS 1
EINH1 INH1 VSS READ3 VSS 1
EEXC2 EXC2 VSS READ4 VSS 1
EINH2 INH2 VSS READ5 VSS 1
EEXC3 EXC3 VSS READ6 VSS 1
EINH3 INH3 VSS READ7 VSS 1
EEXC4 EXC4 VSS READ8 VSS 1
EINH4 INH4 VSS READ9 VSS 1
EEXC5 EXC5 VSS READ10 VSS 1
EINH5 INH5 VSS READ11 VSS 1
EEXC6 EXC6 VSS READ12 VSS 1
EINH6 INH6 VSS READ13 VSS 1
EEXC7 EXC7 VSS READ14 VSS 1
EINH7 INH7 VSS READ15 VSS 1
.ends
.subckt driver_filter IN OUT VSS  GAIN=1 TAU=1u
*.iopin IN
*.iopin OUT
*.iopin VSS
BCMD CMD VSS V={GAIN*V(IN,VSS)}
RF CMD FILT 1k
CF FILT VSS {TAU/1k}
EBUF OUT VSS FILT VSS 1
.ends
.subckt mux2 IN0 IN1 OUT CTLR VDD VSS  DRIVE=1
*.iopin IN0
*.iopin IN1
*.iopin OUT
*.iopin CTLR
*.iopin VDD
*.iopin VSS
XM1 IN0 CTLR OUT VSS sky130_fd_pr__nfet_g5v0d10v5 L=0.5 W=10 m={DRIVE} ad=3 as=3 pd=20.6 ps=20.6 nrd=0 nrs=0
XM4 IN0 N7 OUT VDD sky130_fd_pr__pfet_g5v0d10v5 L=0.5 W=7 m={DRIVE} ad=2.1 as=2.1 pd=14.6 ps=14.6 nrd=0 nrs=0
XM2 IN1 N7 OUT VSS sky130_fd_pr__nfet_g5v0d10v5 L=0.5 W=10 m={DRIVE} ad=3 as=3 pd=20.6 ps=20.6 nrd=0 nrs=0
XM5 IN1 CTLR OUT VDD sky130_fd_pr__pfet_g5v0d10v5 L=0.5 W=7 m={DRIVE} ad=2.1 as=2.1 pd=14.6 ps=14.6 nrd=0 nrs=0
XM3 N7 CTLR VSS VSS sky130_fd_pr__nfet_g5v0d10v5 L=0.5 W=10 m={DRIVE} ad=3 as=3 pd=20.6 ps=20.6 nrd=0 nrs=0
XM6 N7 CTLR VDD VDD sky130_fd_pr__pfet_g5v0d10v5 L=0.5 W=7 m={DRIVE} ad=2.1 as=2.1 pd=14.6 ps=14.6 nrd=0 nrs=0
.ends
.subckt array_8x16 WL0 WL1 WL2 WL3 WL4 WL5 WL6 WL7 SL0 SL1 SL2 SL3 SL4 SL5 SL6 SL7 BL0 BL1 BL2 BL3 BL4 BL5 BL6 BL7 BL8 BL9 BL10
+ BL11 BL12 BL13 BL14 BL15 VSS
*.iopin WL0
*.iopin SL0
*.iopin WL1
*.iopin SL1
*.iopin WL2
*.iopin SL2
*.iopin WL3
*.iopin SL3
*.iopin WL4
*.iopin SL4
*.iopin WL5
*.iopin SL5
*.iopin WL6
*.iopin SL6
*.iopin WL7
*.iopin SL7
*.iopin BL0
*.iopin BL1
*.iopin BL2
*.iopin BL3
*.iopin BL4
*.iopin BL5
*.iopin BL6
*.iopin BL7
*.iopin BL8
*.iopin BL9
*.iopin BL10
*.iopin BL11
*.iopin BL12
*.iopin BL13
*.iopin BL14
*.iopin BL15
*.iopin VSS
XR0C0 WL0 SL0 BL0 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR0C1 WL0 SL0 BL1 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR0C2 WL0 SL0 BL2 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR0C3 WL0 SL0 BL3 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR0C4 WL0 SL0 BL4 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR0C5 WL0 SL0 BL5 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR0C6 WL0 SL0 BL6 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR0C7 WL0 SL0 BL7 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR0C8 WL0 SL0 BL8 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR0C9 WL0 SL0 BL9 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR0C10 WL0 SL0 BL10 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR0C11 WL0 SL0 BL11 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR0C12 WL0 SL0 BL12 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR0C13 WL0 SL0 BL13 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR0C14 WL0 SL0 BL14 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR0C15 WL0 SL0 BL15 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR1C0 WL1 SL1 BL0 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR1C1 WL1 SL1 BL1 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR1C2 WL1 SL1 BL2 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR1C3 WL1 SL1 BL3 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR1C4 WL1 SL1 BL4 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR1C5 WL1 SL1 BL5 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR1C6 WL1 SL1 BL6 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR1C7 WL1 SL1 BL7 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR1C8 WL1 SL1 BL8 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR1C9 WL1 SL1 BL9 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR1C10 WL1 SL1 BL10 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR1C11 WL1 SL1 BL11 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR1C12 WL1 SL1 BL12 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR1C13 WL1 SL1 BL13 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR1C14 WL1 SL1 BL14 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR1C15 WL1 SL1 BL15 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR2C0 WL2 SL2 BL0 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR2C1 WL2 SL2 BL1 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR2C2 WL2 SL2 BL2 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR2C3 WL2 SL2 BL3 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR2C4 WL2 SL2 BL4 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR2C5 WL2 SL2 BL5 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR2C6 WL2 SL2 BL6 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR2C7 WL2 SL2 BL7 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR2C8 WL2 SL2 BL8 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR2C9 WL2 SL2 BL9 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR2C10 WL2 SL2 BL10 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR2C11 WL2 SL2 BL11 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR2C12 WL2 SL2 BL12 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR2C13 WL2 SL2 BL13 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR2C14 WL2 SL2 BL14 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR2C15 WL2 SL2 BL15 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR3C0 WL3 SL3 BL0 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR3C1 WL3 SL3 BL1 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR3C2 WL3 SL3 BL2 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR3C3 WL3 SL3 BL3 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR3C4 WL3 SL3 BL4 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR3C5 WL3 SL3 BL5 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR3C6 WL3 SL3 BL6 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR3C7 WL3 SL3 BL7 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR3C8 WL3 SL3 BL8 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR3C9 WL3 SL3 BL9 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR3C10 WL3 SL3 BL10 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR3C11 WL3 SL3 BL11 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR3C12 WL3 SL3 BL12 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR3C13 WL3 SL3 BL13 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR3C14 WL3 SL3 BL14 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR3C15 WL3 SL3 BL15 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR4C0 WL4 SL4 BL0 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR4C1 WL4 SL4 BL1 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR4C2 WL4 SL4 BL2 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR4C3 WL4 SL4 BL3 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR4C4 WL4 SL4 BL4 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR4C5 WL4 SL4 BL5 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR4C6 WL4 SL4 BL6 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR4C7 WL4 SL4 BL7 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR4C8 WL4 SL4 BL8 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR4C9 WL4 SL4 BL9 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR4C10 WL4 SL4 BL10 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR4C11 WL4 SL4 BL11 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR4C12 WL4 SL4 BL12 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR4C13 WL4 SL4 BL13 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR4C14 WL4 SL4 BL14 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR4C15 WL4 SL4 BL15 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR5C0 WL5 SL5 BL0 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR5C1 WL5 SL5 BL1 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR5C2 WL5 SL5 BL2 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR5C3 WL5 SL5 BL3 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR5C4 WL5 SL5 BL4 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR5C5 WL5 SL5 BL5 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR5C6 WL5 SL5 BL6 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR5C7 WL5 SL5 BL7 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR5C8 WL5 SL5 BL8 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR5C9 WL5 SL5 BL9 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR5C10 WL5 SL5 BL10 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR5C11 WL5 SL5 BL11 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR5C12 WL5 SL5 BL12 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR5C13 WL5 SL5 BL13 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR5C14 WL5 SL5 BL14 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR5C15 WL5 SL5 BL15 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR6C0 WL6 SL6 BL0 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR6C1 WL6 SL6 BL1 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR6C2 WL6 SL6 BL2 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR6C3 WL6 SL6 BL3 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR6C4 WL6 SL6 BL4 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR6C5 WL6 SL6 BL5 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR6C6 WL6 SL6 BL6 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR6C7 WL6 SL6 BL7 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR6C8 WL6 SL6 BL8 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR6C9 WL6 SL6 BL9 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR6C10 WL6 SL6 BL10 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR6C11 WL6 SL6 BL11 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR6C12 WL6 SL6 BL12 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR6C13 WL6 SL6 BL13 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR6C14 WL6 SL6 BL14 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR6C15 WL6 SL6 BL15 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR7C0 WL7 SL7 BL0 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR7C1 WL7 SL7 BL1 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR7C2 WL7 SL7 BL2 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR7C3 WL7 SL7 BL3 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR7C4 WL7 SL7 BL4 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR7C5 WL7 SL7 BL5 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR7C6 WL7 SL7 BL6 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR7C7 WL7 SL7 BL7 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR7C8 WL7 SL7 BL8 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR7C9 WL7 SL7 BL9 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR7C10 WL7 SL7 BL10 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR7C11 WL7 SL7 BL11 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR7C12 WL7 SL7 BL12 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
XR7C13 WL7 SL7 BL13 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR7C14 WL7 SL7 BL14 VSS cell_1t1r Linit=4.9 Tinit=300.0 Tamb=300.0
XR7C15 WL7 SL7 BL15 VSS cell_1t1r Linit=3.3 Tinit=300.0 Tamb=300.0
.ends
.subckt column_readout BL REF INHIBIT BIAS POL CTRL ENABLE SENSE BIT VDD VREAD VSS
*.iopin VSS
*.iopin BIAS
*.iopin INHIBIT
*.iopin BL
*.iopin REF
*.iopin SENSE
*.iopin ENABLE
*.iopin BIT
*.iopin POL
*.iopin CTRL
*.iopin VDD
*.iopin VREAD
XPOLARITY LOAD BIAS ROUTE POL VDD VSS mux2 DRIVE=1
XMUX ROUTE INHIBIT BL CTRL VDD VSS mux2 DRIVE=1
RLOAD LOAD VSS 10k
XAMP BL REF SENSE VREAD VSS opamp1v8
XBIT SENSE ENABLE BIT VREAD VSS logic_bridge
.ends
.subckt cell_1t1r WL SL BL VSS  Linit=3.3 Tinit=300 Tamb=300
*.iopin WL
*.iopin SL
*.iopin BL
*.iopin VSS
XMEM WL D VSS reram_slx_continuous Linit={Linit} Tinit={Tinit} Tamb={Tamb}
XSEL D SL BL VSS sky130_fd_pr__nfet_g5v0d10v5 L=0.5 W=10 m=1 ad=3 as=3 pd=20.6 ps=20.6 nrd=0 nrs=0
.ends
.subckt opamp1v8 INP INN OUT VDD VSS
VPOWER VDD VAMP 0
*.iopin INP
*.iopin INN
*.iopin OUT
*.iopin VAMP
*.iopin VSS
XM1 N1 INN TAIL VAMP sky130_fd_pr__pfet_01v8 L=1 W=20 m=1 ad=6 as=6 pd=40.6 ps=40.6 nrd=0 nrs=0
XM2 N2 INP TAIL VAMP sky130_fd_pr__pfet_01v8 L=1 W=20 m=1 ad=6 as=6 pd=40.6 ps=40.6 nrd=0 nrs=0
XM3 N1 N1 VSS VSS sky130_fd_pr__nfet_01v8 L=1 W=10 m=1 ad=3 as=3 pd=20.6 ps=20.6 nrd=0 nrs=0
XM4 N2 N1 VSS VSS sky130_fd_pr__nfet_01v8 L=1 W=10 m=1 ad=3 as=3 pd=20.6 ps=20.6 nrd=0 nrs=0
XM5 TAIL BIAS VAMP VAMP sky130_fd_pr__pfet_01v8 L=1 W=14 m=1 ad=4.2 as=4.2 pd=28.6 ps=28.6 nrd=0 nrs=0
XM6 OUT N2 VSS VSS sky130_fd_pr__nfet_01v8 L=1 W=10 m=10 ad=3 as=3 pd=20.6 ps=20.6 nrd=0 nrs=0
XM7 OUT BIAS VAMP VAMP sky130_fd_pr__pfet_01v8 L=1 W=7 m=10 ad=2.1 as=2.1 pd=14.6 ps=14.6 nrd=0 nrs=0
XM8 BIAS BIAS VAMP VAMP sky130_fd_pr__pfet_01v8 L=1 W=7 m=1 ad=2.1 as=2.1 pd=14.6 ps=14.6 nrd=0 nrs=0
RBIAS BIAS VSS 220k
CC N2 OUT 50f
.ends
VDD VDD 0 3.3
VREAD VREAD 0 1.8
XDUT WL FORWARD SL0 SL1 SL2 SL3 SL4 SL5 SL6 SL7 EN0 EN1 EN2 EN3 EN4 EN5 EN6 EN7 EN8 EN9 EN10 EN11 EN12 EN13 EN14 EN15 VDD VREAD 0 SENSE0 SENSE1 SENSE2 SENSE3 SENSE4 SENSE5 SENSE6 SENSE7 SENSE8 SENSE9 SENSE10 SENSE11 SENSE12 SENSE13 SENSE14 SENSE15 READ0 READ1 READ2 READ3 READ4 READ5 READ6 READ7 READ8 READ9 READ10 READ11 READ12 READ13 READ14 READ15 EXC0 EXC1 EXC2 EXC3 EXC4 EXC5 EXC6 EXC7 INH0 INH1 INH2 INH3 INH4 INH5 INH6 INH7 SKY130_8x16
ASENSE [ SENSE0 SENSE1 SENSE2 SENSE3 SENSE4 SENSE5 SENSE6 SENSE7 SENSE8 SENSE9 SENSE10 SENSE11 SENSE12 SENSE13 SENSE14 SENSE15 ] [ ds0 ds1 ds2 ds3 ds4 ds5 ds6 ds7 ds8 ds9 ds10 ds11 ds12 ds13 ds14 ds15 ] adc_sense
.model adc_sense adc_bridge(in_low=.18 in_high=1.62 rise_delay=1p fall_delay=1p)
ALIVE [ ds0 ds1 ds2 ds3 ds4 ds5 ds6 ds7 ds8 ds9 ds10 ds11 ds12 ds13 ds14 ds15 ] [ dr0 dr1 dr2 dr3 dr4 dr5 dr6 dr7 dc0 dc1 dc2 dc3 dc4 dc5 dc6 dc7 dc8 dc9 dc10 dc11 dc12 dc13 dc14 dc15 dbias dforward ] NULL digital_core
AROWS [ dr0 dr1 dr2 dr3 dr4 dr5 dr6 dr7 ] [ SL0 SL1 SL2 SL3 SL4 SL5 SL6 SL7 ] dac_control
ACOLUMNS [ dc0 dc1 dc2 dc3 dc4 dc5 dc6 dc7 dc8 dc9 dc10 dc11 dc12 dc13 dc14 dc15 ] [ EN0 EN1 EN2 EN3 EN4 EN5 EN6 EN7 EN8 EN9 EN10 EN11 EN12 EN13 EN14 EN15 ] dac_control
AFORWARD [dforward] [FORWARD] dac_control
ABIAS [dbias] [WL] dac_bias
.model dac_control dac_bridge(out_low=0 out_high=1 out_undef=.5 t_rise=100n t_fall=100n input_load=0)
.model dac_bias dac_bridge(out_low=0 out_high=.5 out_undef=.25 t_rise=100n t_fall=100n input_load=0)
