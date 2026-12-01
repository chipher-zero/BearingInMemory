function build_sky130_switch_driver_ready
%BUILD_SKY130_SWITCH_DRIVER_READY Replace selectors only in a separate copy.
here=fileparts(mfilename('fullpath'));addpath(here);
work=fullfile(fileparts(fileparts(here)),'build','sky130_driver_switches');
Simulink.fileGenControl('set','CacheFolder',fullfile(work,'cache'), ...
    'CodeGenFolder',fullfile(work,'codegen'),'createDir',true);
original='SKY130_1T1R_DriverReady';mdl='SKY130_1S1R_DriverReady';
assert(~bdIsLoaded(original)&&~bdIsLoaded(mdl),'Close the source and destination models.');
assert(~isfile(fullfile(here,[mdl '.slx'])),'Switch variant already exists; refusing to overwrite.');
load_system(fullfile(here,[original '.slx']));
save_system(original,fullfile(here,[mdl '.slx']));
if ~bdIsLoaded(mdl),load_system(fullfile(here,[mdl '.slx']));end
if bdIsLoaded(original),close_system(original,0);end
cleanup=onCleanup(@() close_system(mdl,0));
a=[mdl '/Array'];
mem=ordered(a,'^NV_Memristor_SKY[0-9]*$');
fet=ordered(a,'^N-Channel MOSFET[0-9]*$');
gnd=ordered(a,'^Electrical Reference[0-9]*$');
assert(numel(mem)==128&&numel(fet)==128&&numel(gnd)==128);
positions=cellfun(@(b)get_param(b,'Position'),fet,'UniformOutput',false);
lines=find_system(a,'FindAll','on','SearchDepth',1,'Type','line');delete_line(lines);
for k=1:128,delete_block(fet{k});end
switches=cell(128,1);
for k=1:128
    switches{k}=sprintf('%s/Selector Switch%d',a,k-1);
    add_block('ee_lib/Switches & Breakers/SPST Switch',switches{k},'Position',positions{k});
    set_param(switches{k},'ComponentPath','ee.switches.spst_elec', ...
        'SourceFile','ee.switches.spst_elec');
    set_param(switches{k},'R_closed','0.01','R_closed_unit','Ohm','G_open','1e-8','G_open_unit','S', ...
        'Threshold','0.5','Threshold_unit','V','Width','0','model_dynamics','0');
    cfg=jsondecode(get_param(switches{k},'InternalSimscapePortConfiguration'));
    assert(isequal({cfg.Left.id},{'vTp','p'})&&isequal({cfg.Right.id},{'vTn','n'}), ...
        'Unexpected SPST electrical port order: %s',jsonencode(cfg));
    s=ports(switches{k});m=ports(mem{k});g=ports(gnd{k});
    row=floor((k-1)/16);col=mod(k-1,16);
    wl=ports(sprintf('%s/WL%d',a,row));sl=ports(sprintf('%s/SL%d',a,row));
    bl=ports(sprintf('%s/BL%d',a,col));
    join(a,wl.RConn(1),m.LConn(1));
    join(a,m.RConn(1),s.LConn(2));
    join(a,sl.RConn(1),s.LConn(1));
    join(a,g.LConn(1),s.RConn(1));
    join(a,s.RConn(2),bl.RConn(1));
end
solver=ports([a '/Array Solver']);g=ports(gnd{1});join(a,solver.RConn(1),g.LConn(1));
description=get_param(mdl,'Description');
set_param(mdl,'Description',sprintf(['SWITCH-SELECTOR SIMULATION VARIANT.\n' ...
    '128 actual ReRAM models retained. Only selectors replaced by electrical SPST switches.\n' ...
    'Ron=0.01 ohm; Goff=1e-8 S; threshold=0.5 V; existing 0/3.3 V SL drivers.\n' ...
    'Shared WL/reference and first-order 1 us external input filters retained.\n%s'],description));
save_system(mdl);
initialise_sky130_localisation_array;
fprintf('PASS: saved %s with 128 actual ReRAM cells and 128 electrical SPST selectors.\n',mdl);
end
function blocks=ordered(sys,pattern)
blocks=find_system(sys,'SearchDepth',1,'RegExp','on','Name',pattern);
xy=zeros(numel(blocks),2);
for k=1:numel(blocks),p=get_param(blocks{k},'Position');xy(k,:)=[mean(p([2 4])) mean(p([1 3]))];end
[~,order]=sortrows(xy,[1 2]);blocks=blocks(order);
end
function p=ports(b)
p=get_param(b,'PortHandles');
end
function join(sys,p,q)
add_line(sys,p,q,'autorouting','on');
end
