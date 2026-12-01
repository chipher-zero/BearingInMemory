function check_sky130_array_read
%CHECK_SKY130_ARRAY_READ Compile the full array and run two 1 us bias cases.
root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
addpath(fullfile(root, 'models/simscape'));
work = fullfile(root, 'build', 'sky130_array');
Simulink.fileGenControl('set', 'CacheFolder', fullfile(work, 'cache'), ...
    'CodeGenFolder', fullfile(work, 'codegen'), 'createDir', true);
assert(~bdIsLoaded('SKY130_1T1R_Array'), 'Close the array before running its saved-file check.');
load_system(fullfile(root, 'models/simscape', 'SKY130_1T1R_Array.slx'));
mdl = 'edf_sky130_wiring_smoke';
new_system(mdl);
cleanup = onCleanup(@() close_system(mdl, 0));
a = [mdl '/Array'];
add_block('simulink/Ports & Subsystems/Subsystem', a);
Simulink.SubSystem.deleteContents(a);
Simulink.BlockDiagram.copyContentsToSubsystem('SKY130_1T1R_Array', a);
ph = get_param(a, 'PortHandles');
assert(numel(ph.LConn) == 16 && numel(ph.RConn) == 16);
fprintf('Copied array: 8 row WL, 8 row SL, 16 downstream BL terminals.\n');
ref = [mdl '/Ground'];
add_block('fl_lib/Electrical/Electrical Elements/Electrical Reference', ref);
rp = get_param(ref, 'PortHandles');
ground = rp.LConn(1);
for row = 0:7
    b = sprintf('%s/WL%d bias', mdl, row);
    bias = '0';
    if row == 0, bias = '0.1'; end
    add_block('fl_lib/Electrical/Electrical Sources/DC Voltage Source', b, 'v0', bias);
    p = get_param(b, 'PortHandles');
    add_line(mdl, p.LConn(1), ph.LConn(row+1), 'autorouting', 'on');
    add_line(mdl, p.RConn(1), ground, 'autorouting', 'on');
    b = sprintf('%s/SL%d bias', mdl, row);
    add_block('fl_lib/Electrical/Electrical Sources/DC Voltage Source', b, 'v0', '0');
    p = get_param(b, 'PortHandles');
    add_line(mdl, p.LConn(1), ph.LConn(9+row), 'autorouting', 'on');
    add_line(mdl, p.RConn(1), ground, 'autorouting', 'on');
end
for col = 0:15
    sensor = sprintf('%s/BL%d current', mdl, col);
    add_block('fl_lib/Electrical/Electrical Sensors/Current Sensor', sensor);
    simscape.addConnection(a, sprintf('BL%d', col), sensor, 'p');
    ref_ports = simscape.connectionPortProperties(ref);
    simscape.addConnection(sensor, 'n', ref, ref_ports(1).Name);
    converter = sprintf('%s/BL%d converter', mdl, col);
    add_block('nesl_utility/PS-Simulink Converter', converter, 'Unit', 'A');
    converter_ports = simscape.connectionPortProperties(converter);
    simscape.addConnection(sensor, 'I', converter, converter_ports(1).Name);
    out = sprintf('%s/BL%d measured', mdl, col);
    add_block('simulink/Sinks/To Workspace', out, 'VariableName', sprintf('I%d',col), ...
        'SaveFormat', 'Timeseries');
    cp = get_param(converter, 'PortHandles');
    op = get_param(out, 'PortHandles');
    add_line(mdl, cp.Outport(1), op.Inport(1));
end
set_param(mdl, 'Solver', 'ode23t', 'StopTime', '1e-6', 'MaxStep', '1e-7', ...
    'ReturnWorkspaceOutputs', 'on', 'SimscapeLogType', 'none');
save_system(mdl, fullfile(work, [mdl '.slx']));
fprintf('Updating complete 128-cell electrical network...\n');
set_param(mdl, 'SimulationCommand', 'update');
fprintf('Update passed. Running all rows off...\n');
off = sim(mdl, 'TimeOut', 60);
save(fullfile(work, 'smoke_off_result.mat'), 'off');
assert(off.tout(end) >= 1e-6-1e-15, 'Off-bias simulation did not reach its stop time.');
for col = 0:15
    ts = off.get(sprintf('I%d',col));
    assert(all(isfinite(ts.Data(:))));
end
set_param([mdl '/SL0 bias'], 'v0', '3');
fprintf('Running WL0=0.1 V, SL0=3 V, BLs sensed downstream at ground...\n');
on = sim(mdl, 'TimeOut', 60);
save(fullfile(work, 'smoke_on_result.mat'), 'on');
assert(on.tout(end) >= 1e-6-1e-15, 'Selected-row simulation did not reach its stop time.');
for col = 0:15
    off_ts = off.get(sprintf('I%d',col));
    on_ts = on.get(sprintf('I%d',col));
    assert(all(isfinite(on_ts.Data(:))));
    assert(on_ts.Data(end) > off_ts.Data(end), 'Enabling SL0 must increase downstream current.');
    fprintf('BL%d: off %.9g A, selected %.9g A\n', col, off_ts.Data(end), on_ts.Data(end));
end
save(fullfile(work, 'smoke_results.mat'), 'off', 'on');
fprintf('PASS: full array compiled and both 1 us electrical smoke runs completed.\n');
close_system('SKY130_1T1R_Array', 0);
end
