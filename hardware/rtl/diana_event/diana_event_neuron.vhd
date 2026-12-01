-- Event-driven binary DIANA core. Reference: EDF physical-order study,
-- 28 October 2026, and identical_neurones/model.py: consume/decay/advance_lfsr.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity diana_event_neuron is
    generic (
        THRESHOLD          : positive range 1 to 31 := 7;
        SYNAPTIC_GAIN      : positive range 1 to 31 := 2;
        V_FLOOR            : integer range -32 to 0 := -16;
        LEAK_STEP          : positive range 1 to 31 := 1;
        LFSR_BITS          : positive range 8 to 16 := 8;
        LEAK_PROB          : natural := 7 * 2**(LFSR_BITS-3);
        LFSR_SEED          : std_logic_vector(LFSR_BITS-1 downto 0) :=
            std_logic_vector(to_unsigned(44257 mod (2**LFSR_BITS-1), LFSR_BITS));
        RESULT_DELAY_CYCLES: natural := 3
    );
    port (
        clk, rst    : in std_logic;
        -- Every asserted cycle accepts one event; held valid means new events.
        event_valid : in std_logic;
        exc, inh    : in std_logic;
        -- Independent one-cycle enable, including when there are no events.
        leak_tick   : in std_logic;
        -- Registered event flags, delayed relative to the accepting edge.
        event_done  : out std_logic;
        spike       : out std_logic;
        v_mem       : out signed(5 downto 0);
        lfsr_state  : out std_logic_vector(LFSR_BITS-1 downto 0)
    );
end entity;

architecture rtl of diana_event_neuron is
    signal membrane : signed(5 downto 0) := (others => '0');
    signal lfsr_reg : unsigned(LFSR_BITS-1 downto 0) := unsigned(LFSR_SEED);
    signal done_pipe, spike_pipe : std_logic_vector(0 to RESULT_DELAY_CYCLES)
        := (others => '0');
    function advance_lfsr(value : unsigned) return unsigned is
        variable feedback : std_logic;
    begin
        if value'length = 8 then
            feedback := value(7) xor value(5) xor value(4) xor value(3);
        else
            feedback := value(15) xor value(13) xor value(12) xor value(10);
        end if;
        return value(value'high-1 downto 0) & feedback;
    end function;
begin
    assert LFSR_BITS = 8 or LFSR_BITS = 16
        report "Supported LFSR widths are 8 and 16" severity failure;
    assert LEAK_PROB >= 2**(LFSR_BITS-3) and LEAK_PROB <= 7*2**(LFSR_BITS-3)
        report "Leak threshold must give nominal probability 0.125..0.875" severity failure;
    assert SYNAPTIC_GAIN <= THRESHOLD
        report "SYNAPTIC_GAIN must not exceed THRESHOLD" severity failure;
    assert unsigned(LFSR_SEED) /= 0
        report "LFSR_SEED must be nonzero" severity failure;

    process(clk)
        -- One guard bit preserves carry/borrow before threshold subtraction
        -- and floor clamping, even at the supported six-bit parameter limits.
        variable value : integer range -64 to 63;
        variable fired : std_logic;
    begin
        if rising_edge(clk) then
            if rst = '1' then
                membrane <= (others => '0');
                lfsr_reg <= unsigned(LFSR_SEED);
                done_pipe <= (others => '0');
                spike_pipe <= (others => '0');
            else
                value := to_integer(membrane);
                fired := '0';
                if event_valid = '1' then
                    if exc = '1' then value := value + SYNAPTIC_GAIN; end if;
                    if inh = '1' then value := value - SYNAPTIC_GAIN; end if;
                    -- Keep the guard bit until after firing/floor handling.
                    -- These bounded parameters cannot reach int16 saturation.
                    if value >= THRESHOLD then
                        fired := '1';
                        value := value - THRESHOLD;
                    elsif value < V_FLOOR then
                        value := V_FLOOR;
                    end if;
                end if;
                -- The event and its threshold test win a coincident tick.
                -- Leakage acts on the retained remainder, never cancels a spike.
                if leak_tick = '1' then
                    if to_integer(lfsr_reg) < LEAK_PROB then
                        if value > LEAK_STEP then value := value - LEAK_STEP;
                        elsif value < -LEAK_STEP then value := value + LEAK_STEP;
                        else value := 0; end if;
                    end if;
                    -- Draw from OLD word, then advance even at zero membrane.
                    lfsr_reg <= advance_lfsr(lfsr_reg);
                end if;
                membrane <= to_signed(value, membrane'length);
                done_pipe(0) <= event_valid;
                spike_pipe(0) <= fired;
                for i in 1 to RESULT_DELAY_CYCLES loop
                    done_pipe(i) <= done_pipe(i-1);
                    spike_pipe(i) <= spike_pipe(i-1);
                end loop;
            end if;
        end if;
    end process;
    event_done <= done_pipe(RESULT_DELAY_CYCLES);
    spike <= spike_pipe(RESULT_DELAY_CYCLES);
    v_mem <= membrane;
    lfsr_state <= std_logic_vector(lfsr_reg);
end architecture;
