# Pine strategy -> MT5 EA (24 Dec 2026)
The trading part of a strategy file is translated by a program, not by hand; the runtime (`rt_*.mqh`) adds Pine's series, arrays, order
book and the MT5 trading. Work folder = a scratchpad copy with sister folders `v25/` (new25.txt = the Fractal v2.5 file) and `ob/`.
- `pineparse.py` parser, `pine2mq.py` translator (class T), `gen.py` parts + dead code removal, `mkea.py` + `eas.py` = the .mq5 (one
  config per EA: F = Fractal, O = OB + FVG), `obsrc.py` = the trading part cut out of the OB + FVG file (no drawings, no table).
- `bash go.sh O easim_o ea_ob.inc` = generate the EA + build it with a fake MT5 (`sim2.h`, `easim.cpp`), all compiler warnings on.
- `mkcore.py [O]` + `core_main.cpp` = only the strategy core; `dump.py` / `dumpob.py` = the strategy's own Pine run (Python);
  `cmpc.py 0 1 ./core_ob 'o*' dato` compares every order call and trade.
- `eas_suite.py exe "" W N` (env DD=dato for O) = the whole EA vs the strategy on every setting; `rs.py exe` = restarts and sleeps.
- `m1v.bin` = tools/data/gold_m1_utc.npz as records (int64 time, o h l c v as doubles).
- `v25/ind25b.py` = the v2.5 rules written again (on top of tools/sfs_test); `ob/` = the OB + FVG strategy's own Pine in Python.
- OrderFlow EA (config W): `ofsrc.py` writes of_src.txt (= the strategy, for `mkcore.py S` -> core_of) and of_src_ea.txt (stops rounded to the
  tick, rebuilt trades never reset the loss streak), `dumpof.py W N` = its own Pine run on 66 settings (datf/), `rsf.py` = restarts vs an
  uninterrupted EA run, `refz.py` = comparison without the trades that open at / beyond their stop (needs easim_wz: easim.cpp + ea_of.inc
  with the 'late' line, see the CLAUDE.md entry).
