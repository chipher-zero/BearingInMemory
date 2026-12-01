function build_sky130_driver_ready
%BUILD_SKY130_DRIVER_READY Adapt the existing digital CBRAM architecture.
% The sibling model is loaded and copied from, never modified or saved.
here = fileparts(mfilename('fullpath'));
root=fileparts(fileparts(here));
work = fullfile(root, 'build', 'sky130_driver_ready');
if ~isfolder(work), mkdir(work); end
addpath(here);
Simulink.fileGenControl('set', 'CacheFolder', fullfile(work, 'cache'), ...
    'CodeGenFolder', fullfile(work, 'codegen'), 'createDir', true);
reference = fullfile(fileparts(root), 'CBRAM_Crossbar', ...
    'CBRAM_Crossbar_Digital_DriverReady.slx');
ref = 'CBRAM_Crossbar_Digital_DriverReady';
array = 'SKY130_1T1R_Array';
mdl = 'SKY130_1T1R_DriverReady';
for name = {ref, array, mdl}
    assert(~bdIsLoaded(name{1}), 'Close %s before building its saved-file adaptation.', name{1});
end
file = fullfile(here, [mdl '.slx']);
assert(~isfile(file), 'Output already exists; refusing to overwrite it.');
cleanup = onCleanup(@() close_models({mdl, array, ref}));
load_system(reference);
load_system(fullfile(here, [array '.slx']));
new_system(mdl);
cfg = copy(getActiveConfigSet(array));
cfg.Name = 'ArrayConfiguration';
attachConfigSet(mdl, cfg);
setActiveConfigSet(mdl, cfg.Name);

a = [mdl '/Array'];
empty_subsystem(a, [950 200 1600 1350]);
Simulink.BlockDiagram.copyContentsToSubsystem(array, a);
ap = get_param(a, 'PortHandles');
assert(numel(ap.LConn)==16 && numel(ap.RConn)==16);
fprintf('Copied the current 128-cell array without changing its source.\n');

% Public driver interface: the common WL drive is in volts, SL/BL are logical.
add_block('simulink/Sources/In1', [mdl '/WL'], 'Port', '1', ...
    'PortDimensions', '1', 'OutDataTypeStr', 'double', 'Position', [40 65 70 85]);
add_block('simulink/Sources/In1', [mdl '/SL'], 'Port', '2', ...
    'PortDimensions', '8', 'OutDataTypeStr', 'boolean', 'Position', [40 925 70 945]);
add_block('simulink/Sources/In1', [mdl '/BL'], 'Port', '3', ...
    'PortDimensions', '16', 'OutDataTypeStr', 'boolean', 'Position', [1770 75 1800 95]);
set_param([mdl '/WL'], 'Description', 'Common word-line drive in volts. SL switches route it to selected row top electrodes.');
set_param([mdl '/SL'], 'Description', '8 logical row selects: aL,N1,N2,N3,N6,N5,N4,aR. High drives selector gates to 3.3 V and connects that row WL.');
set_param([mdl '/BL'], 'Description', '16 logical column enables. High connects the column to its 10 kohm sense load; low parks it on Floating Reference.');

bias = [mdl '/Word Line Bias Driver'];
empty_subsystem(bias, [280 40 490 120]);
add_block('simulink/Sources/In1', [bias '/WL volts'], 'Position', [20 40 50 60]);
bp = pin(bias, 'Bias', 1, 'Right', [400 100]);
gp = ground(bias, 'Ground', [240 240]);
vp = voltage_driver(bias, 'WL', 1, [140 100]);
signal(bias, [bias '/WL volts'], 1, [bias '/WL Input'], 1);
join(bias, vp, bp); join(bias, driver_negative(bias, 'WL'), gp);
signal(mdl, [mdl '/WL'], 1, bias, 1);

sl = [mdl '/SL Drivers'];
empty_subsystem(sl, [300 820 520 1260]);
add_block('simulink/Sources/In1', [sl '/SL'], 'PortDimensions', '8', ...
    'OutDataTypeStr', 'boolean', 'Position', [20 30 50 50]);
add_block('simulink/Signal Attributes/Data Type Conversion', [sl '/To Double'], ...
    'OutDataTypeStr', 'double', 'Position', [90 25 150 55]);
add_block('simulink/Math Operations/Gain', [sl '/SKY130 Gate High'], ...
    'Gain', '3.3', 'Position', [190 25 250 55]);
