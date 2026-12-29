"""Original small labs. A blank lab must not report an unearned pass."""
import json

COMPARATOR = """module compare4(input [3:0] a, b, output greater, equal, less);
    assign greater = a > b;
    assign equal = a == b;
    assign less = a < b;
endmodule
"""

COMPARE_TEST = """    reg [3:0] a, b;
    wire greater, equal, less;
    integer i, j;
    compare4 dut(a, b, greater, equal, less);

    initial begin
        for (i = 0; i < 16; i = i + 1)
            for (j = 0; j < 16; j = j + 1) begin
                a = i;
                b = j;
                #1;
                if ({greater, equal, less} !==
                    (i == j ? 3'b010 : i < j ? 3'b001 : 3'b100))
                    $fatal(1, "a=%d b=%d got %b%b%b", a, b, greater, equal, less);
            end
        $display("LABKIT_PASS");
        $finish;
    end"""

TOGGLE = """module toggle(input clk, reset, enable, output reg q);
    always @(posedge clk)
        if (reset)
            q <= 0;
        else if (enable)
            q <= ~q;
endmodule
"""

TOGGLE_TEST = """    reg clk = 0;
    reg reset, enable;
    wire q;
    toggle dut(clk, reset, enable, q);
    always #5 clk = ~clk;

    task step(input rst, en, expected);
        begin
            reset = rst;
            enable = en;
            @(negedge clk);
            if (q !== expected)
                $fatal(1, "reset=%b enable=%b expected=%b got=%b", rst, en, expected, q);
        end
    endtask

    initial begin
        step(1, 1, 0);
        step(0, 1, 1);
        step(0, 0, 1);
        step(0, 1, 0);
        step(0, 1, 1);
        step(1, 1, 0);
        $display("LABKIT_PASS");
        $finish;
    end"""

TEMPLATES = {
    "comb": ("compare4.v", COMPARATOR, COMPARE_TEST,
             "Compare 256 unsigned pairs. / 比较全部 256 对无符号数。"),
    "seq": ("toggle.v", TOGGLE, TOGGLE_TEST,
            "Check reset, hold and toggle. / 检查同步复位、保持和翻转。"),
    "blank": ("design.v", "module design_unit;\n    // TODO\nendmodule\n",
              '    initial $fatal(1, "TODO: implement the self-check");',
              "Replace the failing stub with real checks. / 请编写自检，初始状态故意失败。"),
}


def scaffold(name, kind):
    filename, rtl, checks, description = TEMPLATES[kind]
    doc = dict(name=name, top="tb", sources=[filename, "tb.v"], timeout=15, vcd="trace.vcd")
    bench = """`timescale 1ns/1ps
module tb;
    initial begin
        if ($test$plusargs("labkit_vcd")) begin
            $dumpfile("trace.vcd");
            $dumpvars(0, tb);
        end
    end
""" + checks + "\nendmodule\n"
    notes = (f"# {name}\n\n{description}\n\n"
             "Review local HDL first. / 先审查本地源码。\n\n"
             "`hdl-labkit run lab.json --json --vcd result.vcd`\n")
    return {"lab.json": json.dumps(doc, ensure_ascii=False, indent=2) + "\n",
            filename: "`timescale 1ns/1ps\n" + rtl, "tb.v": bench, "README.md": notes}
