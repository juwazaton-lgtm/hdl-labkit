`timescale 1ns/1ps
module tb;
    reg clk = 0;
    reg reset = 1;
    wire [1:0] count;

    counter dut(.clk(clk), .reset(reset), .count(count));
    always #5 clk = ~clk;

    // Sample after the preceding rising edge's nonblocking updates.
    task check_count(input [1:0] expected);
        begin
            @(negedge clk);
            if (count !== expected)
                $fatal(1, "reset=%b expected=%b got=%b", reset, expected, count);
        end
    endtask

    initial begin
        if ($test$plusargs("labkit_vcd")) begin
            $dumpfile("counter.vcd");
            $dumpvars(0, tb);
        end
    end

    initial begin
        check_count(0);
        reset = 0;
        check_count(1);
        check_count(2);
        check_count(3);
        check_count(0);  // Rollover
        check_count(1);

        // A synchronous reset must leave count unchanged until the next rising edge.
        reset = 1;
        #1;
        if (count !== 2'd1)
            $fatal(1, "reset changed count before the rising edge");
        check_count(0);
        reset = 0;
        check_count(1);
        $display("LABKIT_PASS");
        $finish;
    end
endmodule