add_block('simulink/Signal Routing/Demux', [sl '/Rows'], 'Outputs', '8', ...
    'Position', [300 40 305 800]);
signal(sl, [sl '/SL'], 1, [sl '/To Double'], 1);
signal(sl, [sl '/To Double'], 1, [sl '/SKY130 Gate High'], 1);
signal(sl, [sl '/SKY130 Gate High'], 1, [sl '/Rows'], 1);
gp = ground(sl, 'Ground', [560 950]);
for r=0:7
    y=100+r*110;
    name=sprintf('SL%d',r);
    p=pin(sl, name, r+1, 'Right', [740 y]);
    v=voltage_driver(sl, name, 1, [410 y]);
    signal(sl, [sl '/Rows'], r+1, [sl '/' name ' Input'], 1);
    join(sl, v, p); join(sl, driver_negative(sl, name), gp);
end
signal(mdl, [mdl '/SL'], 1, sl, 1);
normalize_ports(sl);

route = [mdl '/Word Line Routing'];
empty_subsystem(route, [650 200 840 690]);
b=pin(route, 'Bias', 1, 'Left', [30 30]);
f=pin(route, 'Floating', 2, 'Left', [30 950]);
g=ground(route, 'Ground', [530 960]);
add_block('simulink/Sources/In1',[route '/SL'],'PortDimensions','8', ...
    'OutDataTypeStr','boolean','Position',[20 1000 50 1020]);
add_block('simulink/Signal Attributes/Data Type Conversion',[route '/To Double'], ...
    'OutDataTypeStr','double','Position',[90 1000 150 1030]);
add_block([ref '/SL On Level'],[route '/Switch On Level'],'Position',[190 1000 250 1030]);
add_block([ref '/SL Off Level'],[route '/Switch Off Level'],'Position',[290 1000 350 1030]);
add_block('simulink/Signal Routing/Demux',[route '/Rows'],'Outputs','8','Position',[180 100 185 850]);
signal(route,[route '/SL'],1,[route '/To Double'],1);
signal(route,[route '/To Double'],1,[route '/Switch On Level'],1);
signal(route,[route '/Switch On Level'],1,[route '/Switch Off Level'],1);
signal(route,[route '/Switch Off Level'],1,[route '/Rows'],1);
for r=0:7
    y=130+r*100;
    w=pin(route, sprintf('WL%d',r), r+3, 'Right', [750 y]);
    name=sprintf('Control%d',r);
    c=voltage_driver(route,name,1,[200 y+35]);
    signal(route,[route '/Rows'],r+1,[route '/' name ' Input'],1);
    join(route,driver_negative(route,name),g);
    s=[route sprintf('/Row%d Switch',r)];
    add_block([ref '/SPDT Switch40'], s, 'Orientation', 'right', ...
        'Position', [330 y-35 420 y+35]);
    p=get_param(s,'PortHandles');
    join(route,c,p.RConn(1)); join(route,g,p.LConn(1));
    join(route,w,p.LConn(2)); join(route,b,p.RConn(2)); join(route,f,p.RConn(3));
end
normalize_ports(route);
rp=get_param(route,'PortHandles'); sp=get_param(sl,'PortHandles');
assert(numel(rp.LConn)==2 && numel(rp.RConn)==8, 'Unexpected word-line interface port layout.');
signal(mdl,[mdl '/SL'],1,route,1);
bp=get_param(bias,'PortHandles');
join(mdl,bp.RConn(1),rp.LConn(1));
for r=1:8
    join(mdl,sp.RConn(r),ap.LConn(r+8));
    join(mdl,rp.RConn(r),ap.LConn(r));
end

% The common park capacitor and reference divider are copied from the model.
park=[mdl '/Floating Reference'];
empty_subsystem(park,[620 1450 820 1550]);
p=pin(park,'Park',1,'Right',[350 80]);
add_block([ref '/Capacitor'],[park '/Capacitor'],'Position',[180 100 220 140]);
cp=get_param([park '/Capacitor'],'PortHandles');
g=ground(park,'Ground',[220 220]);
join(park,p,cp.LConn(1)); join(park,cp.RConn(1),g);
pp=get_param(park,'PortHandles'); join(mdl,pp.RConn(1),rp.LConn(2));

reference_branch=[mdl '/Reference Divider'];
empty_subsystem(reference_branch,[1080 1470 1330 1600]);
p=pin(reference_branch,'Bias',1,'Left',[20 90]);
q=pin(reference_branch,'Reference',2,'Right',[600 90]);
add_block([ref '/Resistor9'],[reference_branch '/Reference Resistance'], ...
    'Orientation','right','Position',[160 70 230 110]);
