function build_sky130_inference_ready
%BUILD_SKY130_INFERENCE_READY Separate fast read-only plant; preserve source.
p=edf_cosim_paths;dst=fullfile(p.models,[p.model '.slx']);
assert(~bdIsLoaded(p.model),'Close the generated model before rebuilding.');
assert(~bdIsLoaded(p.source),'Close the source model before copying it.');
source_hash=sha256(fullfile(p.models,[p.source '.slx']));
load_system(fullfile(p.models,[p.source '.slx']));
cleanup=onCleanup(@() close_loaded({p.model,p.source}));
save_system(p.source,dst);
if ~bdIsLoaded(p.model),load_system(dst);end
set_param([p.model '/Reference Divider/Reference Resistance'],'R','240','R_unit','kOhm');
set_param([p.model '/Reference Divider/Reference Load'],'R','10','R_unit','kOhm');
% Match the SPICE read topology: an unselected word line is grounded rather
% than connected to the old shared floating park capacitor.
route=[p.model '/Word Line Routing'];delete_block([route '/Floating']);
add_block('fl_lib/Electrical/Electrical Elements/Electrical Reference', ...
    [route '/Unselected row ground'],'Position',[420 1000 450 1030]);
ground=get_param([route '/Unselected row ground'],'PortHandles');
off=get_param([route '/Row0 Switch'],'PortHandles');
add_line(route,ground.LConn(1),off.RConn(3),'autorouting','on');


for col=0:15
    ch=sprintf('%s/Column Readout/Column%d',p.model,col);
    % Keep physical BL routing, the 10 kohm load and 1 us control filtering.
    % Replace the old instrumentation comparator with a differential sensor
    % and a delayed Boolean decision. This is not a transistor op-amp model.
    for target={'Enabled Bit','Voltage','Bit'}
        ports=get_param([ch '/' target{1}],'PortHandles');
        wire=get_param(ports.Inport(1),'Line');if wire~=-1,delete_line(wire);end
    end
    for name={'Comparator','Output Sensor','To Simulink','Zero','Positive Output'}
        delete_block([ch '/' name{1}]);
    end
    add_block('fl_lib/Electrical/Electrical Sensors/Voltage Sensor', ...
        [ch '/BL minus REF'],'Position',[290 420 340 470]);
    sensor=get_param([ch '/BL minus REF'],'PortHandles');
    bl=get_param([ch '/BL'],'PortHandles');ref=get_param([ch '/Reference'],'PortHandles');
    add_line(ch,bl.RConn(1),sensor.LConn(1),'autorouting','on');
    add_line(ch,ref.RConn(1),sensor.RConn(2),'autorouting','on');
    add_block('nesl_utility/PS-Simulink Converter',[ch '/Differential volts'], ...
        'Unit','V','Position',[390 430 440 460]);
    converter=get_param([ch '/Differential volts'],'PortHandles');
    add_line(ch,sensor.RConn(1),converter.LConn(1),'autorouting','on');
    add_block('simulink/Sources/Constant',[ch '/Decision zero'],'Value','0','Position',[400 530 430 550]);
    add_block('simulink/Logic and Bit Operations/Relational Operator',[ch '/BL above REF'], ...
        'Operator','>','ZeroCross','off','Position',[490 450 530 480]);
    add_line(ch,'Differential volts/1','BL above REF/1','autorouting','on');
    add_line(ch,'Decision zero/1','BL above REF/2','autorouting','on');
    add_block('simulink/Signal Attributes/Data Type Conversion',[ch '/Decision double'], ...
        'OutDataTypeStr','double','Position',[560 440 620 470]);
    % Include enable qualification before propagation, so the readout has no
    % artificial instantaneous control -> HDL -> control feedback path.
    add_line(ch,'BL above REF/1','Enabled Bit/1','autorouting','on');
    add_line(ch,'Enabled Bit/1','Decision double/1','autorouting','on');
    add_block('simulink/Continuous/Transport Delay',[ch '/Comparator allowance'], ...
        'DelayTime','1e-6','InitialOutput','0','Position',[650 440 710 470]);
    add_line(ch,'Decision double/1','Comparator allowance/1','autorouting','on');
    add_block('simulink/Sources/Constant',[ch '/Decision half'],'Value','0.5','Position',[650 560 690 580]);
    add_block('simulink/Logic and Bit Operations/Relational Operator',[ch '/Delayed decision'], ...
        'Operator','>','ZeroCross','off','Position',[750 480 800 510]);
    add_line(ch,'Comparator allowance/1','Delayed decision/1','autorouting','on');
    add_line(ch,'Decision half/1','Delayed decision/2','autorouting','on');
    add_line(ch,'Delayed decision/1','Bit/1','autorouting','on');
    add_block('simulink/Math Operations/Gain',[ch '/Logic rail'], ...
        'Gain','3.3','OutDataTypeStr','double','ParamDataTypeStr','double','Position',[840 420 900 450]);
    add_line(ch,'Delayed decision/1','Logic rail/1','autorouting','on');
    add_line(ch,'Logic rail/1','Voltage/1','autorouting','on');
end
set_param(p.model,'Description',sprintf(['READ-ONLY RTL COSIMULATION PLANT.\n' ...
    'Derived from %s; 128 dynamic NV_Memristor_SKY cells and electrical switches retained.\n' ...
    '240k/10k shared reference; nominal delayed BL>REF readout; 1 us decision allowance.\n' ...
    'The allowance exceeds the tested 0.820 us whole-array raw-decision delay,\n' ...
    'but is an explicit behavioural guard, not a fitted SKY130 op-amp waveform.\n' ...
    'Use steady 0.5 V read bias and break-before-make row control.\n' ...
    'No transistor-level energy, offset, mismatch or tapeout claims.'],p.source));
set_param(p.model,'ZoomFactor','FitSystem');save_system(p.model,dst);
close_system(p.model,0);
[status,message]=system(['python3 ' shellquote(fullfile(p.here,'clean_slx_wire_drawings.py')) ' ' shellquote(dst)]);
assert(status==0,'Wire drawing cleanup failed: %s',message);fprintf('%s',message);
assert(strcmp(source_hash,sha256(fullfile(p.models,[p.source '.slx']))),'Source model changed.');
fprintf('Saved %s; source SHA256 %s unchanged.\n',dst,source_hash);
end
function close_loaded(names)
for k=1:numel(names),if bdIsLoaded(names{k}),close_system(names{k},0);end,end
end
function out=sha256(path)
quoted=shellquote(path);
[status,message]=system(['sha256sum -- ' quoted]);
assert(status==0,'Cannot hash source: %s',message);
out=lower(regexp(message,'^[0-9a-fA-F]{64}','match','once'));
assert(~isempty(out),'Invalid SHA256 output.');
end
function out=shellquote(path)
q=char(39);out=[q strrep(path,q,[q char(34) q char(34) q]) q];
end
