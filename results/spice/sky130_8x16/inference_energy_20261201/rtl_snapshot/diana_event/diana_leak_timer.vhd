library ieee;
use ieee.std_logic_1164.all;

-- Clock enable only: this block never creates a derived clock.
entity diana_leak_timer is
    generic (
        PERIOD_CYCLES : positive := 31200;
        PHASE_CYCLES  : natural := 0
    );
    port (
        clk, rst : in std_logic;
        leak_tick : out std_logic
    );
end entity;

architecture rtl of diana_leak_timer is
    signal remaining : natural range 0 to PERIOD_CYCLES-1 := PHASE_CYCLES;
begin
    assert PHASE_CYCLES < PERIOD_CYCLES
        report "Leak phase must be smaller than period" severity failure;
    -- Phase zero means the first non-reset edge is a leak tick (model t=0).
    leak_tick <= '1' when rst = '0' and remaining = 0 else '0';
    process(clk)
    begin
        if rising_edge(clk) then
            if rst = '1' then remaining <= PHASE_CYCLES;
            elsif remaining = 0 then remaining <= PERIOD_CYCLES-1;
            else remaining <= remaining-1;
            end if;
        end if;
    end process;
end architecture;
