read_lef /headless/pdk/share/pdk/sky130B/libs.ref/sky130_fd_sc_hd/techlef/sky130_fd_sc_hd__nom.tlef
read_lef /headless/pdk/share/pdk/sky130B/libs.ref/sky130_fd_sc_hd/lef/sky130_fd_sc_hd.lef
read_liberty /headless/pdk/share/pdk/sky130B/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_verilog /foss/designs/build/energy_asic_20261201/hd_mapped.v
link_design diana_crossbar_inference
initialize_floorplan -utilization 40 -aspect_ratio 1 -core_space 5 -site unithd
make_tracks
create_clock -name core -period 10 [get_ports clk]
set_clock_uncertainty -setup 0.2 [get_clocks core]
set_input_transition 0.1 [all_inputs]
set_input_delay 0 -clock core [get_ports {auditory_valid* rst sense_exc* sense_inh* sense_valid service_enable}]
set_output_delay 0 -clock core [all_outputs]
set_wire_rc -signal -layer met2
set_wire_rc -clock -layer met3
place_pins -hor_layers met3 -ver_layers met2
global_placement -density 0.55
estimate_parasitics -placement
repair_design -slew_margin 10 -cap_margin 10
repair_timing -setup -setup_margin 1.0 -max_passes 30
detailed_placement
estimate_parasitics -placement
repair_design -slew_margin 10 -cap_margin 10
repair_timing -setup -setup_margin 1.0 -max_passes 30
detailed_placement
estimate_parasitics -placement
report_checks -path_delay max -group_path_count 1 -digits 4
report_checks -path_delay min -group_path_count 1 -digits 4
report_check_types -max_slew -max_capacitance
write_verilog /foss/designs/build/energy_asic_20261201/hd_placed.v
write_db /foss/designs/build/energy_asic_20261201/hd_placed.odb
exit
