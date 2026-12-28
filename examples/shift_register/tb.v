`timescale 1ns/1ps
module tb;
    reg clk = 0;
    reg reset, enable, serial_in;
    wire [3:0] q;
    shift_register dut(.clk(clk), .reset(reset), .enable(enable),
                       .serial_in(serial_in), .q(q));
    always #5 clk = ~clk;

    task step(input rst, en, bit_in, input [3:0] expected);
        reg [3:0] before_edge;
        begin
            before_edge = q;
            {reset, enable, serial_in} = {rst, en, bit_in};
            #2;
            if (q !== before_edge)
                $fatal(1, "q changed before the rising edge");
            @(negedge clk);
            if (q !== expected)
                $fatal(1, "reset=%b enable=%b in=%b expected=%b got=%b",
                       reset, enable, serial_in, expected, q);
        end
    endtask

    initial begin
        if ($test$plusargs("labkit_vcd")) begin
            $dumpfile("shift_register.vcd");
            $dumpvars(0, tb);
        end
        step(1, 1, 1, 4'b0000);
        step(0, 1, 1, 4'b0001);
        step(0, 1, 0, 4'b0010);
        step(0, 0, 1, 4'b0010); // Hold with changing input.
        step(0, 1, 1, 4'b0101);
        step(0, 1, 1, 4'b1011);
        step(0, 1, 0, 4'b0110); // Discard the old MSB.
        step(1, 0, 0, 4'b0000); // Reset overrides hold.
        repeat (3) step(0, 1, 0, 4'b0000);
        step(0, 1, 1, 4'b0001);
        step(0, 1, 1, 4'b0011);
        step(0, 1, 1, 4'b0111);
        step(0, 1, 1, 4'b1111);
        step(0, 1, 1, 4'b1111);
        step(1, 1, 1, 4'b0000);
        $display("LABKIT_PASS");
        $finish;
    end
endmodule
