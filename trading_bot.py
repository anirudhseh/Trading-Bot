# trading_bot.py
import os
import logging
from datetime import datetime
from binance import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException
import argparse
import sys

class BasicBot:
    def __init__(self, api_key, api_secret, testnet=True):
        """
        Initialize the trading bot with Binance API credentials
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.testnet = testnet
        
        # Setup logging
        self.setup_logging()
        
        try:
            self.client = Client(api_key, api_secret, testnet=testnet)
            self.logger.info("✅ Binance client initialized successfully")
        except Exception as e:
            self.logger.error(f"❌ Failed to initialize Binance client: {e}")
            raise
    
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('trading_bot.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def validate_symbol(self, symbol):
        """Validate if the trading symbol exists"""
        try:
            exchange_info = self.client.futures_exchange_info()
            valid_symbols = [s['symbol'] for s in exchange_info['symbols']]
            return symbol.upper() in valid_symbols
        except Exception as e:
            self.logger.error(f"Error validating symbol: {e}")
            return False
    
    def validate_quantity(self, quantity):
        """Validate quantity is positive number"""
        try:
            qty = float(quantity)
            return qty > 0
        except ValueError:
            return False
    
    def place_market_order(self, symbol, side, quantity):
        """
        Place a market order
        """
        try:
            self.logger.info(f"Placing MARKET order: {side} {quantity} {symbol}")
            
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type=Client.FUTURE_ORDER_TYPE_MARKET,
                quantity=quantity
            )
            
            self.logger.info(f"✅ Market order placed successfully: {order}")
            return order
            
        except BinanceAPIException as e:
            self.logger.error(f"❌ Binance API Error: {e}")
            return None
        except BinanceOrderException as e:
            self.logger.error(f"❌ Binance Order Error: {e}")
            return None
        except Exception as e:
            self.logger.error(f"❌ Unexpected error: {e}")
            return None
    
    def place_limit_order(self, symbol, side, quantity, price):
        """
        Place a limit order
        """
        try:
            self.logger.info(f"Placing LIMIT order: {side} {quantity} {symbol} @ {price}")
            
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type=Client.FUTURE_ORDER_TYPE_LIMIT,
                quantity=quantity,
                price=price,
                timeInForce=Client.TIME_IN_FORCE_GTC
            )
            
            self.logger.info(f"✅ Limit order placed successfully: {order}")
            return order
            
        except BinanceAPIException as e:
            self.logger.error(f"❌ Binance API Error: {e}")
            return None
        except BinanceOrderException as e:
            self.logger.error(f"❌ Binance Order Error: {e}")
            return None
        except Exception as e:
            self.logger.error(f"❌ Unexpected error: {e}")
            return None

def main():
    """Main function to handle command line interface"""
    parser = argparse.ArgumentParser(description='Binance Futures Trading Bot')
    
    # Required arguments
    parser.add_argument('--api-key', required=True, help='Binance API Key')
    parser.add_argument('--api-secret', required=True, help='Binance API Secret')
    parser.add_argument('--symbol', required=True, help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('--side', required=True, choices=['BUY', 'SELL'], help='Order side')
    parser.add_argument('--quantity', required=True, type=float, help='Order quantity')
    
    # Optional arguments
    parser.add_argument('--order-type', required=True, choices=['MARKET', 'LIMIT'], 
                       help='Order type')
    parser.add_argument('--price', type=float, help='Price for limit orders')
    
    args = parser.parse_args()
    
    # Initialize bot
    try:
        bot = BasicBot(args.api_key, args.api_secret, testnet=True)
    except Exception as e:
        print(f"Failed to initialize bot: {e}")
        return
    
    # Validate inputs
    if not bot.validate_symbol(args.symbol):
        print(f"❌ Invalid symbol: {args.symbol}")
        return
    
    if not bot.validate_quantity(args.quantity):
        print("❌ Quantity must be a positive number")
        return
    
    # Place order based on type
    if args.order_type == 'MARKET':
        order = bot.place_market_order(args.symbol, args.side, args.quantity)
    
    elif args.order_type == 'LIMIT':
        if not args.price:
            print("❌ Price is required for limit orders")
            return
        if not bot.validate_quantity(args.price):
            print("❌ Price must be a positive number")
            return
        order = bot.place_limit_order(args.symbol, args.side, args.quantity, args.price)
    
    # Display results
    if order:
        print("\n" + "="*50)
        print("✅ ORDER PLACED SUCCESSFULLY")
        print("="*50)
        print(f"Order ID: {order['orderId']}")
        print(f"Symbol: {order['symbol']}")
        print(f"Side: {order['side']}")
        print(f"Type: {order['type']}")
        print(f"Quantity: {order['origQty']}")
        if 'price' in order:
            print(f"Price: {order['price']}")
        print(f"Status: {order['status']}")
        print("="*50)
    else:
        print("❌ Failed to place order. Check logs for details.")

if __name__ == "__main__":
    main()
