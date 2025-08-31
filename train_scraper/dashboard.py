#!/usr/bin/env python3
"""
Web Dashboard for Train Data Scraper

A real-time monitoring and visualization dashboard for the train scraper.
"""

import os
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from flask import Flask, render_template, jsonify, request, send_from_directory
import threading
import psutil
import plotly
import plotly.graph_objects as go
from plotly.utils import PlotlyJSONEncoder


class DashboardApp:
    """Flask-based dashboard for train scraper monitoring"""

    def __init__(self):
        self.app = Flask(__name__,
                        template_folder=str(Path(__file__).parent / 'templates'),
                        static_folder=str(Path(__file__).parent / 'static'))

        self.setup_routes()
        self.stats = {
            'total_trains': 0,
            'processed': 0,
            'successful': 0,
            'failed': 0,
            'start_time': datetime.now()
        }

    def setup_routes(self):
        """Setup Flask routes"""

        @self.app.route('/')
        def index():
            """Main dashboard page"""
            return render_template('index.html')

        @self.app.route('/api/stats')
        def get_stats():
            """Get current statistics"""
            # Update with real data from scraper
            stats = self._get_current_stats()
            return jsonify(stats)

        @self.app.route('/api/trains')
        def get_trains():
            """Get list of processed trains"""
            trains = self._get_processed_trains()
            return jsonify(trains)

        @self.app.route('/api/train/<train_no>')
        def get_train_details(train_no):
            """Get detailed information for a specific train"""
            details = self._get_train_details(train_no)
            return jsonify(details)

        @self.app.route('/api/charts/delays')
        def get_delay_chart():
            """Get delay distribution chart data"""
            chart_data = self._generate_delay_chart()
            return jsonify(chart_data)

        @self.app.route('/api/charts/progress')
        def get_progress_chart():
            """Get progress chart data"""
            chart_data = self._generate_progress_chart()
            return jsonify(chart_data)

        @self.app.route('/api/system')
        def get_system_info():
            """Get system resource information"""
            info = self._get_system_info()
            return jsonify(info)

        @self.app.route('/scrape/<train_no>', methods=['POST'])
        def trigger_scrape(train_no):
            """Trigger scraping for a specific train"""
            result = self._trigger_train_scrape(train_no)
            return jsonify(result)

    def _get_current_stats(self):
        """Get current scraping statistics"""
        # In a real implementation, this would read from a shared stats file
        # or database that's updated by the scraper processes

        # For demo, return mock data
        base_stats = {
            'total_trains': 10327,
            'processed': 1250,
            'successful': 1180,
            'failed': 70,
            'in_progress': 12,
            'success_rate': 94.4,
            'average_response_time': 1.8,
            'start_time': self.stats['start_time'].isoformat(),
            'elapsed_time': str(datetime.now() - self.stats['start_time']).split('.')[0]
        }

        return base_stats

    def _get_processed_trains(self):
        """Get list of processed trains"""
        # In real implementation, read from database or processed files
        trains = [
            {
                'train_no': '01139',
                'name': 'NGP MAO SPECIAL',
                'status': 'completed',
                'stations': 26,
                'last_updated': '2025-08-31T17:27:16',
                'delay_avg': 21.2
            },
            {
                'train_no': '01039',
                'name': 'SAMPLE TRAIN',
                'status': 'completed',
                'stations': 22,
                'last_updated': '2025-08-31T17:25:10',
                'delay_avg': 15.8
            }
        ]
        return trains

    def _get_train_details(self, train_no):
        """Get detailed information for a train"""
        # In real implementation, load from processed JSON file
        try:
            data_file = Path(__file__).parent / 'data' / 'output' / f'test_{train_no}_result.json'
            if data_file.exists():
                with open(data_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            pass

        # Return mock data for demo
        return {
            'train_info': {
                'train_number': train_no,
                'train_name': f'TRAIN {train_no}',
                'journey_date': '2025-08-31'
            },
            'route': [
                {
                    'station_name': 'SOURCE STATION',
                    'station_code': 'SRC',
                    'platform': 'PF 1',
                    'scheduled_departure': '10:00',
                    'delay_minutes': 5
                },
                {
                    'station_name': 'DESTINATION STATION',
                    'station_code': 'DST',
                    'platform': 'PF 2',
                    'scheduled_arrival': '18:00',
                    'delay_minutes': 15
                }
            ]
        }

    def _generate_delay_chart(self):
        """Generate delay distribution chart"""
        # Mock delay data for visualization
        delays = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60]
        counts = [120, 95, 80, 65, 45, 35, 25, 15, 10, 5, 3]

        fig = go.Figure(data=[
            go.Bar(x=delays, y=counts, name='Delay Distribution')
        ])

        fig.update_layout(
            title='Train Delay Distribution (minutes)',
            xaxis_title='Delay (minutes)',
            yaxis_title='Number of Trains'
        )

        return json.loads(json.dumps(fig, cls=PlotlyJSONEncoder))

    def _generate_progress_chart(self):
        """Generate progress chart"""
        times = ['08:00', '10:00', '12:00', '14:00', '16:00', '18:00']
        processed = [200, 450, 720, 980, 1150, 1250]

        fig = go.Figure(data=[
            go.Scatter(x=times, y=processed, mode='lines+markers', name='Processed Trains')
        ])

        fig.update_layout(
            title='Scraping Progress Over Time',
            xaxis_title='Time',
            yaxis_title='Trains Processed'
        )

        return json.loads(json.dumps(fig, cls=PlotlyJSONEncoder))

    def _get_system_info(self):
        """Get system resource information"""
        return {
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent,
            'memory_used': psutil.virtual_memory().used / (1024**3),  # GB
            'memory_total': psutil.virtual_memory().total / (1024**3),  # GB
            'disk_usage': psutil.disk_usage('/').percent,
            'network_connections': len(psutil.net_connections())
        }

    def _trigger_train_scrape(self, train_no):
        """Trigger scraping for a specific train"""
        # In real implementation, this would start a scraping job
        # For demo, just return success
        return {
            'success': True,
            'train_no': train_no,
            'message': f'Scraping triggered for train {train_no}',
            'job_id': f'job_{int(time.time())}'
        }

    def run(self, host='0.0.0.0', port=8080, debug=True):
        """Run the dashboard server"""
        print(f"🚂 Starting Train Scraper Dashboard...")
        print(f"📊 Dashboard: http://{host}:{port}")
        print(f"📈 API: http://{host}:{port}/api/stats")

        self.app.run(host=host, port=port, debug=debug)