add_block([ref '/Resistor8'],[reference_branch '/Reference Load'], ...
    'Orientation','down','Position',[370 140 410 200]);
rr=get_param([reference_branch '/Reference Resistance'],'PortHandles');
rl=get_param([reference_branch '/Reference Load'],'PortHandles');
g=ground(reference_branch,'Ground',[420 280]);
join(reference_branch,p,rr.LConn(1)); join(reference_branch,rr.RConn(1),q);
join(reference_branch,q,rl.LConn(1)); join(reference_branch,rl.RConn(1),g);
rf=get_param(reference_branch,'PortHandles'); join(mdl,bp.RConn(1),rf.LConn(1));

readout=[mdl '/Column Readout'];
empty_subsystem(readout,[1850 200 2450 1350]);
add_block('simulink/Sources/In1',[readout '/BL'],'PortDimensions','16', ...
    'OutDataTypeStr','boolean','Position',[30 20 60 40]);
add_block('simulink/Signal Routing/Demux',[readout '/Columns'],'Outputs','16', ...
    'Position',[130 80 135 3100]);
signal(readout,[readout '/BL'],1,[readout '/Columns'],1);
refp=pin(readout,'Reference',17,'Left',[30 3220]);
floatp=pin(readout,'Floating',18,'Left',[30 3320]);
add_block('simulink/Signal Routing/Mux',[readout '/Voltages'],'Inputs','16','Position',[1050 80 1055 3100]);
add_block('simulink/Signal Routing/Mux',[readout '/Bits'],'Inputs','16','Position',[1150 80 1155 3100]);
for c=0:15
    y=120+c*190;
    p=pin(readout,sprintf('BL%d',c),c+1,'Left',[30 y]);
    ch=[readout sprintf('/Column%d',c)];
    make_channel(ch,ref,c,[400 y-60 850 y+90]);
    chp=get_param(ch,'PortHandles');
    join(readout,p,chp.LConn(1)); join(readout,refp,chp.LConn(2));
    join(readout,floatp,chp.LConn(3));
    signal(readout,[readout '/Columns'],c+1,ch,1);
    signal(readout,ch,1,[readout '/Voltages'],c+1);
    signal(readout,ch,2,[readout '/Bits'],c+1);
end
normalize_ports(readout);
add_block('simulink/Sinks/Out1',[readout '/SenseVoltage'],'Port','1','Position',[1230 110 1260 130]);
add_block('simulink/Sinks/Out1',[readout '/ReadBits'],'Port','2','Position',[1230 300 1260 320]);
signal(readout,[readout '/Voltages'],1,[readout '/SenseVoltage'],1);
signal(readout,[readout '/Bits'],1,[readout '/ReadBits'],1);
rd=get_param(readout,'PortHandles');
for c=1:16, join(mdl,ap.RConn(c),rd.LConn(c)); end
join(mdl,rf.RConn(1),rd.LConn(17)); join(mdl,pp.RConn(1),rd.LConn(18));
signal(mdl,[mdl '/BL'],1,readout,1);

for k=1:4
    names={'SenseVoltage','ReadBits','Exc','Inh'};
    add_block('simulink/Sinks/Out1',[mdl '/' names{k}],'Port',num2str(k), ...
        'Position',[2910 200+k*200 2940 220+k*200]);
end
signal(mdl,readout,1,[mdl '/SenseVoltage'],1);
signal(mdl,readout,2,[mdl '/ReadBits'],1);
add_block('simulink/Signal Routing/Demux',[mdl '/Split Bits'],'Outputs','16','Position',[2590 650 2595 1290]);
add_block('simulink/Signal Routing/Mux',[mdl '/Exc Bits'],'Inputs','8','Position',[2760 660 2765 960]);
add_block('simulink/Signal Routing/Mux',[mdl '/Inh Bits'],'Inputs','8','Position',[2830 1000 2835 1300]);
signal(mdl,readout,2,[mdl '/Split Bits'],1);
for k=1:8
    signal(mdl,[mdl '/Split Bits'],2*k-1,[mdl '/Exc Bits'],k);
    signal(mdl,[mdl '/Split Bits'],2*k,[mdl '/Inh Bits'],k);
