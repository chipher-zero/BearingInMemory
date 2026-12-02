function prepare_sky130_hdl_cosim
%PREPARE_SKY130_HDL_COSIM Compile actual inference RTL with HDL Verifier.
p=edf_cosim_paths;
assert(license('test','EDA_Simulator_Link'),'HDL Verifier licence unavailable.');
folder=fullfile(p.work,'hdl');if ~isfolder(folder),mkdir(folder);end
original=pwd;cleanup=onCleanup(@() cd(original));cd(folder);
c=cosimulationConfiguration('Vivado Simulator','Simulink','diana_simscape_cosim');
c.HDLFiles={ ...
    fullfile(p.root,'hardware','rtl','diana_event','diana_event_neuron.vhd'), ...
    fullfile(p.root,'hardware','rtl','diana_event','diana_leak_timer.vhd'), ...
    fullfile(p.root,'hardware','rtl','diana_event','diana_localisation_bank.vhd'), ...
    fullfile(p.root,'hardware','rtl','diana_inference','diana_inference_controller.vhd'), ...
    fullfile(p.root,'hardware','rtl','diana_inference','diana_localisation_inference.vhd'), ...
    fullfile(p.root,'hardware','rtl','diana_crossbar','crossbar_read_sequencer.vhd'), ...
    fullfile(p.root,'hardware','rtl','diana_crossbar','diana_crossbar_inference.vhd'), ...
    fullfile(p.root,'hardware','rtl','diana_crossbar','cosim','diana_simscape_cosim.vhd')};
% A caller may select a tested Vivado installation without editing sources.
vivado=getenv('EDF_VIVADO_BIN');if ~isempty(vivado),c.HDLSimulatorPath=vivado;end
% Clock/reset are explicit Simulink signals. The HDL runs on the same timeline
% as the physical plant; there is no hidden pre-run or clock/enable retiming.
c.ClockPortRegularExpression='^$';c.ResetPortRegularExpression='^$';
c.HDLTimeUnit='ns';c.HDLTimePrecision='1ps';c.PreCosimulationRunTime=0;
c.AutoTimeScale=false;c.TimeScale={1,'s'};
c.specifyOutput('default_output_definition','DataType','Fixedpoint', ...
    'Signed',false,'FractionLength',0,'SampleTime',10e-9);
c.HDLDebug='wave';
setenv('EDF_COSIM_ROOT',p.root);
c.HDLCompilationCommand=fileread(fullfile(p.here,'compile_vivado_query.tcl'));
save(fullfile(p.work,'cosim_config.mat'),'c');
runWorkflow(c);
fprintf('Generated HDL Verifier block under %s\n',folder);
end
