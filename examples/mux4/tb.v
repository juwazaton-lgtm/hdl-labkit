`timescale 1ns/1ps
module tb;
    reg [3:0] data;
    reg [1:0] sel;
    wire y;
    integer word_index, channel;
    mux4 dut(.data(data), .sel(sel), .y(y));

    initial begin
        if ($test$plusargs("labkit_vcd")) begin
            $dumpfile("mux4.vcd");
            $dumpvars(0, tb);
        end
        // Start with 1010. XOR permutes all 16 possible data words.
        for (word_index = 0; word_index < 16; word_index = word_index + 1) begin
            data = word_index[3:0] ^ 4'b1010;
            for (channel = 0; channel < 4; channel = channel + 1) begin
                sel = channel[1:0];
                #1;
                if (y !== data[channel])
                    $fatal(1, "data=%b sel=%b expected=%b got=%b", data, sel, data[channel], y);
            end
        end
        $display("LABKIT_PASS");
        $finish;
    end
endmodule
