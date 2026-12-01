function report=check_sky130_inference_ready(stop_override,timeout_s)
%CHECK_SKY130_INFERENCE_READY Fast plant read regression, independent of RTL.
if nargin<1,stop_override=[];end
if nargin<2,timeout_s=180;end
p=edf_cosim_paths;mdl='sky130_fast_array_read';
assert(~bdIsLoaded(mdl)&&~bdIsLoaded(p.model),'Close models before the read check.');
load_system(fullfile(p.models,[p.model '.slx']));new_system(mdl);
config=copy(getActiveConfigSet(p.model));config.Name='Simscape read configuration';
attachConfigSet(mdl,config,true);setActiveConfigSet(mdl,config.Name);
cleanup=onCleanup(@() close_models({mdl,p.model}));
add_block('simulink/Ports & Subsystems/Subsystem',[mdl '/Switch array'], ...
    'Position',[330 80 650 350]);
Simulink.SubSystem.deleteContents([mdl '/Switch array']);
Simulink.BlockDiagram.copyContentsToSubsystem(p.model,[mdl '/Switch array']);
for k=1:3
    names={'WL','SL','BL'};name=names{k};
    add_block('simulink/Sources/From Workspace',[mdl '/' name], ...
        'VariableName',[name '_command'],'Interpolate','off', ...
        'OutputAfterFinalValue','Holding final value', ...
        'Position',[30 80*k 200 80*k+35]);
    add_line(mdl,[name '/1'],['Switch array/' num2str(k)]);
end
outputs={'SenseVoltage','ReadBits','Exc','Inh'};
for k=1:4
    add_block('simulink/Sinks/To Workspace',[mdl '/' outputs{k}], ...
        'VariableName',outputs{k},'SaveFormat','Timeseries','Position',[780 70*k 940 70*k+30]);
    add_line(mdl,['Switch array/' num2str(k)],[outputs{k} '/1']);
end
start=4e-6;slot=6.02e-6;active=4e-6;stop=start+8*slot;
t=[0;2e-6];sl=false(2,8);
for row=0:7
    t=[t;start+row*slot;start+row*slot+active]; %#ok<AGROW>
    mask=false(1,8);mask(row+1)=true;sl=[sl;mask;false(1,8)]; %#ok<AGROW>
end
t=[t;stop];sl=[sl;false(1,8)];
wl=.5*ones(size(t));wl(1)=0;bl=true(numel(t),16);bl(1,:)=false;
set_param(mdl,'Solver','ode23t','StopTime',num2str(stop,17),'MaxStep','1e-8', ...
    'RelTol','1e-5','AbsTol','1e-8','SimscapeLogType','none', ...
    'ReturnWorkspaceOutputs','on','MinStepSizeMsg','error');
save_system(mdl,fullfile(p.work,[mdl '.slx']));
in=Simulink.SimulationInput(mdl);in=in.setModelParameter('TimeOut',timeout_s);
if ~isempty(stop_override),in=in.setModelParameter('StopTime',num2str(stop_override,17));end
mode=getenv('EDF_SIMSCAPE_MODE');if ~isempty(mode),in=in.setModelParameter('SimulationMode',mode);end
in=in.setVariable('WL_command',timeseries(wl,t));
in=in.setVariable('SL_command',timeseries(sl,t));
in=in.setVariable('BL_command',timeseries(bl,t));
begin=tic;out=sim(in);elapsed=toc(begin);
save(fullfile(p.work,'plant_check_partial.mat'),'out','elapsed');
fprintf('Plant progress: %.6f us in %.2f wall seconds.\n',out.tout(end)*1e6,elapsed);
disp(out.SimulationMetadata.TimingInfo);
if ~isempty(stop_override)
 report=struct('completed',out.tout(end)>=stop_override-1e-15,'simulated_s',out.tout(end),'wall_s',elapsed);
 disp(report);return;
end
assert(out.tout(end)>=stop-1e-15,'Plant scan stopped early.');
config=jsondecode(fileread(fullfile(p.models,'sky130_localisation_matrix.json')));
expected=logical(config.binary_columns);observed=false(8,16);mapping=true(8,1);
for row=0:7
    sample=start+row*slot+3e-6;
    observed(row+1,:)=logical(at(out.ReadBits,sample));
    mapping(row+1)=isequal(logical(at(out.Exc,sample)),expected(row+1,1:2:16)) ...
        && isequal(logical(at(out.Inh,sample)),expected(row+1,2:2:16));
end
report=struct('passed',isequal(observed,expected)&&all(mapping), ...
    'scope','Simscape plant-only read regression; not closed-loop RTL co-simulation', ...
    'simulated_s',stop,'wall_s',elapsed,'read_bits',128,'observed',observed, ...
    'mapping_pass',mapping,'read_bias_V',.5,'row_active_s',4e-6, ...
    'consume_after_row_s',3e-6,'row_break_s',2e-6,'decision_allowance_s',1e-6);
fid=fopen(fullfile(p.work,'plant_check.json'),'w');fwrite(fid,jsonencode(report,PrettyPrint=true));fclose(fid);
save(fullfile(p.work,'plant_check.mat'),'out','report');
fprintf('%s\n',jsonencode(report));assert(report.passed,'Fast plant read/mapping mismatch.');
end
function y=at(ts,t)
x=squeeze(ts.Data);if size(x,1)~=numel(ts.Time),x=x.';end
i=find(ts.Time<=t+1e-15,1,'last');y=reshape(x(i,:),1,[]);
end
function close_models(names)
for k=1:numel(names),if bdIsLoaded(names{k}),close_system(names{k},0);end,end
end
