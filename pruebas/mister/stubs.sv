module eReg_SavestateV #(parameter [9:0] Adr=0, parameter [63:0] def=0)(input clk, input [63:0] BUS_Din, input [9:0] BUS_Adr, input BUS_wren, input BUS_rst, output [63:0] BUS_Dout, input [63:0] Din, output [63:0] Dout);
reg [63:0] b = def; assign Dout=b; assign BUS_Dout = (BUS_Adr==Adr)?Din:64'd0;
always @(posedge clk) if (BUS_rst) b<=def; else if (BUS_wren && BUS_Adr==Adr) b<=BUS_Din;
endmodule
module spram #(parameter addr_width=8, data_width=8, mem_init_file=" ", mem_name="MEM")(input clock, input [addr_width-1:0] address, input [data_width-1:0] data, input enable, input wren, output reg [data_width-1:0] q, input cs);
reg [data_width-1:0] m[0:(1<<addr_width)-1]; always @(posedge clock) begin if (wren) m[address]<=data; q<=wren?data:m[address]; end
endmodule
module dpram #(parameter init_file=" ", widthad_a=8, width_a=8, outdata_reg_a="UNREGISTERED", outdata_reg_b="UNREGISTERED")(
 input [widthad_a-1:0] address_a, input [widthad_a-1:0] address_b, input clock_a, input clock_b, input [width_a-1:0] data_a, input [width_a-1:0] data_b, input wren_a, input wren_b,
 input [width_a/8-1:0] byteena_a, input [width_a/8-1:0] byteena_b, output reg [width_a-1:0] q_a, output reg [width_a-1:0] q_b);
reg [width_a-1:0] m[0:(1<<widthad_a)-1] /*verilator public*/;
integer i,j;
initial for (i=0;i<(1<<widthad_a);i=i+1) m[i]=0;
always @(posedge clock_a) begin
 q_a<=m[address_a];
 if (wren_a) for (i=0;i<width_a/8;i=i+1) if (byteena_a[i]) begin m[address_a][i*8+:8]<=data_a[i*8+:8]; q_a[i*8+:8]<=data_a[i*8+:8]; end
end
always @(posedge clock_b) begin
 q_b<=m[address_b];
 if (wren_b) for (j=0;j<width_a/8;j=j+1) if (byteena_b[j]) begin m[address_b][j*8+:8]<=data_b[j*8+:8]; q_b[j*8+:8]<=data_b[j*8+:8]; end
end
endmodule
module eseopll(input a,b,c,d,e, output f, input g, input [15:0] h, input [7:0] i, output signed [13:0] j, input k); assign f=0; assign j=0; endmodule
module IIR_filter #(parameter real coeff_x=0, parameter coeff_x0=0,coeff_x1=0,coeff_x2=0, parameter real coeff_y0=0, parameter coeff_y1=0,coeff_y2=0,stereo=0)(input clk,ce,sample_ce,input [15:0] input_l, output [15:0] output_l); assign output_l=0; endmodule
