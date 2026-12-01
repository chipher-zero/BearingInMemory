# HDL Verifier interface discovery, explicitly compiling VHDL-2008.
try {
    create_project -force wizprj hdlverifier_wizard_project
    set root [file normalize $::env(EDF_COSIM_ROOT)]
    foreach source {
        hardware/rtl/diana_event/diana_event_neuron.vhd
        hardware/rtl/diana_event/diana_leak_timer.vhd
        hardware/rtl/diana_event/diana_localisation_bank.vhd
        hardware/rtl/diana_inference/diana_inference_controller.vhd
        hardware/rtl/diana_inference/diana_localisation_inference.vhd
        hardware/rtl/diana_crossbar/crossbar_read_sequencer.vhd
        hardware/rtl/diana_crossbar/diana_crossbar_inference.vhd
        hardware/rtl/diana_crossbar/cosim/diana_simscape_cosim.vhd
    } { add_file [file join $root $source] }
    set_property file_type {VHDL 2008} [get_files *.vhd]
    set_property top diana_simscape_cosim [get_filesets sim_1]
    set_property xelab.snapshot mwcosim_query [get_filesets sim_1]
    set_property source_mgmt_mode All [current_project]
    set_property SOURCE_SET sources_1 [get_filesets sim_1]
    update_compile_order -fileset sim_1
    launch_simulation
    set TOP_MODULE [get_property top [get_fileset sim_1]]
    set INPORT_NAMES [get_objects -filter { type == in_port }]
    set OUTPORT_NAMES [get_objects -filter { type == out_port }]
    report_scope [current_scope] > hdlverifier_tcl_query_info.txt
    foreach port [concat $INPORT_NAMES $OUTPORT_NAMES] {
        report_object $port >> hdlverifier_tcl_query_info.txt
    }
} on error { errMsg errDetails } {
    puts "CAUGHT ERROR: $errMsg, $errDetails"
    exit 11
}
exit
