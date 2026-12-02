function edf_sky130_cosim(action)
%EDF_SKY130_COSIM Portable entry point; all generated files stay in build/.
if nargin<1,action='preflight';end
p=edf_cosim_paths;
switch action
    case 'preflight'
        report=struct('matlab_release',version('-release'), ...
            'simulink',license('test','Simulink'),'simscape',license('test','Simscape'), ...
            'simscape_electrical',license('test','Power_System_Blocks'), ...
            'hdl_verifier',license('test','EDA_Simulator_Link'));
        [status,tool]=system('command -v vivado');report.vivado_on_path=status==0;
        fprintf('%s\n',jsonencode(report));fprintf('Vivado: %s\n',strtrim(tool));
        f=fopen(fullfile(p.work,'preflight.json'),'w');fwrite(f,jsonencode(report,PrettyPrint=true));fclose(f);
        assert(report.simulink&&report.simscape&&report.simscape_electrical&&report.hdl_verifier, ...
            'Required MathWorks licences are unavailable.');
        assert(report.vivado_on_path,'Source Vivado settings64.sh or set EDF_VIVADO_BIN.');
    case {'prepare','prepare-hdl'}
        edf_sky130_cosim('preflight');
        if strcmp(action,'prepare'),build_sky130_inference_ready;end
        prepare_sky130_hdl_cosim;
        original=pwd;c=onCleanup(@() cd(original));
        cd(fullfile(p.work,'hdl'));addpath(pwd);
        hdlverifier_gendll_diana_simscape_cosim;
        cd(original);build_sky130_cosim_harness;
    case {'underclock-full','validate'}
        fixture=struct('clock',struct('time',[0;1],'signals',struct('values',[0;1])),'tout',[0;1]);
        converted=normalise_cosim_output(fixture);
        assert(isa(converted.clock,'timeseries')&&isequal(converted.clock.Data,[0;1]));
        output=Simulink.SimulationOutput;output.clock=fixture.clock;output.tout=[0;1];
        converted=normalise_cosim_output(output);
        assert(isa(converted.clock,'timeseries')&&isequal(converted.tout,[0;1]));
        fprintf('PASS logging conversion for structure and SimulationOutput\n');
        Simulink.sdi.setAutoArchiveMode(false);
        Simulink.sdi.clear;
        edf_sky130_cosim('prepare-hdl');
        edf_sky130_cosim('smoke');
    case 'plant'
        check_sky130_inference_ready([],300);
    case 'benchmark'
        check_sky130_inference_ready(8e-6,30);
    case 'smoke'
        stop_us=str2double(getenv('EDF_COSIM_STOP_US'));if isnan(stop_us),stop_us=200;end
        timeout=str2double(getenv('EDF_COSIM_TIMEOUT_S'));if isnan(timeout),timeout=900;end
        assert(stop_us>0&&timeout>0,'Positive stop time and timeout required.');
        build_sky130_cosim_harness;
        run_sky130_closed_loop(stop_us*1e-6,timeout);
    case 'open'
        cd(fullfile(p.work,'hdl'));addpath(pwd);
        open_system(p.harness_file);
    otherwise
        error('EDF:CosimAction','Unknown action: %s',action);
end
end
