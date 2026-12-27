`timescale 1ns/1ps
module tb;
    reg clk = 0;
    reg reset, bit_in;
    wire detected;

    sequence_detector dut(.clk(clk), .reset(reset), .bit_in(bit_in), .detected(detected));
    always #5 clk = ~clk;

    // Drive before the rising edge, then sample after the registered outputs settle.
    task step(input rst, input data, input expected);
        begin
            reset = rst;
            bit_in = data;
            @(negedge clk);
            if (detected !== expected)
                $fatal(1, "reset=%b bit_in=%b expected=%b got=%b",
                       reset, bit_in, expected, detected);
        end
    endtask

    initial begin
        if ($test$plusargs("labkit_vcd")) begin
            $dumpfile("fsm.vcd");
            $dumpvars(0, tb);
        end
    end

    initial begin
        step(1, 1, 0);
        // Overlap: 10101 has matches at bits 3 and 5.
        step(0, 1, 0);
        step(0, 0, 0);
        step(0, 1, 1);
        step(0, 0, 0);
        step(0, 1, 1);
        // Clear the pulse, then interrupt a partial match with reset.
        step(1, 0, 0);
        step(0, 1, 0);
        step(0, 0, 0);
        step(1, 1, 0);
        step(0, 1, 0);
        // Reject 1001 and recover on a repeated leading one.
        step(0, 0, 0);
        step(0, 0, 0);
        step(0, 1, 0);
        step(0, 1, 0);
        step(0, 0, 0);
        step(0, 1, 1);
        step(0, 0, 0);
        $display("LABKIT_PASS");
        $finish;
    end
endmodule
