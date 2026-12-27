`timescale 1ns/1ps
module tb;
    reg clk = 0;
    reg reset;
    wire div2, div5, div6, div8;
    integer ticks;
    clock_divider #(.DIVISOR(2)) fast(clk, reset, div2);
    clock_divider #(.DIVISOR(5)) odd(clk, reset, div5);
    clock_divider typical(clk, reset, div6);
    clock_divider #(.DIVISOR(8)) power_of_two(clk, reset, div8);
    always #5 clk = ~clk;

    task step(input rst);
        reg [3:0] expected, previous;
        begin
            previous = {div2, div5, div6, div8};
            reset = rst;
            #2;
            if ({div2, div5, div6, div8} !== previous)
                $fatal(1, "output changed before clock edge");
            @(negedge clk);
            ticks = rst ? 0 : ticks + 1;
            expected = {(ticks % 2) >= 1, (ticks % 5) >= 2,
                        (ticks % 6) >= 3, (ticks % 8) >= 4};
            if ({div2, div5, div6, div8} !== expected)
                $fatal(1, "tick=%0d expected=%b got=%b", ticks, expected, {div2, div5, div6, div8});
        end
    endtask

    initial begin
        if ($test$plusargs("labkit_vcd")) begin
            $dumpfile("clock_divider.vcd");
            $dumpvars(0, tb);
        end
        step(1);
        repeat (20) step(0);
        step(1); // Interrupt a high interval on div8.
        step(1);
        repeat (17) step(0);
        $display("LABKIT_PASS");
        $finish;
    end
endmodule
