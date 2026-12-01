function check_sky130_analogue_mux_routing
%CHECK_SKY130_ANALOGUE_MUX_ROUTING Check DC operating points of both mux states.
% Uses copied transistor circuits and resistive loads; no ReRAM read claim.
here=fileparts(mfilename('fullpath')); addpath(here);
work=fullfile(fileparts(fileparts(here)),'build','sky130_analogue_muxes');
Simulink.fileGenControl('set','CacheFolder',fullfile(work,'routing_cache'), ...
    'CodeGenFolder',fullfile(work,'routing_codegen'),'createDir',true);
source='SKY130_8x16_AnalogueMuxes'; mdl='sky130_analogue_mux_routing';
assert(~bdIsLoaded(source) && ~bdIsLoaded(mdl),'Close source and harness before checking.');
cleanup=onCleanup(@() close_all({mdl,source}));
load_system(fullfile(here,[source '.slx'])); new_system(mdl);
g=add_block('fl_lib/Electrical/Electrical Elements/Electrical Reference',[mdl '/Ground']);
p=get_param(g,'PortHandles'); g=p.LConn(1);
s=add_block('nesl_utility/Solver Configuration',[mdl '/Solver']);
set_param(s,'DoDC','on');
p=get_param(s,'PortHandles'); join(mdl,p.RConn(1),g);
row=[mdl '/Row Mux']; col=[mdl '/Column Mux'];
add_block([source '/Word Line Routing/Row0 Analogue Mux'],row,'Position',[350 100 450 200]);
add_block([source '/Column Readout/Column0/BL Analogue Mux'],col,'Position',[350 450 450 550]);
r=get_param(row,'PortHandles'); c=get_param(col,'PortHandles');
bias(mdl,'Row IN0',.5,r.LConn(1),g);
bias(mdl,'Row IN1',.1,r.LConn(2),g);
bias(mdl,'Row Control',0,r.RConn(2),g);
load_resistor(mdl,'Row Load',1e6,r.RConn(1),g);
probe(mdl,'RowOut',r.RConn(1),g);
% Drive the common port to prove operation in the demultiplexer direction.
bias(mdl,'Column Common',.5,c.RConn(1),g);
bias(mdl,'Column Control',0,c.RConn(2),g);
load_resistor(mdl,'Sense Load',1e4,c.LConn(1),g);
load_resistor(mdl,'Park Load',1e4,c.LConn(2),g);
probe(mdl,'ColumnIN0',c.LConn(1),g);
probe(mdl,'ColumnIN1',c.LConn(2),g);
set_param(mdl,'Solver','ode23t','StopTime','0','MaxStep','1e-9', ...
    'RelTol','1e-6','AbsTol','1e-9','ReturnWorkspaceOutputs','on', ...
    'SimscapeLogType','none','MinStepSizeMsg','error');
save_system(mdl,fullfile(work,[mdl '.slx']));
results=struct([]); k=0;
write_results(work,results);
for row_high=[false true]
    for col_high=[false true]
        k=k+1;
        set_param([mdl '/Row Control'],'v0',num2str(3.3*row_high));
        set_param([mdl '/Column Control'],'v0',num2str(3.3*col_high));
        in=Simulink.SimulationInput(mdl); in=in.setModelParameter('TimeOut',60);
        results(k).row_control_V=3.3*row_high;
        results(k).column_control_V=3.3*col_high;
        results(k).analysis='DC operating point: DoDC=on, StopTime=0';
        results(k).transient_qualified=false;
        try
            lastwarn(''); out=sim(in); [warning_message,warning_id]=lastwarn;
        catch failure
            results(k).passed=false; results(k).error=failure.message;
            write_results(work,results); rethrow(failure);
        end
        assert(~isempty(out.tout) && out.tout(end)==0,'No DC operating point recorded.');
        rv=out.get('RowOut'); v0=out.get('ColumnIN0'); v1=out.get('ColumnIN1');
        got=[rv.Data(end),v0.Data(end),v1.Data(end)];
        expected=[.1+.4*row_high,.5*col_high,.5*(~col_high)];
        results(k).row_output_V=got(1);
        results(k).column_IN0_V=got(2); results(k).column_IN1_V=got(3);
        results(k).max_error_V=max(abs(got-expected));
        selected=got(3-double(col_high)); unselected=got(2+double(col_high));
        results(k).column_selected_V=selected;
        results(k).column_unselected_V=unselected;
        results(k).column_effective_path_ohm=1e4*(.5/selected-1);
        results(k).warning=warning_message; results(k).warning_id=warning_id;
        % Check correct routing with finite conduction loss, not ideality.
        % Row has a light 1 Mohm load; column has a 10 kohm load.
        results(k).passed=all(isfinite(got)) && abs(got(1)-expected(1))<.001 ...
            && selected>.45 && selected<=.500001 && abs(unselected)<.001;
        write_results(work,results);
        fprintf('Row control %.1f, column control %.1f: outputs %.7g / %.7g / %.7g V\n', ...
            3.3*row_high,3.3*col_high,got);
    end
end
assert(all([results.passed]),'Mux routing failed; see mux_routing_results.json.');
fprintf('PASS: both transistor muxes select IN0 at 3.3 V and IN1 at 0 V; column demux direction verified.\n');
end
function bias(sys,name,value,node,g)
path=[sys '/' name];
add_block('fl_lib/Electrical/Electrical Sources/DC Voltage Source',path,'v0',num2str(value));
p=get_param(path,'PortHandles'); join(sys,p.LConn(1),node); join(sys,p.RConn(1),g);
end
function load_resistor(sys,name,value,node,g)
path=[sys '/' name];
add_block('fl_lib/Electrical/Electrical Elements/Resistor',path,'R',num2str(value));
p=get_param(path,'PortHandles'); join(sys,p.LConn(1),node); join(sys,p.RConn(1),g);
end
function probe(sys,name,node,g)
sensor=[sys '/' name ' Sensor']; converter=[sys '/' name ' Converter']; sink=[sys '/' name ' Output'];
add_block('fl_lib/Electrical/Electrical Sensors/Voltage Sensor',sensor);
add_block('nesl_utility/PS-Simulink Converter',converter,'Unit','V');
add_block('simulink/Sinks/To Workspace',sink,'VariableName',name,'SaveFormat','Timeseries');
p=get_param(sensor,'PortHandles'); c=get_param(converter,'PortHandles');
join(sys,p.LConn(1),node); join(sys,p.RConn(2),g); join(sys,p.RConn(1),c.LConn(1));
c=get_param(converter,'PortHandles'); o=get_param(sink,'PortHandles');
add_line(sys,c.Outport(1),o.Inport(1),'autorouting','on');
end
function join(sys,p,q), add_line(sys,p,q,'autorouting','on'); end
function write_results(work,results)
fid=fopen(fullfile(work,'mux_routing_results.json'),'w');
cleanup=onCleanup(@() fclose(fid)); fwrite(fid,jsonencode(results,'PrettyPrint',true));
end
function close_all(names)
for k=1:numel(names)
    if bdIsLoaded(names{k}), close_system(names{k},0); end
end
end
