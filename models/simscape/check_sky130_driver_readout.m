function check_sky130_driver_readout(source)
%CHECK_SKY130_DRIVER_READOUT Read the actual saved ReRAM model at 0.5 V WL.
% Copies the saved selector and read-out, retaining the referenced ReRAM model.
% Initial filament states exercise HRS/LRS; this is not a programming test.
here=fileparts(mfilename('fullpath')); root=fileparts(fileparts(here));
work=fullfile(root,'build','sky130_driver_ready'); addpath(here);
if nargin<1,source='SKY130_1T1R_DriverReady';end
switch_selector=strcmp(source,'SKY130_1S1R_DriverReady');
if switch_selector,work=fullfile(root,'build','sky130_driver_switches');end
Simulink.fileGenControl('set','CacheFolder',fullfile(work,'cache'), ...
    'CodeGenFolder',fullfile(work,'codegen'),'createDir',true);
mdl='sky130_actual_reram_read';
if switch_selector,mdl='sky130_actual_switch_read';end
assert(~bdIsLoaded(source) && ~bdIsLoaded(mdl),'Close the models before this saved-file check.');
load_system(fullfile(here,[source '.slx'])); new_system(mdl);
cleanup=onCleanup(@() close_all({mdl,source}));
add_block([source '/Column Readout/Column0'],[mdl '/Readout'],'Position',[800 100 1100 400]);
add_block([source '/Reference Divider'],[mdl '/Reference Divider'],'Position',[300 700 500 800]);
add_block([source '/Floating Reference'],[mdl '/Floating Reference'],'Position',[300 850 500 950]);
add_block([source '/Word Line Routing/Row0 Switch'],[mdl '/WL Switch'],'Position',[300 100 390 180]);
selector='N-Channel MOSFET1';if switch_selector,selector='Selector Switch0';end
add_block([source '/Array/' selector],[mdl '/Selector'],'Position',[550 300 585 376]);
add_block([source '/Array/Array Solver'],[mdl '/Solver'],'Position',[100 850 150 900]);
add_block('fl_lib/Electrical/Electrical Sources/Controlled Voltage Source',[mdl '/Word Bias'],'Position',[100 100 140 140]);
add_block('fl_lib/Electrical/Electrical Sources/Controlled Voltage Source',[mdl '/Gate Bias'],'Position',[100 350 140 390]);
add_block('fl_lib/Electrical/Electrical Sources/Controlled Voltage Source',[mdl '/Route Bias'],'Position',[100 500 140 540]);
for name={'Word','Gate','Route'}
    label=name{1};
    add_block('simulink/Sources/From Workspace',[mdl '/' label ' Waveform'], ...
        'VariableName',[lower(label) '_drive'],'Interpolate','off', ...
        'OutputAfterFinalValue','Holding final value','Position',[20 30 120 60]);
    add_block('nesl_utility/Simulink-PS Converter',[mdl '/' label ' Converter'], ...
        'Unit','V','FilteringAndDerivatives','filter','SimscapeFilterOrder','1', ...
        'InputFilterTimeConstant','1e-6','Position',[150 30 190 60]);
    signal(mdl,[mdl '/' label ' Waveform'],1,[mdl '/' label ' Converter'],1);
    cp=ports([mdl '/' label ' Converter']); bp=ports([mdl '/' label ' Bias']);
    join(mdl,cp.RConn(1),bp.RConn(1));
end
add_block('fl_lib/Electrical/Electrical Elements/Electrical Reference',[mdl '/Ground'],'Position',[100 700 125 725]);
add_block([source '/Array/NV_Memristor_SKY'],[mdl '/ReRAM'], ...
    'Orientation','right','Position',[440 200 510 260]);
add_block('fl_lib/Electrical/Electrical Sensors/Current Sensor',[mdl '/Cell Current'], ...
    'Position',[510 270 550 310]);
ip=ports([mdl '/Cell Current']);
add_block('nesl_utility/PS-Simulink Converter',[mdl '/Current Converter'], ...
    'Unit','A','Position',[600 300 640 330]);
ic=ports([mdl '/Current Converter']);join(mdl,ip.RConn(1),ic.LConn(1));
add_block('simulink/Sinks/To Workspace',[mdl '/Current Output'], ...
    'VariableName','CellCurrent','SaveFormat','Timeseries','Position',[700 300 800 330]);
signal(mdl,[mdl '/Current Converter'],1,[mdl '/Current Output'],1);
add_block('simulink/Sources/Constant',[mdl '/BL Enable'],'Value','true', ...
    'OutDataTypeStr','boolean','Position',[650 50 700 80]);
signal(mdl,[mdl '/BL Enable'],1,[mdl '/Readout'],1);
loadp=ports([mdl '/Readout/Sense Load']); cg=ports([mdl '/Readout/Ground']);
probe([mdl '/Readout'],'Load Probe',loadp.LConn(1),cg.LConn(1),'LoadVoltage');
for k=1:2
    names={'Voltage','Bit'};
    add_block('simulink/Sinks/To Workspace',[mdl '/' names{k}], ...
        'VariableName',names{k},'SaveFormat','Timeseries','Position',[1200 100+100*k 1300 130+100*k]);
    signal(mdl,[mdl '/Readout'],k,[mdl '/' names{k}],1);
