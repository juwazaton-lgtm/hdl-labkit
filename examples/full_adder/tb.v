`timescale 1ns/1ps
module tb;
    reg a, b, cin;
    wire sum, cout;
    integer i;
    reg [1:0] expected;
    full_adder dut(.a(a), .b(b), .cin(cin), .sum(sum), .cout(cout));

    initial begin
        if ($test$plusargs("labkit_vcd")) begin
            $dumpfile("full_adder.vcd");
            $dumpvars(0, tb);
        end
        for (i = 0; i < 8; i = i + 1) begin
            {a, b, cin} = i[2:0];
            expected = {1'b0, a} + {1'b0, b} + {1'b0, cin};
            #1;
            if ({cout, sum} !== expected)
                $fatal(1, "abc=%b expected=%b got=%b", i[2:0], expected, {cout, sum});
        end
        $display("LABKIT_PASS");
        $finish;
    end
endmodule
