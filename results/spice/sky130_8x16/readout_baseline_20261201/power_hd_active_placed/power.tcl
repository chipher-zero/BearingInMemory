read_liberty /headless/pdk/share/pdk/sky130B/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_verilog /foss/designs/build/energy_1v8_baseline_20261201/hd_placed.v
link_design diana_crossbar_inference
create_clock -name core -period 10 [get_ports clk]
set_input_transition 0.1 [all_inputs]
set_input_delay 0 -clock core [get_ports {auditory_valid* rst sense_exc* sense_inh* sense_valid service_enable}]
set_output_delay 0 -clock core [all_outputs]
read_vcd -scope replay_tb/device/dut /foss/designs/build/energy_1v8_baseline_20261201/power_hd_active_placed/activity.vcd
report_activity_annotation
report_power -digits 10
report_checks -path_delay min -group_path_count 1 -digits 4
exit
