function out=normalise_cosim_output(raw)
% Convert logging representations without mutating SimulationOutput properties.
if isstruct(raw)
    names=fieldnames(raw);
else
    names=who(raw);
end
out=struct;
for k=1:numel(names)
    if isstruct(raw),value=raw.(names{k});else,value=get(raw,names{k});end
    if isstruct(value)&&isfield(value,'time')&&isfield(value,'signals')
        value=timeseries(value.signals.values,value.time);
    end
    out.(names{k})=value;
end
end
