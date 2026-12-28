`timescale 1ns/1ps
module tb;
    reg clk = 0;
    reg reset;
    reg [3:0] duty;
    wire pulse;
    integer code;
    pwm dut(.clk(clk), .reset(reset), .duty(duty), .pulse(pulse));
    always #5 clk = ~clk;

    task step(input rst, input [3:0] request, input expected);
        reg previous;
        begin
            previous = pulse;
            reset = rst;
            duty = request;
            #2;
            if (pulse !== previous)
                $fatal(1, "pulse changed between rising edges");
            @(negedge clk);
            if (pulse !== expected)
                $fatal(1, "time=%0t duty=%d expected=%b got=%b", $time, duty, expected, pulse);
        end
    endtask

    task frame(input [3:0] request);
        integer high_ticks;
        begin
            high_ticks = request > 8 ? 8 : request;
            repeat (high_ticks) step(0, request, 1);
            repeat (8 - high_ticks) step(0, request, 0);
        end
    endtask

    initial begin
        if ($test$plusargs("labkit_vcd")) begin
            $dumpfile("pwm.vcd");
            $dumpvars(0, tb);
        end
        step(1, 8, 0);
        frame(0);
        frame(4);
        frame(8);
        // Change the request after tick one. The current frame still has two high ticks.
        step(0, 2, 1);
        step(0, 7, 1);
        repeat (6) step(0, 7, 0);
        frame(7);
        step(1, 8, 0);
        step(0, 8, 1);
        step(1, 8, 0); // Interrupt an active pulse.
        for (code = 0; code < 16; code = code + 1)
            frame(code[3:0]);
        $display("LABKIT_PASS");
        $finish;
    end
endmodule
