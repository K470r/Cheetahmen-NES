module top(input clk, input downloading, input loader_reset, input [7:0] file_input, input loader_clk, input arm_reset,
 output [24:0] cpu_addr, output cpu_read, cpu_write, output [7:0] cpu_dout, input [7:0] cpu_din,
 output [21:0] ppu_addr, output ppu_read, ppu_write, output [7:0] ppu_dout, input [7:0] ppu_din,
 output [24:0] loader_addr, output [7:0] loader_write_data, output loader_write,
 output loader_busy, loader_done, loader_fail, output rom_loaded, output reg info_req,
 output [5:0] color, output [8:0] cycle, scanline, output [2:0] nes_ce, output [2:0] emphasis, output [15:0] sample,
 output [2:0] joypad_out, output [1:0] joypad_clock, input [4:0] joypad1_data, output cold, input ppu_rst_behavior,
 output reg [63:0] mapper_flags, output [9:0] prg_mask, chr_mask);
wire [63:0] loader_flags;
GameLoader loader(.clk, .clearval(1'b0), .cleardata(8'd0), .reset(loader_reset|dl_rise|!download_reset), .downloading, .filetype(8'h02), .is_bios(1'b0), .indata(file_input), .indata_clk(loader_clk),
 .mem_addr(loader_addr), .mem_data(loader_write_data), .mem_write(loader_write), .mem_wait(1'b0), .mapper_flags(loader_flags), .prg_mask, .chr_mask, .busy(loader_busy), .done(loader_done), .error(loader_fail), .rom_loaded);
reg old_dl=0; always @(posedge clk) old_dl<=downloading; wire dl_rise = downloading & ~old_dl;
reg [7:0] download_reset_cnt=0; wire download_reset = download_reset_cnt!=0;
reg init_reset_n=0;
always @(posedge clk) begin
 if (downloading) begin download_reset_cnt<=8'hFF; init_reset_n<=1; end else if (!loader_busy && download_reset) download_reset_cnt<=download_reset_cnt-1'd1;
 if (loader_done) mapper_flags<=loader_flags;
 info_req <= loader_done && rom_loaded && !loader_flags[35];
end
wire cold_start = ~init_reset_n || download_reset || loader_fail; assign cold=cold_start;
wire reset_nes = cold_start || arm_reset;
wire [17:0] bram_addr; wire [7:0] bram_dout; wire bram_write, bram_en;
NES nes(.clk, .reset_nes, .cold_start, .ppu_rst_behavior, .cold_reset(downloading), .pausecore(1'b0), .corepaused(), .debug_dots(1'b0), .oam_corrupt(1'b1), .chr_settle(1'b0), .pin30(1'b0), .pad_diodes(1'b0),
 .sys_type(2'd0), .cpu_ppu_align(3'd3), .res_point(4'd4), .vs_dip_switches(8'd0), .nes_div(nes_ce), .video_div(), .mapper_flags(downloading?64'd0:mapper_flags), .gg(1'b0), .gg_code(129'd0), .gg_reset(loader_clk), .gg_avail(),
 .sample, .audio_channels(5'b11111), .int_audio(1'b1), .ext_audio(1'b1), .ex_sprites(1'b0), .color, .hsync(), .hblank(), .vsync(), .vblank(), .composite_a(), .composite_b(), .emphasis, .cycle, .scanline, .mask(2'b00), .dejitter_timing(1'b0),
 .joypad_out, .joypad_clock, .joypad_oe(), .joypad1_data, .joypad2_data(5'd0), .diskside(), .fds_busy(1'b0), .fds_eject(1'b0), .fds_auto_eject(1'b1), .max_diskside(2'd0), .fds_fast(1'b1), .misc_wr(1'b0), .misc_addr(11'd0), .misc_data(8'd0),
 .cpumem_addr(cpu_addr), .cpumem_read(cpu_read), .cpumem_write(cpu_write), .cpumem_dout(cpu_dout), .cpumem_din(cpu_din), .ppumem_addr(ppu_addr), .ppumem_read(ppu_read), .ppumem_write(ppu_write), .ppumem_dout(ppu_dout), .ppumem_din(ppu_din), .refresh(),
 .prg_mask, .chr_mask, .bram_addr, .bram_din(8'hFF), .bram_dout, .bram_write, .bram_override(bram_en), .save_written(), .mapper_has_flashsaves(), .mapper_has_savestate(), .increaseSSHeaderCount(1'b1), .save_state(1'b0), .load_state(1'b0), .savestate_number(2'd0), .sleep_savestate(), .state_loaded(),
 .Savestate_SDRAMAddr(), .Savestate_SDRAMRdEn(), .Savestate_SDRAMWrEn(), .Savestate_SDRAMWriteData(), .Savestate_SDRAMReadData(8'd0), .SaveStateExt_Din(), .SaveStateExt_Adr(), .SaveStateExt_wren(), .SaveStateExt_rst(), .SaveStateExt_Dout(64'd0), .SaveStateExt_load(),
 .SAVE_out_Din(), .SAVE_out_Dout(64'd0), .SAVE_out_Adr(), .SAVE_out_rnw(), .SAVE_out_ena(), .SAVE_out_be(), .SAVE_out_done(1'b0));
endmodule
