# Binance Futures Testnet Bot — Project Notes

## Goal
A minimal paper-trading bot for Binance USDT-M futures on the **testnet only**.
It trades BTCUSDT with fake testnet funds so the strategy can be practiced
without risking real money.

## Strategy
- Pair: BTCUSDT, timeframe: 15m klines
- Signal: dual simple moving average crossover — fast SMA(7) vs slow SMA(25)
- Golden cross (fast crosses above slow) opens a long position
- Death cross (fast crosses below slow) closes the position
- One position at a time, fixed size 0.001 BTC, leverage 1x
- Risk controls: stop-loss 1%, take-profit 2% from entry

## Safety rules
- The bot hard-codes the testnet host `testnet.binancefuture.com` and refuses
  to run against the live API (`fapi.binance.com`).
- API keys come from environment variables only, never from source code.
- Dry-run mode is the default: with no keys the bot fetches real market data,
  computes signals, and logs the orders it *would* place.

## Status
Public repo at github.com/jackvxeol/binance-futures-testnet-bot, MIT licensed.
Verified against real testnet data; the first dry-run returned HOLD on a
death-cross signal with no open position. Live trading will need a server in
Dubai later, because the current VM's US IP is blocked by live Binance.
