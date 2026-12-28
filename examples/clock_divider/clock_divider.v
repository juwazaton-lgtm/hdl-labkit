`timescale 1ns/1ps
// DIVISOR >= 2. An odd period has one extra high interval.
module clock_divider #(
    parameter integer DIVISOR = 6
)(
    input wire clk, reset,
    output reg divided
);
    localparam integer WIDTH = DIVISOR > 2 ? $clog2(DIVISOR) : 1;
    reg [WIDTH-1:0] count;

    generate
        if (DIVISOR < 2) begin : invalid_divisor
            initial $fatal(1, "DIVISOR must be at least 2");
        end
    endgenerate

    always @(posedge clk) begin
        if (reset) begin
            count <= 0;
            divided <= 0;
        end else if (count == DIVISOR - 1) begin
            count <= 0;
            divided <= 0;
        end else begin
            count <= count + 1'b1;
            if (count == DIVISOR / 2 - 1)
                divided <= 1;
        end
    end
endmodule
