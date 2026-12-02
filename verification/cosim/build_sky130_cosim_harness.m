function build_sky130_cosim_harness
%BUILD_SKY130_COSIM_HARNESS Connect actual RTL and the switch/ReRAM plant.
p=edf_cosim_paths;hdl=fullfile(p.work,'hdl');
models=dir(fullfile(hdl,'*.slx'));
assert(~isempty(models),'Run prepare_sky130_hdl_cosim first.');
mdl=p.harness;assert(~bdIsLoaded(mdl),'Close the harness before rebuilding.');
load_system(fullfile(p.models,[p.model '.slx']));
new_system(mdl);config=copy(getActiveConfigSet(p.model));
config.Name='Simscape read configuration';attachConfigSet(mdl,config,true);setActiveConfigSet(mdl,config.Name);
cleanup=onCleanup(@() close_models({mdl,p.model}));
cosim='';
for k=1:numel(models)
    file=fullfile(models(k).folder,models(k).name);[~,name]=fileparts(file);
    load_system(file);
    blocks=find_system(name,'SearchDepth',1,'Type','Block');
    for j=1:numel(blocks)
        if contains(lower(get_param(blocks{j},'MaskType')),'cosim')
            cosim=blocks{j};break;
        end
    end
    if ~isempty(cosim),break;end
end
assert(~isempty(cosim),'Cannot find the generated HDL Cosimulation block.');
add_block(cosim,[mdl '/VHDL inference'],'Position',[470 80 720 650]);
% Also repair blocks generated before outputs were specified as logic.
% PortSigns: -1 inherits inputs, 0 is unsigned logic, 2 is Double.
signs=str2num(get_param([mdl '/VHDL inference'],'PortSigns')); %#ok<ST2NM>
modes=str2num(get_param([mdl '/VHDL inference'],'PortModes')); %#ok<ST2NM>
signs(modes==2)=0;
set_param([mdl '/VHDL inference'],'PortSigns',mat2str(signs));
% Explicit entity port order; HDL Verifier block names are checked below.
inputs={'clk','rst','auditory_left','auditory_right','sense_exc','sense_inh'};
outputs={'bias_read','column_valid','read_done','rows','columns','row_address', ...
    'spikes','event_done','accepted','rejected','pending','peak','busy', ...
    'overflow','sense_error','read_fault','membrane_ol','membrane_or'};
query=fileread(fullfile(hdl,'hdlverifier_tcl_query_info.txt'));
inNames=regexp(query,'(?m)^\s*In:\s+\{(\w+)(?:\[[^\]]+\])?\}','tokens');
outNames=regexp(query,'(?m)^\s*Out:\s+\{(\w+)(?:\[[^\]]+\])?\}','tokens');
assert(isequal([inNames{:}],inputs)&&isequal([outNames{:}],outputs),'HDL entity port order changed.');
ph=get_param([mdl '/VHDL inference'],'PortHandles');
assert(numel(ph.Inport)==numel(inputs)&&numel(ph.Outport)==numel(outputs), ...
    'Generated HDL port count differs from the adapter.');
load_system(fullfile(p.models,[p.model '.slx']));
add_block('simulink/Ports & Subsystems/Subsystem',[mdl '/Dynamic ReRAM array'], ...
    'Position',[1100 110 1440 430]);
Simulink.SubSystem.deleteContents([mdl '/Dynamic ReRAM array']);
Simulink.BlockDiagram.copyContentsToSubsystem(p.model,[mdl '/Dynamic ReRAM array']);
add_block('simulink/Sources/Pulse Generator',[mdl '/50 MHz clock'], ...
    'PulseType','Sample based','Amplitude','1','Period','2','PulseWidth','1', ...
    'PhaseDelay','1','SampleTime','10e-9', ...
    'Position',[30 50 180 85]);
add_block('simulink/Sources/Step',[mdl '/Startup reset'], ...
    'Time','1e-7','Before','1','After','0','SampleTime','10e-9', ...
    'Position',[30 125 180 160]);
