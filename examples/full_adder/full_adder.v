`timescale 1ns/1ps
module full_adder(
    input wire a, b, cin,
    output wire sum, cout
);
    wire propagate = a ^ b;
    assign sum = propagate ^ cin;
    assign cout = (a & b) | (propagate & cin);
endmodule
