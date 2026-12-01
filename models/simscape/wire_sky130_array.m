function wire_sky130_array(sourceFile)
%WIRE_SKY130_ARRAY Connect the existing 8-by-16 1T1R cells in place.
% Run once on the unwired model. Device parameters and subsystem references
% are preserved. Numbering follows physical position, never block suffixes.

here = fileparts(mfilename('fullpath'));
root=fileparts(fileparts(here));
addpath(here);
work = fullfile(root, 'build', 'sky130_array');
if ~isfolder(work), mkdir(work); end
Simulink.fileGenControl('set', 'CacheFolder', fullfile(work, 'cache'), ...
    'CodeGenFolder', fullfile(work, 'codegen'), 'createDir', true);
file = fullfile(here, 'SKY130_1T1R_Array.slx');
if nargin == 0, sourceFile = file; end
backup = fullfile(work, 'SKY130_1T1R_Array.original.slx');
if ~isfile(backup), copyfile(file, backup); end
mdl = 'SKY130_1T1R_Array';
assert(~bdIsLoaded(mdl), 'Close the array model before running this script.');
load_system(sourceFile);
cleanup = onCleanup(@() close_system(mdl, 0));
assert(isempty(find_system(mdl, 'SearchDepth', 1, 'BlockType', 'PMIOPort')), ...
    'Array already has external ports; refusing to wire it a second time.');

mem = ordered_blocks(mdl, 'NV_Memristor_SKY');
fet = ordered_blocks(mdl, 'N-Channel MOSFET');
gnd = ordered_blocks(mdl, 'Electrical Reference');
assert(numel(mem) == 128 && numel(fet) == 128 && numel(gnd) == 128);

% WL drives row top electrodes; SL selects row gates; BL leaves column sources.
% Existing memristor--drain and body--reference connections remain intact.
for r = 1:8
    for c = 1:16
        i = (r-1)*16+c;
        x = 800 + (c-1)*240;
        y = 300 + (r-1)*360;
        set_param(mem{i}, 'Position', [x-21 y x+21 y+90], 'ShowName', 'off');
        set_param(fet{i}, 'Position', [x-55 y+142 x-20 y+218], 'ShowName', 'off');
        set_param(gnd{i}, 'Position', [x+20 y+170 x+35 y+190], 'ShowName', 'off');
        mp = get_param(mem{i}, 'PortHandles');
        fp = get_param(fet{i}, 'PortHandles');
        gp = get_param(gnd{i}, 'PortHandles');
        % Keep the two original local wires visibly clear of the shared buses.
        d = get_param(fp.RConn(1), 'Position');
        b = get_param(mp.RConn(1), 'Position');
        set_param(get_param(fp.RConn(1), 'Line'), 'Points', [d; b(1) d(2); b]);
        set_param(get_param(fp.RConn(2), 'Line'), 'Points', ...
            [get_param(fp.RConn(2), 'Position'); get_param(gp.LConn(1), 'Position')]);
    end
end
fprintf('Preserved and arranged 128 existing 1T1R cells.\n');

rows = {'aL','N1','N2','N3','N6','N5','N4','aR'};
dest = {'OL','N1','N2','N3','N6','N5','N4','OR'};
for r = 1:8
    yword = 300 + (r-1)*360 - 45;
    p = external_port(mdl, sprintf('WL%d',r-1), r, 'Left', 'right', [600 yword]);
    last = get_param(mem{r*16}, 'PortHandles');
    q = get_param(last.LConn(1), 'Position');
    add_line(mdl, [p; q(1) yword; q]);
    for c = 1:15
        m = get_param(mem{(r-1)*16+c}, 'PortHandles');
        q = get_param(m.LConn(1), 'Position');
        add_line(mdl, [q; q(1) yword]);
    end
    note(mdl, sprintf('WL%d  %s',r-1,rows{r}), [470 yword-30 600 yword-10]);

    ybus = 300 + (r-1)*360 + 260;
    p = external_port(mdl, sprintf('SL%d',r-1), 8+r, 'Left', 'right', [600 ybus]);
    last = get_param(fet{r*16}, 'PortHandles');
    q = get_param(last.LConn(1), 'Position');
    tapx = q(1)-20;
    add_line(mdl, [p; tapx ybus; tapx q(2); q]);
    for c = 1:15
        f = get_param(fet{(r-1)*16+c}, 'PortHandles');
        q = get_param(f.LConn(1), 'Position');
        tapx = q(1)-20;
        add_line(mdl, [q; tapx q(2); tapx ybus]);
    end
    note(mdl, sprintf('SL%d  row select',r-1), [430 ybus-30 600 ybus-10]);