end
signal(mdl,[mdl '/Exc Bits'],1,[mdl '/Exc'],1);
signal(mdl,[mdl '/Inh Bits'],1,[mdl '/Inh'],1);
set_param(mdl,'Description',sprintf(['Digital driver-ready SKY130 8x16 array.\n' ...
    'WL scalar volts; SL[8] logical row selects; BL[16] logical column enables.\n' ...
    'Reference: CBRAM_Crossbar_Digital_DriverReady. Cell topology: row WL top, row SL gate, column BL source.\n' ...
    'Reference divider and per-column comparator copied, not newly calibrated.\n' ...
    'Gate high 3.3 V follows the local SKY130 single-cell model. Driver inputs use first-order filtering, tau=1 us.\n' ...
    'Outputs are continuous sense data, not a settling-valid indication.']));
note=Simulink.Annotation(mdl,sprintf(['SKY130 8 x 16 -- digital DriverReady\n' ...
    'WL: common voltage supplied by driver; SL[8]: row enable; BL[16]: sense/load enable\n' ...
    'Rows aL,N1,N2,N3,N6,N5,N4,aR; column pairs OL,N1,N2,N3,N6,N5,N4,OR (E,I)\n' ...
    'Reference divider 1 Mohm / 10 kohm; copied comparator front end. Timing/margins require qualification.']));
note.Position=[900 -70 2400 60]; note.Interpreter='off';
set_param(mdl,'ZoomFactor','FitSystem');
save_system(mdl,file);
fprintf('Saved %s\n',file);
end

function make_channel(ch,ref,col,pos)
empty_subsystem(ch,pos);
bl=pin(ch,'BL',1,'Left',[20 170]);
rf=pin(ch,'Reference',2,'Left',[20 450]);
fp=pin(ch,'Floating',3,'Left',[20 670]);
add_block('simulink/Sources/In1',[ch '/Enable'],'OutDataTypeStr','boolean','Position',[20 20 50 40]);
add_block('simulink/Signal Attributes/Data Type Conversion',[ch '/To Double'],'OutDataTypeStr','double','Position',[80 15 140 45]);
add_block([ref '/BL On Level'],[ch '/Control High'],'Position',[180 15 240 45]);
add_block([ref '/BL Off Level'],[ch '/Control Off'],'Position',[260 15 310 45]);
signal(ch,[ch '/Enable'],1,[ch '/To Double'],1);
signal(ch,[ch '/To Double'],1,[ch '/Control High'],1);
v=voltage_driver(ch,'Control',1,[320 40]);
signal(ch,[ch '/Control High'],1,[ch '/Control Off'],1);
signal(ch,[ch '/Control Off'],1,[ch '/Control Input'],1);
g=ground(ch,'Ground',[570 730]);
join(ch,driver_negative(ch,'Control'),g);
sw=[ch '/BL Switch'];
add_block([ref '/SPDT Switch32'],sw,'Orientation','right','Position',[270 150 360 220]);
s=get_param(sw,'PortHandles');
join(ch,v,s.RConn(1));join(ch,g,s.LConn(1));join(ch,bl,s.LConn(2));join(ch,fp,s.RConn(3));
add_block([ref '/Resistor1'],[ch '/Sense Load'],'Orientation','down','Position',[420 220 460 280]);
r=get_param([ch '/Sense Load'],'PortHandles');join(ch,s.RConn(2),r.LConn(1));join(ch,r.RConn(1),g);
suffix=''; if mod(col,8)>0, suffix=num2str(mod(col,8)); end
amp=[ch '/Comparator'];
add_block([ref '/Subsystem' suffix],amp,'Orientation','right','Position',[280 420 500 580]);
% Preserve the original eight channel seeds; give the extra eight distinct seeds.
if col>=8
    amps=find_system(amp,'SearchDepth',1,'MaskType','Finite-Gain Op-Amp');
    if isempty(amps), amps=find_system(amp,'SearchDepth',1,'RegExp','on','Name','^Finite-Gain Op-Amp[0-9]*$'); end
    for k=1:numel(amps)
        for field={'user_seed_v','user_seed_ip','user_seed_in'}
            set_param(amps{k},field{1},num2str(str2double(get_param(amps{k},field{1}))+1000000));
        end
    end
