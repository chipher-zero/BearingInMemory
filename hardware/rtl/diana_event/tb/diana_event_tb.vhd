library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;
use std.env.all;

entity diana_event_tb is
    generic(VECTOR_FILE : string := "core.txt"; LFSR_BITS : positive := 16);
end entity;
architecture test of diana_event_tb is
    type integers is array(natural range <>) of integer;
    type words is array(natural range <>) of std_logic_vector(LFSR_BITS-1 downto 0);
    type potentials is array(natural range <>) of signed(5 downto 0);
    constant THRESHOLDS : integers := (3,7,2,31);
    constant GAINS : integers := (2,2,2,30);
    constant FLOORS : integers := (-16,-16,-16,-32);
    constant STEPS : integers := (1,1,1,31);
    constant SEEDS : integers := (7*2**(LFSR_BITS-3)-1,7*2**(LFSR_BITS-3),2**LFSR_BITS-1,1);
    signal clk : std_logic := '0';
    signal rst, valid, exc, inh, tick : std_logic := '0';
    signal v0, v3 : potentials(0 to 3);
    signal r0, r3 : words(0 to 3);
    signal d0,s0,d3,s3 : std_logic_vector(0 to 3);
    function bit_value(v : integer) return std_logic is
    begin
        if v = 0 then return '0'; else return '1'; end if;
    end function;
begin
    clk <= not clk after 10 ns;
    instances : for j in 0 to 3 generate
        immediate : entity work.diana_event_neuron
            generic map(THRESHOLD => THRESHOLDS(j), SYNAPTIC_GAIN => GAINS(j),
                        V_FLOOR => FLOORS(j), LEAK_STEP => STEPS(j),
                        LFSR_BITS => LFSR_BITS,
                        LFSR_SEED => std_logic_vector(to_unsigned(SEEDS(j),LFSR_BITS)),
                        RESULT_DELAY_CYCLES => 0)
            port map(clk,rst,valid,exc,inh,tick,d0(j),s0(j),v0(j),r0(j));
        delayed : entity work.diana_event_neuron
            generic map(THRESHOLD => THRESHOLDS(j), SYNAPTIC_GAIN => GAINS(j),
                        V_FLOOR => FLOORS(j), LEAK_STEP => STEPS(j),
                        LFSR_BITS => LFSR_BITS,
                        LFSR_SEED => std_logic_vector(to_unsigned(SEEDS(j),LFSR_BITS)),
                        RESULT_DELAY_CYCLES => 3)
            port map(clk,rst,valid,exc,inh,tick,d3(j),s3(j),v3(j),r3(j));
    end generate;
    process
        file vectors : text open read_mode is VECTOR_FILE;
        variable row : line;
        variable x, v, r, ed0, es0, ed3, es3 : integer;
        variable cycle : natural := 0;
    begin
        while not endfile(vectors) loop
            wait until falling_edge(clk);
            readline(vectors,row);
            read(row,x); rst <= bit_value(x);
            read(row,x); valid <= bit_value(x);
            read(row,x); exc <= bit_value(x);
            read(row,x); inh <= bit_value(x);
            read(row,x); tick <= bit_value(x);
            wait until rising_edge(clk);
            wait for 1 ns;
            for j in 0 to 3 loop
                read(row,v); read(row,r); read(row,ed0); read(row,es0);
                read(row,ed3); read(row,es3);
                assert to_integer(v0(j)) = v and to_integer(v3(j)) = v
                    report "Membrane mismatch cycle " & integer'image(cycle) &
                           " node " & integer'image(j) severity failure;
                assert to_integer(unsigned(r0(j))) = r and to_integer(unsigned(r3(j))) = r
                    report "LFSR mismatch cycle " & integer'image(cycle) severity failure;
                assert d0(j)=bit_value(ed0) and s0(j)=bit_value(es0) and
                       d3(j)=bit_value(ed3) and s3(j)=bit_value(es3)
                    report "Result mismatch cycle " & integer'image(cycle) severity failure;
            end loop;
            cycle := cycle+1;
        end loop;
        report "PASS core differential vectors: " & integer'image(cycle);
        stop;
        wait;
    end process;
end architecture;
