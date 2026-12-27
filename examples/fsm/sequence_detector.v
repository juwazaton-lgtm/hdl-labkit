module sequence_detector(
    input wire clk,
    input wire reset,
    input wire bit_in,
    output reg detected
);
    // Each state remembers the longest suffix that starts the pattern 101.
    localparam IDLE = 2'd0, ONE = 2'd1, ONE_ZERO = 2'd2;
    reg [1:0] state;

    always @(posedge clk) begin
        if (reset) begin
            state <= IDLE;
            detected <= 1'b0;
        end else begin
            detected <= (state == ONE_ZERO) && bit_in;
            case (state)
                IDLE:     state <= bit_in ? ONE : IDLE;
                ONE:      state <= bit_in ? ONE : ONE_ZERO;
                ONE_ZERO: state <= bit_in ? ONE : IDLE;
                default:  state <= IDLE;
            endcase
        end
    end
endmodule