for ear=0:1
    name={'Left auditory events','Right auditory events'};name=name{ear+1};
    add_block('simulink/Sources/Pulse Generator',[mdl '/' name], ...
        'PulseType','Sample based','Amplitude','1','Period','1250', ...
        'PulseWidth','2','PhaseDelay',num2str(1000+500*ear),'SampleTime','10e-9', ...
        'Position',[30 250+ear*90 200 285+ear*90]);
end
add_block('simulink/Sources/Step',[mdl '/Input window'], ...
    'Time','80e-6','Before','1','After','0','SampleTime','10e-9', ...
    'Position',[30 410 180 440]);
for ear=0:1
    names={'Left','Right'};name=names{ear+1};
    add_block('simulink/Logic and Bit Operations/Logical Operator',[mdl '/' name ' valid'], ...
        'Operator','AND','Inputs','2','Position',[270 250+ear*90 330 285+ear*90]);
    add_line(mdl,[name ' auditory events/1'],[name ' valid/1'],'autorouting','on');
    add_line(mdl,'Input window/1',[name ' valid/2'],'autorouting','on');
end
% HDL Verifier requires Boolean for scalar std_logic ports.
for name={'50 MHz clock','Startup reset'}
    original=name{1};converted=[original ' logic'];
    add_block('simulink/Signal Attributes/Data Type Conversion',[mdl '/' converted], ...
        'OutDataTypeStr','boolean','Position',[230 45+75*strcmp(original,'Startup reset') 350 75+75*strcmp(original,'Startup reset')]);
    add_line(mdl,[original '/1'],[converted '/1'],'autorouting','on');
end
sources={'50 MHz clock logic','Startup reset logic','Left valid','Right valid'};
for k=1:4,add_line(mdl,[sources{k} '/1'],['VHDL inference/' num2str(k)],'autorouting','on');end
add_block('simulink/Math Operations/Gain',[mdl '/Read profile 0.5 V'], ...
    'Gain','0.5','OutDataTypeStr','double','ParamDataTypeStr','double', ...
    'Position',[820 45 980 80]);
add_line(mdl,'VHDL inference/1','Read profile 0.5 V/1','autorouting','on');
add_line(mdl,'Read profile 0.5 V/1','Dynamic ReRAM array/1','autorouting','on');
decode(mdl,'Rows',8,4,[800 135]);
add_line(mdl,'Rows decoder/1','Dynamic ReRAM array/2','autorouting','on');
decode(mdl,'Columns',16,5,[800 430]);
add_line(mdl,'Columns decoder/1','Dynamic ReRAM array/3','autorouting','on');
for k=1:2
    name={'Exc','Inh'};name=name{k};x=1510;y=200+150*(k-1);
    add_block('simulink/Signal Attributes/Data Type Conversion',[mdl '/' name ' double'], ...
        'OutDataTypeStr','double','Position',[x y x+100 y+30]);
    add_block('simulink/Math Operations/Gain',[mdl '/' name ' packed'], ...
        'Gain','[1 2 4 8 16 32 64 128]','Multiplication','Matrix(K*u)', ...
        'Position',[x+150 y x+300 y+30]);
    add_block('simulink/Signal Attributes/Data Type Conversion',[mdl '/' name ' uint8'], ...
        'OutDataTypeStr','uint8','Position',[x+350 y x+450 y+30]);
    % No extra clocked E/I register: the plant already contains propagation
    % delay. RTL samples these live decisions at its own valid clock edge.
    add_line(mdl,['Dynamic ReRAM array/' num2str(k+2)],[name ' double/1'],'autorouting','on');
    add_line(mdl,[name ' double/1'],[name ' packed/1'],'autorouting','on');
    add_line(mdl,[name ' packed/1'],[name ' uint8/1'],'autorouting','on');
    add_block('simulink/Discrete/Zero-Order Hold',[mdl '/' name ' HDL sample'], ...
        'SampleTime','10e-9','Position',[x+480 y x+590 y+30]);
    add_line(mdl,[name ' uint8/1'],[name ' HDL sample/1'],'autorouting','on');
    add_line(mdl,[name ' HDL sample/1'],['VHDL inference/' num2str(k+4)],'autorouting','on');
    capture(mdl,[name ' HDL sample'],1,['sense_' lower(name)],2180,y);
