from flask import Flask, render_template, request, jsonify
from flask_bootstrap import Bootstrap
from jobspy import scrape_jobs
import pandas as pd

app = Flask(__name__)
Bootstrap(app)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search', methods=['POST'])
def search():
    data = request.get_json()
    
    try:
        jobs = scrape_jobs(
            site_name=data.get('sites', ["indeed", "linkedin"]),
            search_term=data.get('search_term'),
            location=data.get('location'),
            results_wanted=data.get('results_wanted', 10),
            hours_old=data.get('hours_old', 24)
        )
        
        return jsonify({
            'status': 'success',
            'data': jobs.to_dict('records')
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)