end
fprintf('Connected 8 top-electrode word lines and 8 selector-gate select lines.\n');

bottom = 300 + 7*360 + 320;
for c = 1:16
    x = 800 + (c-1)*240;
    blx = x+105;
    p = external_port(mdl, sprintf('BL%d',c-1), 16+c, 'Right', 'up', [blx bottom]);
    f = get_param(fet{c}, 'PortHandles');
    q = get_param(f.RConn(3), 'Position');
    add_line(mdl, [q; blx q(2); p]);
    for r = 2:8
        f = get_param(fet{(r-1)*16+c}, 'PortHandles');
        q = get_param(f.RConn(3), 'Position');
        add_line(mdl, [q; blx q(2)]);
    end
    polarity = 'E';
    if mod(c,2)==0, polarity = 'I'; end
    note(mdl, sprintf('BL%d: %s %s',c-1,dest{ceil(c/2)},polarity), ...
        [x-20 bottom+20 x+150 bottom+45]);
end
fprintf('Connected 16 downstream bit lines from selector sources.\n');

solver = [mdl '/Array Solver'];
add_block('nesl_utility/Solver Configuration', solver, 'Position', [560 210 610 250]);
sp = conserving_port(solver);
fp = get_param(fet{1}, 'PortHandles');
add_line(mdl, sp, fp.RConn(2), 'autorouting', 'on');
note(mdl, sprintf(['8 x 16 1T1R array -- 64 ternary connections\n' ...
    'WL: aL, N1, N2, N3, N6, N5, N4, aR\n' ...
    'Column pairs: OL, N1, N2, N3, N6, N5, N4, OR; E then I\n' ...
    'WL -> row top electrodes; bottom -> selector drain; SL -> row gates\n' ...
    'Selector sources -> column BL -> downstream sensing. Bodies grounded.\n' ...
    'Device parameters and initial states preserved; no weights programmed.']), ...
    [700 -105 1900 40]);

set_param(mdl, 'Description', sprintf(['8x16 1T1R array, wired from the original cells.\n' ...
    'Electrical ports: WL0..7 (1..8), SL0..7 (9..16), BL0..15 (17..32).\n' ...
    'WL drives row top electrodes; SL controls row selector gates; BL collects column sources.\n' ...
    'Single-cell path follows SKY130_1T1R_ReadOut_Muxes. Body references preserved.']));
set_param(mdl, 'ZoomFactor', 'FitSystem');
save_system(mdl, file);
fprintf('Saved %s\n', file);
% Rendering is supplementary; the model is saved even if headless export fails.
try
    print(['-s' mdl], '-dpng', '-r120', fullfile(work, 'wired_array.png'));
catch err
    fprintf('Diagram export: %s\n', err.message);
end
end

function blocks = ordered_blocks(mdl, prefix)
blocks = find_system(mdl, 'SearchDepth', 1, 'RegExp', 'on', 'Name', ['^' prefix '[0-9]*$']);
pos = zeros(numel(blocks),2);
for k = 1:numel(blocks)
    p = get_param(blocks{k}, 'Position');
    pos(k,:) = [(p(2)+p(4))/2 (p(1)+p(3))/2];
end
[~,order] = sortrows(pos, [1 2]);
blocks = blocks(order);
end

function p = external_port(mdl, name, number, side, orient, target)
b = [mdl '/' name];
add_block('nesl_utility/Connection Port', b, 'Port', num2str(number), ...
    'Side', side, 'Orientation', orient, 'Position', [target target+[30 14]], ...
    'ShowName', 'off');
h = conserving_port(b);
p = get_param(h, 'Position');
position = get_param(b, 'Position');
delta = target-p;
set_param(b, 'Position', position+[delta delta]);
p = get_param(h, 'Position');
end

function h = conserving_port(b)
p = get_param(b, 'PortHandles');
h = [p.LConn p.RConn];
assert(isscalar(h), 'Expected exactly one conserving port on %s.', b);
end

function note(mdl, text, pos)
a = Simulink.Annotation(mdl, text);
a.Position = pos;
a.Interpreter = 'off';
end