end
g=ports([mdl '/Ground']); v=ports([mdl '/Word Bias']); gate=ports([mdl '/Gate Bias']); control=ports([mdl '/Route Bias']);
s=ports([mdl '/WL Switch']); f=ports([mdl '/Selector']); r=ports([mdl '/ReRAM']);
c=ports([mdl '/Readout']); ref=ports([mdl '/Reference Divider']); park=ports([mdl '/Floating Reference']);
solver=ports([mdl '/Solver']);
join(mdl,g.LConn(1),v.RConn(2)); join(mdl,g.LConn(1),gate.RConn(2));
body_port=2;if switch_selector,body_port=1;end
join(mdl,g.LConn(1),f.RConn(body_port)); join(mdl,g.LConn(1),s.LConn(1));
join(mdl,g.LConn(1),control.RConn(2));
join(mdl,g.LConn(1),solver.RConn(1));
join(mdl,gate.LConn(1),f.LConn(1)); join(mdl,control.LConn(1),s.RConn(1));
join(mdl,v.LConn(1),s.RConn(2)); join(mdl,v.LConn(1),ref.LConn(1));
join(mdl,s.LConn(2),r.LConn(1)); join(mdl,r.RConn(1),ip.LConn(1));
if switch_selector
    join(mdl,ip.RConn(2),f.LConn(2));join(mdl,f.RConn(2),c.LConn(1));
else
    join(mdl,ip.RConn(2),f.RConn(1));join(mdl,f.RConn(3),c.LConn(1));
end
join(mdl,ref.RConn(1),c.LConn(2));
join(mdl,park.RConn(1),c.LConn(3)); join(mdl,park.RConn(1),s.RConn(3));
probe(mdl,'Word Probe',r.LConn(1),g.LConn(1),'AppliedWordVoltage');
probe(mdl,'Cell Probe',r.LConn(1),r.RConn(1),'CellVoltage');
probe(mdl,'Reference Probe',ref.RConn(1),g.LConn(1),'ReferenceVoltage');
probe(mdl,'Park Probe',park.RConn(1),g.LConn(1),'ParkVoltage');
stop_time=6e-6;
set_param(mdl,'Solver','ode23t','StopTime',num2str(stop_time),'MaxStep','1e-8', ...
    'RelTol','1e-5','AbsTol','1e-8','ReturnWorkspaceOutputs','on', ...
    'SimscapeLogType','none','SaveState','on','StateSaveName','xout', ...
    'SaveFormat','Dataset','MinStepSizeMsg','error');
fprintf('Actual ReRAM: DelayLength=%s, SampleTime=%s; Rmin=%s %s\n', ...
    get_param([mdl '/ReRAM/Delay'],'DelayLength'),get_param([mdl '/ReRAM/Delay'],'SampleTime'), ...
    get_param([mdl '/ReRAM/Variable Resistor'],'Rmin'),get_param([mdl '/ReRAM/Variable Resistor'],'Rmin_unit'));
save_system(mdl,fullfile(work,[mdl '.slx']));
cases={'LRS_selected',4.9,3.3,true,true; ...
    'HRS_selected',3.3,3.3,true,false; ...
    'LRS_column_disabled',4.9,3.3,false,false; ...
    'LRS_row_disabled',4.9,0,true,false};
