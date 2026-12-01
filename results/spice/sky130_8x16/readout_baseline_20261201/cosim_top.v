`timescale 1ns/1ps
module cosim_top(input s0, input s1, input s2, input s3, input s4, input s5, input s6, input s7, input s8, input s9, input s10, input s11, input s12, input s13, input s14, input s15, output r0, output r1, output r2, output r3, output r4, output r5, output r6, output r7, output c0, output c1, output c2, output c3, output c4, output c5, output c6, output c7, output c8, output c9, output c10, output c11, output c12, output c13, output c14, output c15, output bias, output forward);
reg clk=0, rst=1;
reg [1:0] auditory=0;
always #5 clk=~clk;
initial #100 rst=0;
wire [7:0] exc, inh, rows, accepted, rejected;
wire [15:0] columns;
wire valid, dispatch, window_valid, read_done, tick, busy, overflow, sense_error, fault;
wire [2:0] row;
wire [9:0] spikes, event_done;
wire [59:0] membranes;
wire [79:0] lfsrs;
wire [8:0] pending, peak;
assign exc={s14,s12,s10,s8,s6,s4,s2,s0};
assign inh={s15,s13,s11,s9,s7,s5,s3,s1};
assign r0=rows[0];
assign r1=rows[1];
assign r2=rows[2];
assign r3=rows[3];
assign r4=rows[4];
assign r5=rows[5];
assign r6=rows[6];
assign r7=rows[7];
assign c0=columns[0];
assign c1=columns[1];
assign c2=columns[2];
assign c3=columns[3];
assign c4=columns[4];
assign c5=columns[5];
assign c6=columns[6];
assign c7=columns[7];
assign c8=columns[8];
assign c9=columns[9];
assign c10=columns[10];
assign c11=columns[11];
assign c12=columns[12];
assign c13=columns[13];
assign c14=columns[14];
assign c15=columns[15];
diana_crossbar_inference dut(.clk(clk), .rst(rst), .auditory_valid(auditory),
 .service_enable(1'b1), .sense_exc(exc), .sense_inh(inh), .sense_valid(1'b1),
 .bias_read_enable(bias), .forward_select(forward), .array_row_select(rows),
 .array_column_enable(columns), .column_valid(valid), .dispatch_valid(dispatch),
 .read_window_valid(window_valid), .read_done(read_done), .active_row(row),
 .spike(spikes), .event_done(event_done), .membranes(membranes), .lfsr_states(lfsrs),
 .leak_tick(tick), .accepted_events(accepted), .rejected_events(rejected),
 .pending_events(pending), .peak_pending(peak), .busy(busy), .overflow(overflow),
 .sense_error(sense_error), .read_fault(fault));
`ifndef IDLE
integer left_n, right_n;
initial begin #10000; for(left_n=0;left_n<6;left_n=left_n+1) begin auditory[0]=1; #10; auditory[0]=0; #12490; end end
initial begin #15000; for(right_n=0;right_n<6;right_n=right_n+1) begin auditory[1]=1; #10; auditory[1]=0; #12490; end end
`endif
integer trace, reads=0, clock_index=0;
reg sampled;
reg [7:0] sampled_exc, sampled_inh;
reg [7:0] expected_exc, expected_inh;
reg [7:0] previous_rows=0;
reg [7:0] matrix_exc[0:7],matrix_inh[0:7];
initial begin
matrix_exc[0]=8'h39; matrix_inh[0]=8'h02;
matrix_exc[1]=8'h20; matrix_inh[1]=8'h4b;
matrix_exc[2]=8'h44; matrix_inh[2]=8'h13;
matrix_exc[3]=8'h18; matrix_inh[3]=8'h21;
matrix_exc[4]=8'h18; matrix_inh[4]=8'h84;
matrix_exc[5]=8'h22; matrix_inh[5]=8'hc8;
matrix_exc[6]=8'h04; matrix_inh[6]=8'hd2;
matrix_exc[7]=8'h9c; matrix_inh[7]=8'h40;
trace=$fopen("trace.csv","w");
$fwrite(trace,"time_ns,valid,rows,columns,bias,row,spikes,event_done,accepted,rejected,pending,peak,busy,leak,exc,inh,membranes,lfsrs\n");
$dumpfile("activity.vcd"); $dumpvars(0,dut);
end
always @(posedge clk) begin
 sampled=valid; sampled_exc=exc; sampled_inh=inh;
 if(!rst && valid) begin
   expected_exc=matrix_exc[row]; expected_inh=matrix_inh[row];
   if(exc !== expected_exc || inh !== expected_inh) begin $display("ERROR electrical decision mismatch at %t row %d: %h/%h expected %h/%h",$realtime,row,exc,inh,expected_exc,expected_inh); $fatal; end
   reads=reads+1;
 end
 #1;
 if(!rst && (overflow || sense_error || fault || rejected!=0)) begin $display("ERROR controller fault at %t",$realtime); $fatal; end
 if(sampled || rows!=previous_rows || spikes!=0 || event_done!=0 || dispatch || read_done || tick || (clock_index%100)==0) begin
  $fwrite(trace,"%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%h,%h\n", $time,sampled,rows,columns,bias,row,spikes,event_done,accepted,rejected,pending,peak,busy,tick,sampled_exc,sampled_inh,membranes,lfsrs);
  $fflush(trace);
 end
 previous_rows=rows; clock_index=clock_index+1;
end
initial begin
 #199999;
 if(pending!==0 || busy!==0) begin $display("ERROR final queue not drained");$fatal;end
`ifndef IDLE
 if(reads!=16) begin $display("ERROR expected 16 reads, got %d",reads);$fatal;end
`else
 if(reads!=0) begin $display("ERROR idle run performed reads");$fatal;end
`endif
 $display("PASS live native-array feedback, reads=%0d OL_mem=%d OR_mem=%d",reads,$signed(membranes[53:48]),$signed(membranes[59:54]));
 $fflush(trace);
end
endmodule
