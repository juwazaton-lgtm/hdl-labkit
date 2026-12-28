`timescale 1ns/1ps
module mux4(
    input wire [3:0] data,
    input wire [1:0] sel,
    output wire y
);
    // Two first-stage selectors feed the final selector.
    wire low_pair = sel[0] ? data[1] : data[0];
    wire high_pair = sel[0] ? data[3] : data[2];
    assign y = sel[1] ? high_pair : low_pair;
endmodule
