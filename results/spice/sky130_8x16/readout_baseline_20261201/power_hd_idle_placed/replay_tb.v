`timescale 1ps/1ps
module replay_tb;
 reg [15:0] sensebits=0;
 cosim_top device(.s0(sensebits[0]),.s1(sensebits[1]),.s2(sensebits[2]),.s3(sensebits[3]),.s4(sensebits[4]),.s5(sensebits[5]),.s6(sensebits[6]),.s7(sensebits[7]),.s8(sensebits[8]),.s9(sensebits[9]),.s10(sensebits[10]),.s11(sensebits[11]),.s12(sensebits[12]),.s13(sensebits[13]),.s14(sensebits[14]),.s15(sensebits[15]));
 integer f,rc,mask;
 reg [63:0] next_time,previous_time=0;
 initial begin
  f=$fopen("sense.txt","r");
  while(!$feof(f)) begin
   rc=$fscanf(f,"%d %d\n",next_time,mask);
   if(rc==2) begin #(next_time-previous_time);sensebits=mask;previous_time=next_time;end
  end
 end
 initial begin #200000000;$finish;end
endmodule
