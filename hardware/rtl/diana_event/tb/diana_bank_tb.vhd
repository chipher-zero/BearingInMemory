library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;
use std.env.all;

entity diana_bank_tb is
    generic(VECTOR_FILE : string := "bank.txt"; LFSR_BITS : positive := 16);
end entity;
architecture test of diana_bank_tb is
    type flat_words is array(0 to 1) of std_logic_vector(10*LFSR_BITS-1 downto 0);
    type flat_membranes is array(0 to 1) of std_logic_vector(59 downto 0);
    type flags is array(0 to 1) of std_logic_vector(9 downto 0);
    signal clk : std_logic := '0';
    signal rst, column_valid : std_logic := '0';
    signal av : std_logic_vector(1 downto 0) := "00";
    signal exc, inh : std_logic_vector(7 downto 0) := (others => '0');
    signal spikes, done : flags;
    signal membranes : flat_membranes;
    signal random_words : flat_words;
    signal tick : std_logic_vector(0 to 1);
    function bit_value(v : integer) return std_logic is
    begin
        if v = 0 then return '0'; else return '1'; end if;
    end function;
begin
    clk <= not clk after 10 ns;
    instances : for b in 0 to 1 generate
        bank : entity work.diana_localisation_bank
            generic map(LEAK_PHASE_CYCLES => b*17, LFSR_BITS => LFSR_BITS)
            port map(clk,rst,av,column_valid,exc,inh,spikes(b),done(b),
                     membranes(b),random_words(b),tick(b));
    end generate;
    process
        file vectors : text open read_mode is VECTOR_FILE;
        variable row : line;
        variable x, v, r, ed, es, et : integer;
        variable cycle : natural := 0;
    begin
        while not endfile(vectors) loop
            wait until falling_edge(clk);
            readline(vectors,row);
            read(row,x); rst <= bit_value(x);
            read(row,x); av <= std_logic_vector(to_unsigned(x,2));
            read(row,x); column_valid <= bit_value(x);
            read(row,x); exc <= std_logic_vector(to_unsigned(x,8));
            read(row,x); inh <= std_logic_vector(to_unsigned(x,8));
            -- Timer enable is sampled at the same accepting edge as the cores.
            wait until rising_edge(clk);
            for b in 0 to 1 loop
                read(row,et);
                assert tick(b) = bit_value(et)
                    report "Timer mismatch cycle " & integer'image(cycle) severity failure;
            end loop;
            wait for 1 ns;
            for b in 0 to 1 loop
                for j in 0 to 9 loop
                    read(row,v); read(row,r); read(row,ed); read(row,es);
                    assert to_integer(signed(membranes(b)(6*j+5 downto 6*j))) = v
                        report "Bank membrane mismatch cycle " & integer'image(cycle) &
                               " node " & integer'image(j) severity failure;
                    assert to_integer(unsigned(random_words(b)(LFSR_BITS*j+LFSR_BITS-1 downto LFSR_BITS*j))) = r
                        report "Bank seed/routing mismatch cycle " & integer'image(cycle) severity failure;
                    assert done(b)(j)=bit_value(ed) and spikes(b)(j)=bit_value(es)
                        report "Bank result mismatch cycle " & integer'image(cycle) severity failure;
                end loop;
            end loop;
            cycle := cycle+1;
        end loop;
        report "PASS bank differential vectors: " & integer'image(cycle);
        stop;
        wait;
    end process;
end architecture;
