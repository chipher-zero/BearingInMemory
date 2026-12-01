function build_sky130_analogue_muxes
%BUILD_SKY130_ANALOGUE_MUXES Keep 128 NMOS selectors; install supplied CMOS muxes.
% Work on a separate saved-file copy. Refuse to overwrite the output.
here=fileparts(mfilename('fullpath')); addpath(here);
work=fullfile(fileparts(fileparts(here)),'build','sky130_analogue_muxes');
Simulink.fileGenControl('set','CacheFolder',fullfile(work,'cache'), ...
    'CodeGenFolder',fullfile(work,'codegen'),'createDir',true);
source='SKY130_1T1R_DriverReady'; reference='SKY130_1T1R_ReadOut_Muxes';
mdl='SKY130_8x16_AnalogueMuxes'; file=fullfile(here,[mdl '.slx']);
assert(~isfile(file),'Output exists; refusing to overwrite %s.',file);
checker=fullfile(here,'check_sky130_analogue_muxes.py');
[status,message]=system(sprintf('python3 "%s" --prepare',checker));
assert(status==0,'Cannot prepare exact wiring: %s',message); fprintf('%s',message);
plan=jsondecode(fileread(fullfile(work,'wiring_plan.json')));
names={source,reference,mdl};
for k=1:numel(names)
    assert(~bdIsLoaded(names{k}),'Close %s before building.',names{k});
end
cleanup=onCleanup(@() close_all(names));
load_system(fullfile(here,[source '.slx']));
load_system(fullfile(here,[reference '.slx']));
save_system(source,file);
if ~bdIsLoaded(mdl), load_system(file); end
if bdIsLoaded(source), close_system(source,0); end

% Rebuild each affected scope from the saved source's complete net membership.
% This avoids losing shared branches when removing a switch at a net root.
for k=1:numel(plan.scopes)
    scope=plan.scopes(k); sys=[mdl '/' scope.path];
    lines=find_system(sys,'FindAll','on','SearchDepth',1,'Type','line');
    delete_line(lines);
    for j=1:numel(scope.swaps)
        swap=scope.swaps(j); old=[sys '/' swap.old];
        pos=get_param(old,'Position'); delete_block(old);
        mux=[sys '/' swap.new];
        add_block([reference '/' swap.template],mux,'Position',pos,'Commented','off');
        p=get_param(mux,'PortHandles');
        assert(numel(p.LConn)==2 && numel(p.RConn)==2);
        % Port mapping is asserted independently of diagram position.
        specs={'IN0',1,'Left';'IN1',2,'Left';'OUT',3,'Right';'CTLR',4,'Right'};
        for t=1:size(specs,1)
            port=[mux '/' specs{t,1}];
            assert(str2double(get_param(port,'Port'))==specs{t,2});
            assert(strcmp(get_param(port,'Side'),specs{t,3}));
        end
    end
    set_param([sys '/' scope.controls{1}],'Gain','3.3');
    set_param([sys '/' scope.controls{2}],'Bias','0');
    for j=1:numel(scope.nets)
        ends=scope.nets{j}; first=endpoint(sys,ends{1});
        for t=2:numel(ends)
            add_line(sys,first,endpoint(sys,ends{t}),'autorouting','on');
        end
    end
    for j=1:numel(scope.signals)
        ends=scope.signals{j}; src=find(contains(ends,'#out:'));
        assert(isscalar(src),'Expected exactly one signal source.');
        first=endpoint(sys,ends{src});
        for t=1:numel(ends)
            if t~=src, add_line(sys,first,endpoint(sys,ends{t}),'autorouting','on'); end
        end
    end
end
set_param(mdl,'Description',sprintf([ ...
    '8x16 1T1R array with transistor-built analogue routing copied from %s.\n' ...
    '128 original NMOS selectors and ReRAM cells retained.\n' ...
    '24 CMOS 2:1 mux/demuxes; ground-referenced 0/3.3 V controls.\n' ...
    'Structural migration checkpoint; SPICE and transient qualification remain.'],reference));
annotations=find_system(mdl,'FindAll','on','SearchDepth',1,'Type','annotation');
for k=1:numel(annotations)
    annotation=get_param(annotations(k),'Object'); delete(annotation);
end
note=Simulink.Annotation(mdl,sprintf([ ...
    '8 x 16 1T1R -- transistor-built analogue mux routing\n' ...
    'WL: common voltage; SL[8]: row select; BL[16]: column enable\n' ...
    'Mux CTLR 0/3.3 V: high selects IN0; low selects IN1\n' ...
    '128 NMOS selectors retained. Read timing and SPICE remain unqualified.']));
note.Position=[900 -70 2400 60]; note.Interpreter='off';
set_param(mdl,'ZoomFactor','FitSystem');
save_system(mdl,file);
[status,message]=system(sprintf('python3 "%s"',checker));
fprintf('%s',message); assert(status==0,'Saved-model structural checks failed.');
fprintf('Saved and structurally verified %s.\n',file);
end

function handle=endpoint(sys,description)
parts=regexp(description,'^(.*)#(lconn|rconn|in|out):(\d+)$','tokens','once');
assert(~isempty(parts),'Invalid port description: %s',description);
p=get_param([sys '/' parts{1}],'PortHandles');
fields=struct('lconn','LConn','rconn','RConn','in','Inport','out','Outport');
ports=p.(fields.(parts{2})); handle=ports(str2double(parts{3}));
end
function close_all(names)
for k=1:numel(names)
    if bdIsLoaded(names{k}), close_system(names{k},0); end
end
end
