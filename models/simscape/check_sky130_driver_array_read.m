function check_sky130_driver_array_read(source)
%CHECK_SKY130_DRIVER_ARRAY_READ Check the saved localisation array.
% The active switch model uses full matrix read-back without state overrides.
if nargin<1,source='SKY130_1S1R_DriverReady';end
if strcmp(source,'SKY130_1S1R_DriverReady'),check_sky130_localisation_read;return;end
% Explicit transistor model argument retains the earlier mixed-row diagnostic.
% Test-only initial states: alternating LRS/HRS on row 0; other rows retain HRS.
% No original model is saved or device equation changed.
here=fileparts(mfilename('fullpath'));root=fileparts(fileparts(here));addpath(here);
work=fullfile(root,'build','sky130_driver_ready');
switch_selector=strcmp(source,'SKY130_1S1R_DriverReady');
if switch_selector,work=fullfile(root,'build','sky130_driver_switches');end
Simulink.fileGenControl('set','CacheFolder',fullfile(work,'cache'), ...
    'CodeGenFolder',fullfile(work,'codegen'),'createDir',true);
mdl='sky130_actual_array_read';if switch_selector,mdl='sky130_actual_switch_array_read';end
assert(~bdIsLoaded(source)&&~bdIsLoaded(mdl),'Close the models before the saved-file check.');
load_system(fullfile(here,[source '.slx']));new_system(mdl);
cleanup=onCleanup(@() close_all({mdl,source}));
dut=[mdl '/DriverReady'];
add_block('simulink/Ports & Subsystems/Subsystem',dut,'Position',[350 50 800 450]);
Simulink.SubSystem.deleteContents(dut);
Simulink.BlockDiagram.copyContentsToSubsystem(source,dut);
cells=find_system([dut '/Array'],'SearchDepth',1,'ReferencedSubsystem','NV_Memristor_SKY');
assert(numel(cells)==128,'The test must contain all 128 actual ReRAM cells.');
positions=zeros(128,2);
for k=1:128
    pos=get_param(cells{k},'Position');positions(k,:)=[mean(pos([2 4])) mean(pos([1 3]))];
end
[~,order]=sortrows(positions,[1 2]);cells=cells(order);
expected=false(1,16);expected(1:2:16)=true;
for k=1:16
    initial='3.3';if expected(k),initial='4.9';end
    set_param(cells{k},'L_init_nm',initial);
end
names={'WL','SL','BL'};values={'.5','[true false false false false false false false]','true(1,16)'};
for k=1:3
    b=[mdl '/' names{k} ' Command'];
    add_block('simulink/Sources/From Workspace',b, ...
        'VariableName',[lower(names{k}) '_command'],'Interpolate','off', ...
        'OutputAfterFinalValue','Holding final value', ...
        'Position',[40 60+k*90 240 90+k*90]);
    signal(mdl,b,1,dut,k);
end
names={'SenseVoltage','ReadBits','Exc','Inh'};
for k=1:4
    b=[mdl '/' names{k} ' Capture'];
    add_block('simulink/Sinks/To Workspace',b,'VariableName',names{k}, ...
        'SaveFormat','Timeseries','Position',[950 60+k*90 1100 90+k*90]);
    signal(mdl,dut,k,b,1);
end
set_param(mdl,'Solver','ode23t','StopTime','6e-6','MaxStep','1e-8', ...
    'RelTol','1e-5','AbsTol','1e-8','ReturnWorkspaceOutputs','on', ...
    'SimscapeLogType','none','SaveState','on','StateSaveName','xout','SaveFormat','Dataset', ...
    'MinStepSizeMsg','error');
save_system(mdl,fullfile(work,[mdl '.slx']));
fprintf('Checking actual 128-cell array: 0.5 V WL, mixed LRS/HRS row 0...\n');
in=Simulink.SimulationInput(mdl);in=in.setModelParameter('TimeOut',120);
times=[0;1e-7;6e-6];
in=in.setVariable('wl_command',timeseries([0;.5;.5],times));
sl=false(3,8);sl(2:3,1)=true;
in=in.setVariable('sl_command',timeseries(sl,times));
in=in.setVariable('bl_command',timeseries([false(1,16);true(2,16)],times));
out=sim(in);
save(fullfile(work,'actual_array_read.mat'),'out','expected');
assert(out.tout(end)>=6e-6-1e-15,'Full array run stopped early at %.9g s.',out.tout(end));
bits=out.get('ReadBits');volts=out.get('SenseVoltage');exc=out.get('Exc');inh=out.get('Inh');
observed=logical(bits.Data(end,:));
assert(isequal(observed,expected),'The actual array did not recover the mixed row.');
assert(isequal(logical(exc.Data(end,:)),expected(1:2:16)));
assert(isequal(logical(inh.Data(end,:)),expected(2:2:16)));
states=out.get('xout');l_change=[];max_temperature=[];
for k=1:states.numElements
    el=states.getElement(k);path=el.BlockPath.getBlock(el.BlockPath.getLength);
    if endsWith(path,'/Filament Integrator')
        l_change(end+1)=max(abs(el.Values.Data(:)-el.Values.Data(1))); %#ok<AGROW>
    elseif endsWith(path,'/Temperature Integrator')
        max_temperature(end+1)=max(el.Values.Data(:)); %#ok<AGROW>
    end
end
assert(numel(l_change)==128 && numel(max_temperature)==128,'Missing actual cell-state recordings.');
results=struct('scope','Actual 128-cell model; initialized states, filtered read command, no programming test', ...
    'word_bias_v',.5,'duration_s',out.tout(end),'expected_bits',expected, ...
    'input_filter_order',1,'input_filter_tau_s',1e-6,'command_step_time_s',1e-7, ...
    'read_bits',observed,'sense_v',volts.Data(end,:),'max_filament_excursion_nm',max(l_change), ...
    'max_temperature_k',max(max_temperature),'cell_count',128);
fid=fopen(fullfile(work,'actual_array_read_results.json'),'w');
fwrite(fid,jsonencode(results,'PrettyPrint',true));fclose(fid);
fprintf('PASS: actual 128-cell array recovered 1010101010101010 at 0.5 V WL over 6 us.\n');
end
function signal(mdl,a,ai,b,bi)
p=get_param(a,'PortHandles');q=get_param(b,'PortHandles');
add_line(mdl,p.Outport(ai),q.Inport(bi),'autorouting','on');
end
function close_all(names)
for k=1:numel(names),if bdIsLoaded(names{k}),close_system(names{k},0);end,end
end