end
p=get_param(amp,'PortHandles');join(ch,rf,p.LConn(1));join(ch,bl,p.LConn(2));
add_block('fl_lib/Electrical/Electrical Sensors/Voltage Sensor',[ch '/Output Sensor'],'Position',[600 440 640 480]);
pvs=get_param([ch '/Output Sensor'],'PortHandles');join(ch,p.RConn(1),pvs.LConn(1));join(ch,pvs.RConn(2),g);
add_block('nesl_utility/PS-Simulink Converter',[ch '/To Simulink'],'Unit','V','Position',[690 450 730 480]);
pc=get_param([ch '/To Simulink'],'PortHandles');join(ch,pvs.RConn(1),pc.LConn(1));
add_block('simulink/Sources/Constant',[ch '/Zero'],'Value','0','Position',[700 600 730 630]);
add_block('simulink/Logic and Bit Operations/Relational Operator',[ch '/Positive Output'],'Operator','>','Position',[790 510 840 550]);
add_block('simulink/Logic and Bit Operations/Logical Operator',[ch '/Enabled Bit'],'Operator','AND','Inputs','2','Position',[890 510 940 550]);
signal(ch,[ch '/To Simulink'],1,[ch '/Positive Output'],1);
signal(ch,[ch '/Zero'],1,[ch '/Positive Output'],2);
signal(ch,[ch '/Positive Output'],1,[ch '/Enabled Bit'],1);
signal(ch,[ch '/Enable'],1,[ch '/Enabled Bit'],2);
add_block('simulink/Sinks/Out1',[ch '/Voltage'],'Port','1','Position',[1000 450 1030 470]);
add_block('simulink/Sinks/Out1',[ch '/Bit'],'Port','2','Position',[1000 530 1030 550]);
signal(ch,[ch '/To Simulink'],1,[ch '/Voltage'],1);
signal(ch,[ch '/Enabled Bit'],1,[ch '/Bit'],1);
end

function empty_subsystem(path,pos)
add_block('simulink/Ports & Subsystems/Subsystem',path,'Position',pos);
Simulink.SubSystem.deleteContents(path);
end
function h=pin(sys,name,number,side,pos)
b=[sys '/' name];
add_block('nesl_utility/Connection Port',b,'Port',num2str(number),'Side',side, ...
    'Tag',sprintf('EDF_PORT_%d_%s',number,side),'Position',[pos pos+[30 14]]);
p=get_param(b,'PortHandles');h=[p.LConn p.RConn];assert(isscalar(h));
end
function normalize_ports(sys)
blocks=find_system(sys,'SearchDepth',1,'BlockType','PMIOPort');
numbers=zeros(numel(blocks),1); sides=cell(size(blocks));
for k=1:numel(blocks)
    tag=get_param(blocks{k},'Tag');
    token=regexp(tag,'^EDF_PORT_(\d+)_(Left|Right)$','tokens','once');
    assert(~isempty(token)); numbers(k)=str2double(token{1});sides{k}=token{2};
end
[~,order]=sort(numbers);
for k=order'
    set_param(blocks{k},'Port',num2str(numbers(k)),'Side',sides{k});
end
end
function h=ground(sys,name,pos)
b=[sys '/' name];add_block('fl_lib/Electrical/Electrical Elements/Electrical Reference',b,'Position',[pos pos+[25 25]]);
p=get_param(b,'PortHandles');h=p.LConn(1);
end
function v=voltage_driver(sys,name,~,pos)
input=[sys '/' name ' Input'];source=[sys '/' name ' Source'];
add_block('nesl_utility/Simulink-PS Converter',input,'Unit','V', ...
    'FilteringAndDerivatives','filter','SimscapeFilterOrder','1', ...
    'InputFilterTimeConstant','1e-6','Position',[pos pos+[40 25]]);
add_block('fl_lib/Electrical/Electrical Sources/Controlled Voltage Source',source,'Position',[pos+[80 0] pos+[120 45]]);
p=get_param(input,'PortHandles');q=get_param(source,'PortHandles');join(sys,p.RConn(1),q.RConn(1));v=q.LConn(1);
end
function n=driver_negative(sys,name)
p=get_param([sys '/' name ' Source'],'PortHandles');n=p.RConn(2);
end
function join(sys,p,q)
add_line(sys,p,q,'autorouting','on');
end
function signal(sys,a,ai,b,bi)
p=get_param(a,'PortHandles');q=get_param(b,'PortHandles');add_line(sys,p.Outport(ai),q.Inport(bi),'autorouting','on');
end
function close_models(names)
for k=1:numel(names)
    if bdIsLoaded(names{k}),close_system(names{k},0);end
end
end
