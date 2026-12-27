`timescale 1ns/1ps
module tb;
    reg a, b;
    wire sum, carry;
    integer i;
    reg [1:0] expected;
    half_adder dut(.a(a), .b(b), .sum(sum), .carry(carry));
    initial begin
        if ($test$plusargs("labkit_vcd")) begin
            $dumpfile("half_adder.vcd");
            $dumpvars(0, tb);
        end
    end

    initial begin
        for (i = 0; i < 4; i = i + 1) begin
            {a,b} = i[1:0];
            #1;
            expected = {1'b0,a} + {1'b0,b};
            if ({carry,sum} !== expected)
                $fatal(1, "a=%b b=%b expected=%b got=%b", a,b,expected,{carry,sum});
        end
        $display("LABKIT_PASS");
        $finish;
    end
endmodule
