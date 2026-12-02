function p=edf_cosim_paths
%EDF_COSIM_PATHS Resolve the checkout without machine-specific paths.
p.here=fileparts(mfilename('fullpath'));
p.root=fileparts(fileparts(p.here));
if ~isempty(getenv('EDF_TEST_ROOT')),p.root=getenv('EDF_TEST_ROOT');end
p.models=fullfile(p.root,'models','simscape');
p.work=fullfile(p.root,'build','verification','cosim');
p.model='SKY130_1S1R_InferenceReady';
p.source='SKY130_1S1R_DriverReady';
p.harness='sky130_rtl_closed_loop';
p.harness_file=fullfile(p.work,'hdl',[p.harness '.slx']);
if ~isfolder(p.work),mkdir(p.work);end
addpath(p.models,p.here);
Simulink.fileGenControl('set','CacheFolder',fullfile(p.work,'cache'), ...
    'CodeGenFolder',fullfile(p.work,'codegen'),'createDir',true);
end
