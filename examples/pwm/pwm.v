`timescale 1ns/1ps
// Eight ticks per frame. Duty is sampled only at the first tick.
module pwm(
    input wire clk, reset,
    input wire [3:0] duty,
    output reg pulse
);
    reg [2:0] phase;
    reg [3:0] active_duty;

    always @(posedge clk) begin
        if (reset) begin
            phase <= 0;
            active_duty <= 0;
            pulse <= 0;
        end else begin
            phase <= phase + 1'b1;
            if (phase == 0) begin
                active_duty <= duty;
                pulse <= (duty != 0);
            end else begin
                pulse <= ({1'b0, phase} < active_duty);
            end
        end
    end
endmodule
