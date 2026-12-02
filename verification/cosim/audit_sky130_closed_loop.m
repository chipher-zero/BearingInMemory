function report=audit_sky130_closed_loop(raw_out,elapsed,stop_time)
p=edf_cosim_paths;out=normalise_cosim_output(raw_out);
    assert(out.tout(end)>=stop_time-1e-15,'Simulation ended before the requested horizon.');
    config=jsondecode(fileread(fullfile(p.models,'sky130_localisation_matrix.json')));
    matrix=logical(config.binary_columns);
    clock=out.clock;values=double(clock.Data(:));
    edges=clock.Time(diff([0;values])>0);
    samples=[];rows=[];exc=[];inh=[];
    for k=1:numel(edges)
        t=edges(k);
        if before(out.column_valid,t)~=0
            row=before(out.row_address,t);rows(end+1)=row; %#ok<AGROW>
            e=before(out.sense_exc,t);i=before(out.sense_inh,t);
            exc(end+1)=e;inh(end+1)=i;samples(end+1)=t; %#ok<AGROW>
            expected_e=sum(double(matrix(row+1,1:2:16)).*2.^(0:7));
            expected_i=sum(double(matrix(row+1,2:2:16)).*2.^(0:7));
            assert(e==expected_e&&i==expected_i, ...
                'Actual Simscape E/I mismatch at %.3f us, row %d.',t*1e6,row);
            assert(before(out.rows,t)==2^row&&before(out.columns,t)==65535, ...
                'Neurone consumed without a selected row/all columns.');
        end
    end
    for name={'overflow','sense_error','read_fault','rejected'}
        assert(all(double(out.(name{1}).Data(:))==0),'Fault/rejection: %s',name{1});
    end
    assert(~isempty(samples),'No reads reached the neurones.');
    % Every accepted crossbar delivery must produce one destination event_done
    % exactly 60 ns later, verifying the real neuron pipeline/receiving clock.
    destination_done=bitand(uint16(out.event_done.Data(:)),uint16(1020))==1020;
    done_times=out.event_done.Time(diff([0;double(destination_done)])>0);
    complete_samples=samples(samples+60e-9<=stop_time-1e-15);
    assert(numel(done_times)==numel(complete_samples),'Repeated/missing destination integration.');
    assert(all(abs(done_times(:)-(complete_samples(:)+60e-9))<1e-12), ...
        'Neurone event_done latency differs from 60 ns.');
    spike_counts=zeros(1,10);
    for k=1:10
        bits=double(bitget(uint16(out.spikes.Data(:)),k));
        spike_counts(k)=sum(diff([0;bits])>0);
    end
    assert(sum(spike_counts(3:8))>0,'Pilot did not exercise internal-neurone feedback.');
    completed=sum(diff([0;double(out.read_done.Data(:))])>0);
    report=struct('passed',true,'scope','Closed-loop actual VHDL and dynamic Simscape switch/ReRAM array', ...
        'simulated_s',stop_time,'wall_s',elapsed,'delivered_reads',numel(samples), ...
        'completed_reads',completed,'read_bits_checked',numel(samples)*16, ...
        'source_rows',rows,'consume_times_s',samples,'consumed_exc',exc,'consumed_inh',inh, ...
        'spike_counts_logical_order',spike_counts,'peak_pending',max(double(out.peak.Data(:))), ...
        'final_pending',double(out.pending.Data(end)),'final_busy',double(out.busy.Data(end)), ...
        'matlab_release',version('-release'),'physical_tapeout_validation',false);
    % This bounded pilot stops its external input events at 80 us; drain is
    % required before reporting a successful finite-packet integration run.
    assert(report.final_pending==0&&report.final_busy==0,'Finite input traffic did not drain.');
write_report(p,report);fprintf('%s\n',jsonencode(report));
end
function value=before(ts,t)
i=find(ts.Time<t-1e-15,1,'last');
if isempty(i),value=0;else,value=double(ts.Data(i));end
end
function write_report(p,report)
f=fopen(fullfile(p.work,'closed_loop_results.json'),'w');
fwrite(f,jsonencode(report,PrettyPrint=true));fclose(f);
end
