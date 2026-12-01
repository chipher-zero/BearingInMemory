-- Ten selected neurones, physical column order, and a shared leak time grid.
-- No crossbar controller, event capture, arbiter or queue is implemented here.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity diana_localisation_bank is
    generic (
        -- Defaults assume a 100-MHz clock: 312 us and 30 ns respectively.
        LEAK_PERIOD_CYCLES : positive := 31200;
        LEAK_PHASE_CYCLES  : natural := 0;
        RESULT_DELAY_CYCLES: natural := 3;
        LFSR_BITS         : positive range 8 to 16 := 8;
        BASE_SEED         : positive range 1 to 65535 := 44257
    );
    port (
        clk, rst : in std_logic;
        -- Raw positive-excursion encoder events: bit 0 left, bit 1 right.
        auditory_valid : in std_logic_vector(1 downto 0);
        -- One accepted, settled crossbar read delivers all eight E/I pairs.
        column_valid : in std_logic;
        -- Pair index 0..7: OL,N1,N2,N3,N6,N5,N4,OR. Bit 0 is OL.
        column_exc, column_inh : in std_logic_vector(7 downto 0);
        -- Logical IDs 0..9: aL,aR,N1,N2,N3,N4,N5,N6,OL,OR.
        spike, event_done : out std_logic_vector(9 downto 0);
        -- Membrane slice (6*j+5 downto 6*j) belongs to logical ID j.
        membranes : out std_logic_vector(59 downto 0);
        -- LFSR slice (LFSR_BITS*j+LFSR_BITS-1 downto LFSR_BITS*j) is node j.
        lfsr_states : out std_logic_vector(10*LFSR_BITS-1 downto 0);
        leak_tick : out std_logic
    );
end entity;

architecture rtl of diana_localisation_bank is
    type index_array is array(natural range <>) of natural;
    -- Inverse of physical destination -> logical ID [8,2,3,4,7,6,5,9].
    constant NODE_PAIR : index_array(2 to 9) := (1,2,3,6,5,4,0,7);
    signal valid, exc, inh : std_logic_vector(9 downto 0);
    signal tick : std_logic;
    function node_threshold(j : natural) return positive is
    begin
        if j < 2 then return 3;
        elsif j < 8 then return 7;
        else return 2; end if;
    end function;
begin
    timer : entity work.diana_leak_timer
        generic map(PERIOD_CYCLES => LEAK_PERIOD_CYCLES,
                    PHASE_CYCLES => LEAK_PHASE_CYCLES)
        port map(clk => clk, rst => rst, leak_tick => tick);
    leak_tick <= tick;
    valid(1 downto 0) <= auditory_valid;
    exc(1 downto 0) <= "11";
    inh(1 downto 0) <= "00";
    destinations : for j in 2 to 9 generate
        valid(j) <= column_valid;
        exc(j) <= column_exc(NODE_PAIR(j));
        inh(j) <= column_inh(NODE_PAIR(j));
    end generate;
    nodes : for j in 0 to 9 generate
        constant SEED : positive := ((BASE_SEED + 7919*j - 1) mod (2**LFSR_BITS-1)) + 1;
        signal membrane : signed(5 downto 0);
    begin
        neuron : entity work.diana_event_neuron
            generic map(THRESHOLD => node_threshold(j), SYNAPTIC_GAIN => 2,
                        V_FLOOR => -16, LEAK_STEP => 1, LFSR_BITS => LFSR_BITS,
                        LFSR_SEED => std_logic_vector(to_unsigned(SEED,LFSR_BITS)),
                        RESULT_DELAY_CYCLES => RESULT_DELAY_CYCLES)
            port map(clk => clk, rst => rst, event_valid => valid(j),
                     exc => exc(j), inh => inh(j), leak_tick => tick,
                     event_done => event_done(j), spike => spike(j),
                     v_mem => membrane,
                     lfsr_state => lfsr_states(LFSR_BITS*j+LFSR_BITS-1 downto LFSR_BITS*j));
        membranes(6*j+5 downto 6*j) <= std_logic_vector(membrane);
    end generate;
end architecture;
