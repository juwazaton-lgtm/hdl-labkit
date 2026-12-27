`timescale 1ns/1ps
module shift_register(
    input wire clk, reset, enable, serial_in,
    output reg [3:0] q
);
    always @(posedge clk) begin
        if (reset)
            q <= 4'b0000;
        else if (enable)
            q <= {q[2:0], serial_in};
    end
endmodule
