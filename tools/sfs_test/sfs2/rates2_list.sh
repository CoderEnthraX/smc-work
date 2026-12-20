# rates2_list.sh - the trade-frequency runs reported to the user (default settings unless named)
python3 rates2.py 900 2021-01-04 135890 '{}' '15m chart, default'
python3 rates2.py 3600 2021-01-04 33999 '{}' '1h chart, default'
python3 rates2.py 14400 2021-01-11 9000 '{}' '4h chart, default'
python3 rates2.py 86400 2021-01-11 1500 '{}' '1D chart, default'
python3 rates2.py 300 2025-01-06 123700 '{}' '5m chart, default'
python3 rates2.py 60 2025-10-06 352000 '{"iLegTf":"15m"}' '1m chart, leg 15m'
python3 rates2.py 60 2025-10-06 352000 '{"iLegTf":"5m"}' '1m chart, leg 5m'
python3 rates2.py 300 2025-01-06 123700 '{"iLegTf":"15m"}' '5m chart, leg 15m'
python3 rates2.py 900 2021-01-04 135890 '{"iLegTf":"1h"}' '15m chart, leg 1h'
python3 rates2.py 60 2025-10-06 352000 '{}' '1m chart, leg 1m (Chart)'
# without lower-timeframe candles (TradingView gives them only for the last ~100k intrabars; older history looks like this)
IBL=0 python3 rates2.py 900 2021-01-04 135890 '{}' '15m chart, default, NO lower-tf candles'
IBL=0 python3 rates2.py 300 2025-01-06 123700 '{}' '5m chart, default, NO lower-tf candles'
