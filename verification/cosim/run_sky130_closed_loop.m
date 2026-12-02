function report=run_sky130_closed_loop(stop_time,timeout_s)
%RUN_SKY130_CLOSED_LOOP Bounded true RTL/Simscape pilot with event auditing.
if nargin<1,stop_time=200e-6;end
if nargin<2,timeout_s=180;end
p=edf_cosim_paths;mdl=p.harness;addpath(fullfile(p.work,'hdl'));
assert(~bdIsLoaded(mdl),'Close the harness before the scripted run.');
original=pwd;restore=onCleanup(@() cd(original));cd(fullfile(p.work,'hdl'));
load_system(p.harness_file);cleanup=onCleanup(@() close_system(mdl,0));
in=Simulink.SimulationInput(mdl);in=in.setModelParameter( ...
    'StopTime',num2str(stop_time,17),'TimeOut',timeout_s);
% Vivado XSI's S-function has no accelerator code-generation interface.
% Accelerator is available for the independent plant benchmark only.
in=in.setModelParameter('SimulationMode','normal','SignalLogging','off');
fprintf('CLOSED LOOP: %.3f us simulated; wall limit %.0f s.\n',stop_time*1e6,timeout_s);
begin=tic;
write_report(p,struct('passed',false,'status','running','scope','Closed-loop pilot attempt', ...
    'requested_simulated_s',stop_time,'simulation_timeout_s',timeout_s,'simulation_mode','normal'));
try
    out=sim(in);elapsed=toc(begin);
    raw_out=out;
    save(fullfile(p.work,'closed_loop_raw.mat'),'raw_out','elapsed','-v7.3');
    report=audit_sky130_closed_loop(raw_out,elapsed,stop_time);
    out=normalise_cosim_output(raw_out);
    save(fullfile(p.work,'closed_loop.mat'),'out','elapsed','-v7.3');
catch failure
    report=struct('passed',false,'scope','Closed-loop pilot attempt', ...
        'wall_s',toc(begin),'error_id',failure.identifier,'error',failure.message);
    if exist('out','var'),report.simulated_s=out.tout(end);end
    write_report(p,report);rethrow(failure);
end
write_report(p,report);fprintf('%s\n',jsonencode(report));
end
function write_report(p,report)
f=fopen(fullfile(p.work,'closed_loop_results.json'),'w');
fwrite(f,jsonencode(report,PrettyPrint=true));fclose(f);
end
