function configure_sky130_driver_filtering
%CONFIGURE_SKY130_DRIVER_FILTERING Apply the agreed first-order 1 us inputs.
% Changes only the 33 external voltage-drive converters in DriverReady.
here=fileparts(mfilename('fullpath'));work=fullfile(fileparts(fileparts(here)),'build','sky130_driver_ready');
addpath(here);
Simulink.fileGenControl('set','CacheFolder',fullfile(work,'cache'), ...
    'CodeGenFolder',fullfile(work,'codegen'),'createDir',true);
mdl='SKY130_1T1R_DriverReady';file=fullfile(here,[mdl '.slx']);
assert(~bdIsLoaded(mdl),'Close DriverReady before updating its saved settings.');
backup=fullfile(work,'SKY130_1T1R_DriverReady.before_input_filtering.slx');
if ~isfile(backup),copyfile(file,backup);end
load_system(file);cleanup=onCleanup(@() close_system(mdl,0));
paths={[mdl '/Word Line Bias Driver/WL Input']};
for k=0:7
    paths{end+1}=sprintf('%s/SL Drivers/SL%d Input',mdl,k); %#ok<AGROW>
    paths{end+1}=sprintf('%s/Word Line Routing/Control%d Input',mdl,k); %#ok<AGROW>
end
for k=0:15
    paths{end+1}=sprintf('%s/Column Readout/Column%d/Control Input',mdl,k); %#ok<AGROW>
end
assert(numel(paths)==33);
for k=1:numel(paths)
    set_param(paths{k},'FilteringAndDerivatives','filter', ...
        'SimscapeFilterOrder','1','InputFilterTimeConstant','1e-6');
end
description=get_param(mdl,'Description');
description=strrep(description,'No input or solver filtering added.', ...
    'Driver inputs use first-order filtering, tau=1 us.');
set_param(mdl,'Description',description);
save_system(mdl,file);
fprintf('PASS: saved first-order input filtering, tau=1 us, on all 33 driver converters.\n');
end
