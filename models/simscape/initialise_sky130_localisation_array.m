function initialise_sky130_localisation_array
%INITIALISE_SKY130_LOCALISATION_ARRAY Save the selected network in actual cells.
here=fileparts(mfilename('fullpath'));addpath(here);
work=fullfile(fileparts(fileparts(here)),'build','sky130_driver_switches');
Simulink.fileGenControl('set','CacheFolder',fullfile(work,'cache'), ...
    'CodeGenFolder',fullfile(work,'codegen'),'createDir',true);
config=jsondecode(fileread(fullfile(here,'sky130_localisation_matrix.json')));
protocol=jsondecode(fileread(fullfile(fileparts(fileparts(here)),'studies','diana','miniaturised','protocol.json')));
assert(isequal(config.weights,protocol.physical_layout.weights));
bits=false(8,16);bits(:,1:2:16)=config.weights==1;bits(:,2:2:16)=config.weights==-1;
assert(isequal(double(bits),config.binary_columns),'Matrix E/I encoding is inconsistent.');
mdl='SKY130_1S1R_DriverReady';file=fullfile(here,[mdl '.slx']);
loaded=bdIsLoaded(mdl);if ~loaded,load_system(file);end
cleanup=onCleanup(@() close_if_owned(mdl,loaded));
backup=fullfile(work,'SKY130_1S1R_DriverReady.before_localisation_matrix.slx');
if ~isfile(backup),copyfile(file,backup);end
cells=find_system([mdl '/Array'],'SearchDepth',1,'ReferencedSubsystem','NV_Memristor_SKY');
assert(numel(cells)==128);
positions=zeros(128,2);
for k=1:128,p=get_param(cells{k},'Position');positions(k,:)=[mean(p([2 4])) mean(p([1 3]))];end
[~,order]=sortrows(positions,[1 2]);cells=cells(order);
for k=1:128
    row=floor((k-1)/16)+1;col=mod(k-1,16)+1;
    initial=config.HRS_initial_filament_nm;
    if bits(row,col),initial=config.LRS_initial_filament_nm;end
    set_param(cells{k},'L_init_nm',num2str(initial),'T_init_K',num2str(config.initial_temperature_k), ...
        'Tamb_K',num2str(config.ambient_temperature_k));
end
description=get_param(mdl,'Description');
if ~contains(description,'LOCALISATION MATRIX INITIALIZED')
    set_param(mdl,'Description',sprintf(['LOCALISATION MATRIX INITIALIZED: selected miniaturised physical-order network.\n' ...
        'Rows aL,N1,N2,N3,N6,N5,N4,aR; destination pairs OL,N1,N2,N3,N6,N5,N4,OR.\n' ...
        'Exc/Inh rails; 1 = L_init 4.9 nm, 0 = L_init 3.3 nm; T_init=Tamb=300 K.\n%s'],description));
end
save_system(mdl,file);
fprintf('PASS: saved localisation matrix in actual ReRAM cells: %d LRS, %d HRS.\n',nnz(bits),128-nnz(bits));
end
function close_if_owned(mdl,was_loaded)
if ~was_loaded&&bdIsLoaded(mdl),close_system(mdl,0);end
end
