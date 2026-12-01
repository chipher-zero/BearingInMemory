library ieee; use ieee.std_logic_1164.all; package test_matrix_pkg is
type rows_t is array(0 to 7) of std_logic_vector(7 downto 0);
constant MATRIX_EXC:rows_t:=(x"39",x"20",x"44",x"18",x"18",x"22",x"04",x"9C");
constant MATRIX_INH:rows_t:=(x"02",x"4B",x"13",x"21",x"84",x"C8",x"D2",x"40");
end package;
