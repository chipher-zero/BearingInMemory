function check_sky130_analogue_mux_compile
%CHECK_SKY130_ANALOGUE_MUX_COMPILE Compile the complete saved 128-cell model.
% This checks model consistency, not transient completion or read margins.
here=fileparts(mfilename('fullpath')); addpath(here);
work=fullfile(fileparts(fileparts(here)),'build','sky130_analogue_muxes');
Simulink.fileGenControl('set','CacheFolder',fullfile(work,'compile_cache'), ...
    'CodeGenFolder',fullfile(work,'compile_codegen'),'createDir',true);
mdl='SKY130_8x16_AnalogueMuxes';
assert(~bdIsLoaded(mdl),'Close %s before its saved-file compile check.',mdl);
load_system(fullfile(here,[mdl '.slx'])); cleanup=onCleanup(@() close_system(mdl,0));
lastwarn(''); started=tic;
results=struct('status','not_completed','matlab_version',version,'transient_qualified',false);
try
    set_param(mdl,'SimulationCommand','update');
    [message,id]=lastwarn;
    results.status='compiled'; results.elapsed_seconds=toc(started);
    results.last_warning=message; results.last_warning_id=id;
catch failure
    results.status='compile_failed'; results.elapsed_seconds=toc(started);
    results.error=failure.message; write_results(work,results); rethrow(failure);
end
write_results(work,results);
fprintf('PASS: complete 128-cell analogue-mux array compiled in %.1f seconds.\n',results.elapsed_seconds);
end
function write_results(work,results)
fid=fopen(fullfile(work,'compile_results.json'),'w');
cleanup=onCleanup(@() fclose(fid)); fwrite(fid,jsonencode(results,'PrettyPrint',true));
end
