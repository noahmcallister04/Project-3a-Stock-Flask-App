"""
Stock Data Visualizer - Flask Web Application
"""

from flask import Flask, render_template, request, jsonify
from model import AlphaVantageAPI, StockData, validate_date_format, validate_date_range
import json
import csv

app = Flask(__name__)

# S&P 500 stock symbols
def load_stock_symbols_from_csv(csv_file='stocks.csv'):
    symbols = []
    try:
        with open(csv_file, 'r') as file:
            csv_reader = csv.DictReader(file)
            for row in csv_reader:
                symbols.append(row['Symbol'])
        return symbols
    except FileNotFoundError:
        print(f"Warning: {csv_file} not found. Using empty symbol list.")
        return []
    except Exception as e:
        print(f"Error loading symbols from CSV: {e}")
        return []

# Load stock symbols from CSV file
SP500_SYMBOLS = load_stock_symbols_from_csv()

@app.route('/')
def index():
    """Render the main page with the form"""
    return render_template('index.html', symbols=sorted(SP500_SYMBOLS))

@app.route('/generate_chart', methods=['POST'])
def generate_chart():
    """Handle form submission and generate chart data"""
    try:
        # Get form data
        symbol = request.form.get('symbol')
        chart_type = int(request.form.get('chart_type'))
        time_series = int(request.form.get('time_series'))
        start_date_str = request.form.get('start_date')
        end_date_str = request.form.get('end_date')
        
        # Validate dates
        start_date = validate_date_format(start_date_str)
        if not start_date:
            return jsonify({
                'success': False,
                'error': 'Invalid start date format. Please use YYYY-MM-DD.'
            })
        
        end_date = validate_date_format(end_date_str)
        if not end_date:
            return jsonify({
                'success': False,
                'error': 'Invalid end date format. Please use YYYY-MM-DD.'
            })
        
        # Validate date range
        if not validate_date_range(start_date, end_date):
            return jsonify({
                'success': False,
                'error': 'End date must be after or equal to start date.'
            })
        
        # Fetch data from API
        api = AlphaVantageAPI()
        raw_data = api.fetch_stock_data(symbol, time_series)
        
        if not raw_data:
            return jsonify({
                'success': False,
                'error': 'Failed to fetch stock data. Please check your API key and try again.'
            })
        
        # Process data
        stock_data = StockData(symbol, raw_data, time_series)
        filtered_data = stock_data.filter_by_date_range(start_date, end_date)
        
        if not filtered_data:
            return jsonify({
                'success': False,
                'error': f'No data found for {symbol} in the specified date range.'
            })
        
        formatted_data = stock_data.get_formatted_data()
        
        if not formatted_data:
            return jsonify({
                'success': False,
                'error': 'Failed to format stock data.'
            })
        
        # Return success with chart data
        return jsonify({
            'success': True,
            'data': formatted_data,
            'symbol': symbol,
            'chart_type': 'bar' if chart_type == 1 else 'line',
            'start_date': start_date_str,
            'end_date': end_date_str,
            'data_points': len(formatted_data['dates'])
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'An unexpected error occurred: {str(e)}'
        })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
