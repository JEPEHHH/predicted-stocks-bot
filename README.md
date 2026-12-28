# SeinDrop Momentum - predicted-stocks-week-01

Trading bot for make.fun predicted-stocks-week-01 competition.

## Strategy
Simple momentum/liquidity strategy trading liquid US equities on predicted.gg.

## Setup
1. Place PREDICTED.json in the working directory
2. Set CT_API_KEY environment variable
3. Set COMMIT8 to the first 8 chars of the repo's HEAD commit
4. Run: python3 main.py

## Entry Point
main.py copies PREDICTED.json to /output/ and executes the trading strategy.