results=struct([]);
for k=1:size(cases,1)
    fprintf('Checking %s...\n',cases{k,1});
    set_param([mdl '/ReRAM'],'L_init_nm',num2str(cases{k,2}));
    gate_drive=[0 0;1e-7 cases{k,3}; stop_time cases{k,3}];
    word_drive=[0 0;1e-7 .5; stop_time .5];
    high=-1; if cases{k,3}>0,high=5;end
    route_drive=[0 -1;1e-7 high;stop_time high];
    value='false'; if cases{k,4},value='true';end
    set_param([mdl '/BL Enable'],'Value',value);
    in=Simulink.SimulationInput(mdl);
    in=in.setVariable('gate_drive',gate_drive);
    in=in.setVariable('word_drive',word_drive);
    in=in.setVariable('route_drive',route_drive);
    in=in.setModelParameter('TimeOut',90);
    try
        out=sim(in);
        assert(out.tout(end)>=stop_time-1e-15,'Simulation did not complete: reached %.9g s.',out.tout(end));
    catch failure
        results(k).name=cases{k,1};results(k).L_init_nm=cases{k,2};
        results(k).status='simulation_failed';results(k).error=failure.message;
        fid=fopen(fullfile(work,'actual_reram_read_results.json'),'w');
        fwrite(fid,jsonencode(results,'PrettyPrint',true));fclose(fid);
        rethrow(failure);
    end
    voltage=out.get('Voltage'); bit=out.get('Bit');
    load_voltage=out.get('LoadVoltage'); word_voltage=out.get('AppliedWordVoltage');
    park_voltage=out.get('ParkVoltage');
    cell_voltage=out.get('CellVoltage');cell_current=out.get('CellCurrent');
    reference_voltage=out.get('ReferenceVoltage');
    states=out.get('xout'); filament=[];temperature=[];
    for j=1:states.numElements
        element=states.getElement(j);path=element.BlockPath.getBlock(element.BlockPath.getLength);
        if endsWith(path,'/Filament Integrator'),filament=element.Values;end
        if endsWith(path,'/Temperature Integrator'),temperature=element.Values;end
    end
    assert(~isempty(filament) && ~isempty(temperature),'Actual cell states were not recorded.');
    fprintf('Observed: output %.9g V, bit %d, WL %.9g V, load %.9g V, park %.9g V\n', ...
        voltage.Data(end),bit.Data(end),word_voltage.Data(end),load_voltage.Data(end),park_voltage.Data(end));
    assert(all(isfinite(voltage.Data(:))));
    assert(all(isfinite(cell_current.Data(:))) && all(isfinite(temperature.Data(:))));
    assert(max(abs(cell_voltage.Data(:)))<=.500001,'Cell exceeded the 0.5 V read bias.');
    assert(logical(bit.Data(end))==cases{k,5},'Unexpected bit in %s.',cases{k,1});
    if k==1,assert(voltage.Data(end)>0);end
    if k==2,assert(voltage.Data(end)<0);end
    if k==1,assert(load_voltage.Data(end)>.01);end
    if k==3,assert(abs(load_voltage.Data(end))<1e-3,'Disabled BL still loads the column.');end
    if cases{k,3}>0
        assert(word_voltage.Data(end)>.49,'Enabled WL is not driven.');
    else
        assert(abs(word_voltage.Data(end)-park_voltage.Data(end))<1e-5, ...
            'Disabled WL does not follow the floating park node.');
    end
    results(k).name=cases{k,1}; results(k).L_init_nm=cases{k,2};
    results(k).status='passed';
    results(k).gate_v=cases{k,3}; results(k).bl_enable=cases{k,4};
    results(k).sense_v=voltage.Data(end); results(k).bit=logical(bit.Data(end));
    results(k).applied_word_v=word_voltage.Data(end);results(k).load_v=load_voltage.Data(end);
    results(k).park_v=park_voltage.Data(end);
    results(k).word_bias_v=.5;results(k).duration_s=out.tout(end);
    results(k).input_filter_order=1;results(k).input_filter_tau_s=1e-6;
    results(k).command_step_time_s=1e-7;
    results(k).reference_v=reference_voltage.Data(end);
    results(k).cell_v=cell_voltage.Data(end);results(k).cell_i_a=cell_current.Data(end);
    results(k).cell_effective_r_ohm=cell_voltage.Data(end)/cell_current.Data(end);
    results(k).L_final_nm=filament.Data(end);results(k).L_change_nm=filament.Data(end)-filament.Data(1);
    results(k).L_max_excursion_nm=max(abs(filament.Data(:)-filament.Data(1)));
    results(k).T_final_k=temperature.Data(end);results(k).T_max_k=max(temperature.Data(:));
    results(k).bit_transitions=sum(diff(double(bit.Data(:)))~=0);
    results(k).max_abs_cell_v=max(abs(cell_voltage.Data(:)));
    save(fullfile(work,[cases{k,1} '_actual_read.mat']),'out');
    fprintf('Actual cell: V %.9g V, I %.9g A, L %.15g nm, T %.9g K\n', ...
        results(k).cell_v,results(k).cell_i_a,results(k).L_final_nm,results(k).T_final_k);
    fprintf('PASS: %.9g V, bit %d\n',voltage.Data(end),bit.Data(end));
    fid=fopen(fullfile(work,'actual_reram_read_results.json'),'w');
    fwrite(fid,jsonencode(results,'PrettyPrint',true));fclose(fid);
end
fprintf('PASS: actual ReRAM LRS/HRS, disabled column, and disabled row at 0.5 V WL.\n');
end
function p=ports(block)
p=get_param(block,'PortHandles');
end
function probe(sys,name,p,n,variable)
b=[sys '/' name];
add_block('fl_lib/Electrical/Electrical Sensors/Voltage Sensor',b,'Position',[1350 500 1390 540]);
vp=ports(b);join(sys,p,vp.LConn(1));join(sys,n,vp.RConn(2));
converter=[sys '/' name ' Converter'];
add_block('nesl_utility/PS-Simulink Converter',converter,'Unit','V','Position',[1450 500 1490 530]);
cp=ports(converter);join(sys,vp.RConn(1),cp.LConn(1));
output=[sys '/' name ' Output'];
add_block('simulink/Sinks/To Workspace',output,'VariableName',variable, ...
    'SaveFormat','Timeseries','Position',[1550 500 1640 530]);
signal(sys,converter,1,output,1);
end
function join(mdl,a,b)
add_line(mdl,a,b,'autorouting','on');
end
function signal(mdl,a,ai,b,bi)
p=ports(a);q=ports(b);add_line(mdl,p.Outport(ai),q.Inport(bi),'autorouting','on');
end
function close_all(names)
for k=1:numel(names),if bdIsLoaded(names{k}),close_system(names{k},0);end,end
end