# Create templates directory and basic HTML template
def create_templates():
    """Create basic HTML templates for the dashboard"""
    templates_dir = Path(__file__).parent / 'templates'
    templates_dir.mkdir(exist_ok=True)

    # Create basic index.html template
    index_html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🚂 Train Data Scraper Dashboard</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        .metric-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 10px;
            padding: 20px;
            color: white;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        .status-success { color: #10b981; }
        .status-error { color: #ef4444; }
        .status-warning { color: #f59e0b; }
    </style>
</head>
<body class="bg-gray-100">
    <div class="container mx-auto px-4 py-8">
        <header class="text-center mb-8">
            <h1 class="text-4xl font-bold text-gray-800 mb-2">
                🚂 Train Data Scraper Dashboard
            </h1>
            <p class="text-gray-600">Real-time monitoring and analytics</p>
        </header>

        <!-- Statistics Cards -->
        <div id="stats-container" class="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <!-- Cards will be populated by JavaScript -->
        </div>

        <!-- Charts Section -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
            <div class="bg-white p-6 rounded-lg shadow-md">
                <h3 class="text-xl font-semibold mb-4">Delay Distribution</h3>
                <div id="delay-chart" class="h-64"></div>
            </div>
            <div class="bg-white p-6 rounded-lg shadow-md">
                <h3 class="text-xl font-semibold mb-4">Progress Over Time</h3>
                <div id="progress-chart" class="h-64"></div>
            </div>
        </div>

        <!-- Recent Trains Table -->
        <div class="bg-white p-6 rounded-lg shadow-md">
            <h3 class="text-xl font-semibold mb-4">Recent Trains</h3>
            <div class="overflow-x-auto">
                <table class="min-w-full table-auto" id="trains-table">
                    <thead>
                        <tr class="bg-gray-50">
                            <th class="px-4 py-2 text-left">Train No</th>
                            <th class="px-4 py-2 text-left">Name</th>
                            <th class="px-4 py-2 text-left">Stations</th>
                            <th class="px-4 py-2 text-left">Status</th>
                            <th class="px-4 py-2 text-left">Avg Delay</th>
                        </tr>
                    </thead>
                    <tbody id="trains-tbody">
                        <!-- Table rows will be populated by JavaScript -->
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <script>
        // Update dashboard data every 5 seconds
        async function updateDashboard() {
            try {
                // Update statistics
                const statsResponse = await fetch('/api/stats');
                const stats = await statsResponse.json();
                updateStatsCards(stats);

                // Update charts
                const delayResponse = await fetch('/api/charts/delays');
                const delayData = await delayResponse.json();
                Plotly.newPlot('delay-chart', delayData.data, delayData.layout);

                const progressResponse = await fetch('/api/charts/progress');
                const progressData = await progressResponse.json();
                Plotly.newPlot('progress-chart', progressData.data, progressData.layout);

                // Update trains table
                const trainsResponse = await fetch('/api/trains');
                const trains = await trainsResponse.json();
                updateTrainsTable(trains);

            } catch (error) {
                console.error('Error updating dashboard:', error);
            }
        }

        function updateStatsCards(stats) {
            const container = document.getElementById('stats-container');
            container.innerHTML = `
                <div class="metric-card">
                    <h3 class="text-lg font-semibold">Total Trains</h3>
                    <p class="text-2xl font-bold">${stats.total_trains.toLocaleString()}</p>
                </div>
                <div class="metric-card">
                    <h3 class="text-lg font-semibold">Processed</h3>
                    <p class="text-2xl font-bold">${stats.processed.toLocaleString()}</p>
                </div>
                <div class="metric-card">
                    <h3 class="text-lg font-semibold">Success Rate</h3>
                    <p class="text-2xl font-bold">${stats.success_rate}%</p>
                </div>
                <div class="metric-card">
                    <h3 class="text-lg font-semibold">Avg Response</h3>
                    <p class="text-2xl font-bold">${stats.average_response_time}s</p>
                </div>
            `;
        }

        function updateTrainsTable(trains) {
            const tbody = document.getElementById('trains-tbody');
            tbody.innerHTML = trains.map(train => `
                <tr class="border-b">
                    <td class="px-4 py-2">${train.train_no}</td>
                    <td class="px-4 py-2">${train.name}</td>
                    <td class="px-4 py-2">${train.stations}</td>
                    <td class="px-4 py-2">
                        <span class="px-2 py-1 rounded text-xs ${
                            train.status === 'completed' ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'
                        }">${train.status}</span>
                    </td>
                    <td class="px-4 py-2">${train.delay_avg} min</td>
                </tr>
            `).join('');
        }

        // Initial load
        updateDashboard();

        // Update every 5 seconds
        setInterval(updateDashboard, 5000);
    </script>
</body>
</html>
    """

    with open(templates_dir / 'index.html', 'w') as f:
        f.write(index_html)

    print("✅ Dashboard templates created")


def main():
    """Run the dashboard"""
    # Create templates if they don't exist
    create_templates()

    # Create and run dashboard
    dashboard = DashboardApp()
    dashboard.run()


if __name__ == "__main__":
    main()
