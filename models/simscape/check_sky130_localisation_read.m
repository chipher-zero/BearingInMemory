function check_sky130_localisation_read
%CHECK_SKY130_LOCALISATION_READ Read every row of the saved localisation matrix.
% Tests saved cell initialization; no state overrides in the test harness.
here=fileparts(mfilename('fullpath'));root=fileparts(fileparts(here));addpath(here);
source='SKY130_1S1R_DriverReady';work=fullfile(root,'build','sky130_driver_switches');
Simulink.fileGenControl('set','CacheFolder',fullfile(work,'cache'), ...
    'CodeGenFolder',fullfile(work,'codegen'),'createDir',true);
config=jsondecode(fileread(fullfile(here,'sky130_localisation_matrix.json')));
expected=logical(config.binary_columns);assert(isequal(size(expected),[8 16]));
mdl='sky130_localisation_array_read';
assert(~bdIsLoaded(source)&&~bdIsLoaded(mdl),'Close models before the saved-file check.');
load_system(fullfile(here,[source '.slx']));new_system(mdl);
cleanup=onCleanup(@() close_all({mdl,source}));
dut=[mdl '/DriverReady'];
add_block('simulink/Ports & Subsystems/Subsystem',dut,'Position',[350 50 800 450]);
Simulink.SubSystem.deleteContents(dut);
Simulink.BlockDiagram.copyContentsToSubsystem(source,dut);
cells=find_system([dut '/Array'],'SearchDepth',1,'ReferencedSubsystem','NV_Memristor_SKY');
assert(numel(cells)==128,'The test must contain all 128 actual ReRAM cells.');
xy=zeros(128,2);
for k=1:128,p=get_param(cells{k},'Position');xy(k,:)=[mean(p([2 4])) mean(p([1 3]))];end
[~,order]=sortrows(xy,[1 2]);cells=cells(order);
for k=1:128
    r=floor((k-1)/16)+1;c=mod(k-1,16)+1;
    initial=config.HRS_initial_filament_nm;if expected(r,c),initial=config.LRS_initial_filament_nm;end
    assert(str2double(get_param(cells{k},'L_init_nm'))==initial, ...
        'Saved model has incorrect initialization at row %d, column %d.',r-1,c-1);
end
names={'WL','SL','BL'};
for k=1:3
    b=[mdl '/' names{k} ' Command'];
    add_block('simulink/Sources/From Workspace',b,'VariableName',[lower(names{k}) '_command'], ...
        'Interpolate','off','OutputAfterFinalValue','Holding final value', ...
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
settle=6e-6;hold=50e-9;slot=settle+hold;start=1e-7;
starts=start+(0:7)'*slot;samples=starts+settle;stop=start+8*slot;
set_param(mdl,'Solver','ode23t','StopTime',num2str(stop,17),'MaxStep','1e-8', ...
    'RelTol','1e-5','AbsTol','1e-8','ReturnWorkspaceOutputs','on', ...
    'SimscapeLogType','none','SaveState','on','StateSaveName','xout','SaveFormat','Dataset', ...
    'MinStepSizeMsg','error');
save_system(mdl,fullfile(work,[mdl '.slx']));
times=[0;starts;stop];sl=[false(1,8);logical(eye(8));false(1,7) true];
in=Simulink.SimulationInput(mdl);in=in.setModelParameter('TimeOut',180);
in=in.setVariable('wl_command',timeseries([0;.5*ones(9,1)],times));
in=in.setVariable('sl_command',timeseries(sl,times));
in=in.setVariable('bl_command',timeseries([false(1,16);true(9,16)],times));
fprintf('Checking saved localisation matrix: 38 LRS / 90 HRS, all 8 rows, 0.5 V WL...\n');
try
    out=sim(in);
    save(fullfile(work,'localisation_matrix_read.mat'),'out','expected','samples');
    assert(out.tout(end)>=stop-1e-15,'Full scan stopped early at %.9g s.',out.tout(end));
catch failure
    report=struct('status','simulation_failed','model',source,'error',failure.message, ...
        'expected_bits',expected,'word_bias_v',.5,'input_filter_tau_s',1e-6);
    write_report(work,report);rethrow(failure);
end
bits=out.get('ReadBits');volts=out.get('SenseVoltage');exc=out.get('Exc');inh=out.get('Inh');
observed=false(8,16);sense=zeros(8,16);observed_exc=false(8,8);observed_inh=false(8,8);
for r=1:8
    observed(r,:)=logical(sample(bits,samples(r)));
    sense(r,:)=sample(volts,samples(r));
    observed_exc(r,:)=logical(sample(exc,samples(r)));
    observed_inh(r,:)=logical(sample(inh,samples(r)));
    fprintf('Row %d (%s): expected %s, observed %s\n',r-1,config.rows{r}, ...
        sprintf('%d',expected(r,:)),sprintf('%d',observed(r,:)));
end
states=out.get('xout');changes=[];temperatures=[];
for k=1:states.numElements
    el=states.getElement(k);path=el.BlockPath.getBlock(el.BlockPath.getLength);
    if endsWith(path,'/Filament Integrator')
        changes(end+1)=max(abs(el.Values.Data(:)-el.Values.Data(1))); %#ok<AGROW>
    elseif endsWith(path,'/Temperature Integrator')
        temperatures(end+1)=max(el.Values.Data(:)); %#ok<AGROW>
    end
end
assert(numel(changes)==128&&numel(temperatures)==128,'Missing actual cell-state recordings.');
errors=nnz(observed~=expected)+nnz(observed_exc~=expected(:,1:2:16))+nnz(observed_inh~=expected(:,2:2:16));
status='passed';if errors,status='read_mismatch';end
report=struct('status',status,'model',source,'scope','Actual saved localisation matrix, all eight rows, no test-only cell overrides', ...
    'word_bias_v',.5,'input_filter_order',1,'input_filter_tau_s',1e-6, ...
    'duration_s',out.tout(end),'settle_s',settle,'hold_s',hold, ...
    'sample_times_s',samples,'rows',{config.rows},'destinations',{config.destinations}, ...
    'expected_bits',expected,'read_bits',observed,'sense_v',sense,'mismatches',nnz(observed~=expected), ...
    'ei_mapping_mismatches',errors-nnz(observed~=expected),'LRS_cells',nnz(expected),'HRS_cells',128-nnz(expected), ...
    'max_filament_excursion_nm',max(changes),'max_temperature_k',max(temperatures));
write_report(work,report);
assert(errors==0,'Localisation matrix read-back failed: %d mismatches including E/I mapping.',errors);
fprintf('PASS: saved localisation matrix read correctly: all 128 bits, all 8 rows, E/I mapping correct.\n');
end
function value=sample(ts,t)
k=find(ts.Time<=t+eps(t),1,'last');assert(~isempty(k)&&t-ts.Time(k)<2e-8,'Missing sample near requested read time.');
value=ts.Data(k,:);
end
function write_report(work,value)
fid=fopen(fullfile(work,'localisation_matrix_read_results.json'),'w');
fwrite(fid,jsonencode(value,'PrettyPrint',true));fclose(fid);
end
function signal(mdl,a,ai,b,bi)
p=get_param(a,'PortHandles');q=get_param(b,'PortHandles');add_line(mdl,p.Outport(ai),q.Inport(bi),'autorouting','on');
end
function close_all(names)
for k=1:numel(names),if bdIsLoaded(names{k}),close_system(names{k},0);end,end
end