end
for k=1:numel(outputs),capture(mdl,'VHDL inference',k,outputs{k},2300,40*k);end
capture(mdl,'50 MHz clock',1,'clock',2300,800);
capture(mdl,'Left valid',1,'auditory_left',2300,850);
capture(mdl,'Right valid',1,'auditory_right',2300,900);
set_param(mdl,'Solver','ode23t','StopTime','200e-6','MaxStep','10e-9', ...
    'RelTol','1e-5','AbsTol','1e-8','SimscapeLogType','none', ...
    'ReturnWorkspaceOutputs','on','MinStepSizeMsg','error');
note=Simulink.Annotation(mdl,sprintf(['CLOSED LOOP: actual VHDL + 128 dynamic ReRAM cells\n' ...
    'Steady 0.5 V read bias; 3 us consume / 4 us row active / 2 us all-off break.\n' ...
    'Readout is nominal BL>REF with a 1 us behavioural propagation allowance.\n' ...
    'Explicit 50 MHz clock, 100 ns startup reset, 12.5 us raw auditory event spacing.\n' ...
    'Sources are synthetic events for integration testing, not a microphone encoder.']));
note.Position=[470 -100 1700 -10];
set_param(mdl,'ZoomFactor','FitSystem');
save_system(mdl,p.harness_file);
meta=struct('inputs',{inputs},'outputs',{outputs},'sample_time_s',10e-9);
f=fopen(fullfile(p.work,'port_contract.json'),'w');fwrite(f,jsonencode(meta,PrettyPrint=true));fclose(f);
fprintf('Saved closed-loop harness %s\n',p.harness_file);
end
function decode(mdl,name,width,port,position)
% Native compiled Simulink arithmetic, grouped for a readable root diagram.
x=position(1);y=position(2);sub=[mdl '/' name ' decoder'];
add_block('simulink/Ports & Subsystems/Subsystem',sub,'Position',[x y x+170 y+90]);
Simulink.SubSystem.deleteContents(sub);
add_block('simulink/Sources/In1',[sub '/Packed'],'Position',[20 100 50 120]);
add_block('simulink/Signal Attributes/Data Type Conversion',[sub '/Numeric value'], ...
    'OutDataTypeStr','double','Position',[60 100 95 130]);
add_line(sub,'Packed/1','Numeric value/1','autorouting','on');
add_block('simulink/Signal Routing/Mux',[sub '/Bits'],'Inputs',num2str(width), ...
    'Position',[270 30 275 30+width*35]);
for bit=0:width-1
    leaf=['Bit' num2str(bit)];
    add_block('simulink/User-Defined Functions/Fcn',[sub '/' leaf], ...
        'Expr',sprintf('floor(u/%d)-2*floor(u/%d)',2^bit,2^(bit+1)), ...
        'Position',[100 30+bit*35 240 55+bit*35]);
    add_line(sub,'Numeric value/1',[leaf '/1'],'autorouting','on');
    add_line(sub,[leaf '/1'],['Bits/' num2str(bit+1)],'autorouting','on');
end
add_block('simulink/Signal Attributes/Data Type Conversion',[sub '/Logical mask'], ...
    'OutDataTypeStr','boolean','Position',[330 100 430 130]);
add_block('simulink/Sinks/Out1',[sub '/Mask'],'Position',[480 100 510 120]);
add_line(sub,'Bits/1','Logical mask/1','autorouting','on');
add_line(sub,'Logical mask/1','Mask/1','autorouting','on');
add_line(mdl,['VHDL inference/' num2str(port)],[name ' decoder/1'],'autorouting','on');
end
function capture(mdl,source,port,name,x,y)
add_block('simulink/Sinks/To Workspace',[mdl '/Log ' name], ...
    'VariableName',name,'SaveFormat','Structure With Time','Position',[x y x+150 y+22]);
add_line(mdl,[source '/' num2str(port)],['Log ' name '/1'],'autorouting','on');
end
function close_models(names)
for k=1:numel(names),if bdIsLoaded(names{k}),close_system(names{k},0);end,end
end
