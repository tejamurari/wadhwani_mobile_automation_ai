"""
Advanced Reporting Utilities for Test Automation Framework

This module provides comprehensive reporting capabilities including dashboard generation,
visual analytics, trend analysis, and integration with multiple reporting tools.
"""

import os
import json
import sqlite3
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from jinja2 import Template, Environment, FileSystemLoader
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
from loguru import logger
from src.core.config_manager import ConfigManager


@dataclass
class TestResult:
    """Data class for test result information."""
    test_id: str
    test_name: str
    class_name: str
    status: str  # passed, failed, skipped, error
    duration: float
    timestamp: datetime
    browser: str
    environment: str
    error_message: Optional[str] = None
    screenshot_path: Optional[str] = None
    video_path: Optional[str] = None
    trace_path: Optional[str] = None


@dataclass
class TestSuiteResult:
    """Data class for test suite result information."""
    suite_name: str
    total_tests: int
    passed: int
    failed: int
    skipped: int
    errors: int
    duration: float
    timestamp: datetime
    test_results: List[TestResult]


class DatabaseManager:
    """Manages test results database operations."""

    def __init__(self, db_path: str = None):
        """Initialize database manager."""
        self.db_path = db_path or ConfigManager.get('reporting.database_path', 'reports/test_results.db')
        self._ensure_database()

    def _ensure_database(self):
        """Ensure database and tables exist."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS test_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    test_id TEXT NOT NULL,
                    test_name TEXT NOT NULL,
                    class_name TEXT NOT NULL,
                    status TEXT NOT NULL,
                    duration REAL NOT NULL,
                    timestamp TEXT NOT NULL,
                    browser TEXT NOT NULL,
                    environment TEXT NOT NULL,
                    error_message TEXT,
                    screenshot_path TEXT,
                    video_path TEXT,
                    trace_path TEXT
                )
            ''')

            conn.execute('''
                CREATE TABLE IF NOT EXISTS test_suites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    suite_name TEXT NOT NULL,
                    total_tests INTEGER NOT NULL,
                    passed INTEGER NOT NULL,
                    failed INTEGER NOT NULL,
                    skipped INTEGER NOT NULL,
                    errors INTEGER NOT NULL,
                    duration REAL NOT NULL,
                    timestamp TEXT NOT NULL
                )
            ''')

            conn.execute('''
                CREATE INDEX IF NOT EXISTS idx_test_timestamp ON test_results(timestamp)
            ''')

            conn.execute('''
                CREATE INDEX IF NOT EXISTS idx_suite_timestamp ON test_suites(timestamp)
            ''')

    def save_test_result(self, result: TestResult):
        """Save individual test result."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                INSERT INTO test_results
                (test_id, test_name, class_name, status, duration, timestamp,
                 browser, environment, error_message, screenshot_path, video_path, trace_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                result.test_id, result.test_name, result.class_name,
                result.status, result.duration, result.timestamp.isoformat(),
                result.browser, result.environment, result.error_message,
                result.screenshot_path, result.video_path, result.trace_path
            ))

    def save_test_suite_result(self, suite_result: TestSuiteResult):
        """Save test suite result."""
        with sqlite3.connect(self.db_path) as conn:
            # Save suite summary
            conn.execute('''
                INSERT INTO test_suites
                (suite_name, total_tests, passed, failed, skipped, errors, duration, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                suite_result.suite_name, suite_result.total_tests,
                suite_result.passed, suite_result.failed, suite_result.skipped,
                suite_result.errors, suite_result.duration, suite_result.timestamp.isoformat()
            ))

            # Save individual test results
            for test_result in suite_result.test_results:
                self.save_test_result(test_result)

    def get_test_results(self, days_back: int = 30, limit: int = 1000) -> List[TestResult]:
        """Get test results from database."""
        cutoff_date = datetime.now() - timedelta(days=days_back)

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute('''
                SELECT * FROM test_results
                WHERE timestamp >= ?
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (cutoff_date.isoformat(), limit))

            results = []
            for row in cursor.fetchall():
                result = TestResult(
                    test_id=row[1], test_name=row[2], class_name=row[3],
                    status=row[4], duration=row[5],
                    timestamp=datetime.fromisoformat(row[6]),
                    browser=row[7], environment=row[8],
                    error_message=row[9], screenshot_path=row[10],
                    video_path=row[11], trace_path=row[12]
                )
                results.append(result)

            return results

    def get_test_suite_results(self, days_back: int = 30) -> List[TestSuiteResult]:
        """Get test suite results from database."""
        cutoff_date = datetime.now() - timedelta(days=days_back)

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute('''
                SELECT * FROM test_suites
                WHERE timestamp >= ?
                ORDER BY timestamp DESC
            ''', (cutoff_date.isoformat(),))

            results = []
            for row in cursor.fetchall():
                suite_result = TestSuiteResult(
                    suite_name=row[1], total_tests=row[2], passed=row[3],
                    failed=row[4], skipped=row[5], errors=row[6],
                    duration=row[7], timestamp=datetime.fromisoformat(row[8]),
                    test_results=[]  # Populated separately if needed
                )
                results.append(suite_result)

            return results


class TrendAnalyzer:
    """Analyzes test execution trends and patterns."""

    def __init__(self, db_manager: DatabaseManager):
        """Initialize trend analyzer."""
        self.db_manager = db_manager

    def get_success_rate_trend(self, days_back: int = 30) -> pd.DataFrame:
        """Get success rate trend over time."""
        test_results = self.db_manager.get_test_results(days_back=days_back)

        if not test_results:
            return pd.DataFrame()

        # Convert to DataFrame
        data = []
        for result in test_results:
            data.append({
                'date': result.timestamp.date(),
                'status': result.status,
                'browser': result.browser,
                'environment': result.environment
            })

        df = pd.DataFrame(data)

        # Calculate daily success rates
        daily_stats = df.groupby('date').agg({
            'status': ['count', lambda x: (x == 'passed').sum()]
        }).round(2)

        daily_stats.columns = ['total_tests', 'passed_tests']
        daily_stats['success_rate'] = (daily_stats['passed_tests'] / daily_stats['total_tests'] * 100).round(2)
        daily_stats['date'] = daily_stats.index

        return daily_stats.reset_index(drop=True)

    def get_browser_performance(self, days_back: int = 30) -> pd.DataFrame:
        """Get browser-wise test performance."""
        test_results = self.db_manager.get_test_results(days_back=days_back)

        if not test_results:
            return pd.DataFrame()

        data = []
        for result in test_results:
            data.append({
                'browser': result.browser,
                'status': result.status,
                'duration': result.duration
            })

        df = pd.DataFrame(data)

        browser_stats = df.groupby('browser').agg({
            'status': ['count', lambda x: (x == 'passed').sum(), lambda x: (x == 'failed').sum()],
            'duration': 'mean'
        }).round(2)

        browser_stats.columns = ['total_tests', 'passed_tests', 'failed_tests', 'avg_duration']
        browser_stats['success_rate'] = (browser_stats['passed_tests'] / browser_stats['total_tests'] * 100).round(2)
        browser_stats['browser'] = browser_stats.index

        return browser_stats.reset_index(drop=True)

    def get_flaky_tests(self, days_back: int = 30, min_runs: int = 5) -> pd.DataFrame:
        """Identify flaky tests that have both passes and failures."""
        test_results = self.db_manager.get_test_results(days_back=days_back)

        if not test_results:
            return pd.DataFrame()

        data = []
        for result in test_results:
            data.append({
                'test_name': result.test_name,
                'class_name': result.class_name,
                'status': result.status
            })

        df = pd.DataFrame(data)

        # Group by test and calculate stats
        test_stats = df.groupby(['class_name', 'test_name']).agg({
            'status': ['count', lambda x: (x == 'passed').sum(), lambda x: (x == 'failed').sum()]
        })

        test_stats.columns = ['total_runs', 'passed_runs', 'failed_runs']

        # Filter for tests with minimum runs and both passes and failures
        flaky_tests = test_stats[
            (test_stats['total_runs'] >= min_runs) &
            (test_stats['passed_runs'] > 0) &
            (test_stats['failed_runs'] > 0)
        ]

        flaky_tests['flaky_rate'] = (flaky_tests['failed_runs'] / flaky_tests['total_runs'] * 100).round(2)
        flaky_tests = flaky_tests.sort_values('flaky_rate', ascending=False)

        return flaky_tests.reset_index()

    def get_duration_trends(self, days_back: int = 30) -> pd.DataFrame:
        """Get test execution duration trends."""
        test_results = self.db_manager.get_test_results(days_back=days_back)

        if not test_results:
            return pd.DataFrame()

        data = []
        for result in test_results:
            data.append({
                'date': result.timestamp.date(),
                'duration': result.duration,
                'browser': result.browser,
                'status': result.status
            })

        df = pd.DataFrame(data)

        daily_duration = df.groupby('date').agg({
            'duration': ['mean', 'median', 'std', 'min', 'max']
        }).round(2)

        daily_duration.columns = ['avg_duration', 'median_duration', 'std_duration', 'min_duration', 'max_duration']
        daily_duration['date'] = daily_duration.index

        return daily_duration.reset_index(drop=True)


class DashboardGenerator:
    """Generates interactive dashboards and reports."""

    def __init__(self, db_manager: DatabaseManager, trend_analyzer: TrendAnalyzer):
        """Initialize dashboard generator."""
        self.db_manager = db_manager
        self.trend_analyzer = trend_analyzer

    def generate_plotly_dashboard(self, days_back: int = 30) -> Dict[str, go.Figure]:
        """Generate Plotly dashboard figures."""
        figures = {}

        # Success rate trend
        success_trend = self.trend_analyzer.get_success_rate_trend(days_back)
        if not success_trend.empty:
            fig_success = go.Figure()
            fig_success.add_trace(go.Scatter(
                x=success_trend['date'],
                y=success_trend['success_rate'],
                mode='lines+markers',
                name='Success Rate',
                line=dict(color='green', width=3)
            ))
            fig_success.update_layout(
                title='Test Success Rate Trend',
                xaxis_title='Date',
                yaxis_title='Success Rate (%)',
                yaxis=dict(range=[0, 100])
            )
            figures['success_rate_trend'] = fig_success

        # Browser performance comparison
        browser_perf = self.trend_analyzer.get_browser_performance(days_back)
        if not browser_perf.empty:
            fig_browser = go.Figure(data=[
                go.Bar(name='Passed', x=browser_perf['browser'], y=browser_perf['passed_tests'], marker_color='green'),
                go.Bar(name='Failed', x=browser_perf['browser'], y=browser_perf['failed_tests'], marker_color='red')
            ])
            fig_browser.update_layout(
                title='Browser-wise Test Results',
                xaxis_title='Browser',
                yaxis_title='Number of Tests',
                barmode='stack'
            )
            figures['browser_performance'] = fig_browser

        # Duration trends
        duration_trends = self.trend_analyzer.get_duration_trends(days_back)
        if not duration_trends.empty:
            fig_duration = go.Figure()
            fig_duration.add_trace(go.Scatter(
                x=duration_trends['date'],
                y=duration_trends['avg_duration'],
                mode='lines+markers',
                name='Average Duration',
                line=dict(color='blue')
            ))
            fig_duration.add_trace(go.Scatter(
                x=duration_trends['date'],
                y=duration_trends['median_duration'],
                mode='lines+markers',
                name='Median Duration',
                line=dict(color='orange')
            ))
            fig_duration.update_layout(
                title='Test Execution Duration Trends',
                xaxis_title='Date',
                yaxis_title='Duration (seconds)'
            )
            figures['duration_trends'] = fig_duration

        # Flaky tests pie chart
        flaky_tests = self.trend_analyzer.get_flaky_tests(days_back)
        if not flaky_tests.empty:
            fig_flaky = go.Figure(data=[go.Pie(
                labels=flaky_tests['test_name'].str[:30],  # Truncate long names
                values=flaky_tests['flaky_rate'],
                hole=0.3
            )])
            fig_flaky.update_layout(title='Flaky Tests Distribution')
            figures['flaky_tests'] = fig_flaky

        return figures

    def save_plotly_dashboard(self, output_dir: str = 'reports/dashboard', days_back: int = 30):
        """Save Plotly dashboard to HTML files."""
        os.makedirs(output_dir, exist_ok=True)

        figures = self.generate_plotly_dashboard(days_back)

        for name, fig in figures.items():
            file_path = os.path.join(output_dir, f'{name}.html')
            fig.write_html(file_path)
            logger.info(f"Saved dashboard chart: {file_path}")

        # Create combined dashboard
        combined_html = self._create_combined_dashboard(figures)
        combined_path = os.path.join(output_dir, 'dashboard.html')

        with open(combined_path, 'w') as f:
            f.write(combined_html)

        logger.info(f"Combined dashboard saved: {combined_path}")
        return combined_path

    def _create_combined_dashboard(self, figures: Dict[str, go.Figure]) -> str:
        """Create combined HTML dashboard."""
        template = Template('''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Test Automation Dashboard</title>
            <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; }
                .header { text-align: center; margin-bottom: 30px; }
                .chart-container { margin-bottom: 30px; }
                .stats-summary {
                    display: flex;
                    justify-content: space-around;
                    margin-bottom: 30px;
                    background: #f5f5f5;
                    padding: 20px;
                    border-radius: 10px;
                }
                .stat-box { text-align: center; }
                .stat-value { font-size: 24px; font-weight: bold; }
                .stat-label { font-size: 14px; color: #666; }
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Test Automation Dashboard</h1>
                <p>Generated on {{ timestamp }}</p>
            </div>

            <div class="stats-summary">
                <div class="stat-box">
                    <div class="stat-value" style="color: green;">{{ total_passed }}</div>
                    <div class="stat-label">Tests Passed</div>
                </div>
                <div class="stat-box">
                    <div class="stat-value" style="color: red;">{{ total_failed }}</div>
                    <div class="stat-label">Tests Failed</div>
                </div>
                <div class="stat-box">
                    <div class="stat-value" style="color: blue;">{{ success_rate }}%</div>
                    <div class="stat-label">Success Rate</div>
                </div>
                <div class="stat-box">
                    <div class="stat-value">{{ avg_duration }}s</div>
                    <div class="stat-label">Avg Duration</div>
                </div>
            </div>

            {% for name, chart_div in charts.items() %}
            <div class="chart-container">
                {{ chart_div }}
            </div>
            {% endfor %}
        </body>
        </html>
        ''')

        # Generate chart HTML
        charts = {}
        for name, fig in figures.items():
            chart_html = fig.to_html(include_plotlyjs=False, div_id=name)
            charts[name] = chart_html

        # Get summary statistics
        recent_results = self.db_manager.get_test_results(days_back=7)
        total_passed = sum(1 for r in recent_results if r.status == 'passed')
        total_failed = sum(1 for r in recent_results if r.status == 'failed')
        success_rate = round(total_passed / len(recent_results) * 100, 1) if recent_results else 0
        avg_duration = round(sum(r.duration for r in recent_results) / len(recent_results), 2) if recent_results else 0

        return template.render(
            charts=charts,
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            total_passed=total_passed,
            total_failed=total_failed,
            success_rate=success_rate,
            avg_duration=avg_duration
        )

    def create_streamlit_dashboard(self):
        """Create Streamlit dashboard app."""
        # This would be used in a separate Streamlit app file
        st.title("Test Automation Dashboard")

        # Sidebar controls
        st.sidebar.header("Dashboard Controls")
        days_back = st.sidebar.slider("Days to analyze", 1, 90, 30)
        refresh_button = st.sidebar.button("Refresh Data")

        if refresh_button or 'dashboard_data' not in st.session_state:
            with st.spinner("Loading dashboard data..."):
                st.session_state.dashboard_data = self._load_dashboard_data(days_back)

        data = st.session_state.dashboard_data

        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Tests", data['total_tests'])

        with col2:
            st.metric("Success Rate", f"{data['success_rate']:.1f}%")

        with col3:
            st.metric("Avg Duration", f"{data['avg_duration']:.2f}s")

        with col4:
            st.metric("Flaky Tests", data['flaky_count'])

        # Charts
        figures = self.generate_plotly_dashboard(days_back)

        for title, fig in figures.items():
            st.plotly_chart(fig, use_container_width=True)

        # Raw data tables
        if st.checkbox("Show Raw Data"):
            st.subheader("Recent Test Results")
            recent_results = self.db_manager.get_test_results(days_back=7)

            if recent_results:
                df = pd.DataFrame([asdict(r) for r in recent_results])
                st.dataframe(df)

    def _load_dashboard_data(self, days_back: int) -> Dict[str, Any]:
        """Load data for dashboard."""
        recent_results = self.db_manager.get_test_results(days_back=days_back)
        flaky_tests = self.trend_analyzer.get_flaky_tests(days_back=days_back)

        if not recent_results:
            return {
                'total_tests': 0,
                'success_rate': 0,
                'avg_duration': 0,
                'flaky_count': 0
            }

        total_tests = len(recent_results)
        passed_tests = sum(1 for r in recent_results if r.status == 'passed')
        success_rate = passed_tests / total_tests * 100
        avg_duration = sum(r.duration for r in recent_results) / total_tests
        flaky_count = len(flaky_tests)

        return {
            'total_tests': total_tests,
            'success_rate': success_rate,
            'avg_duration': avg_duration,
            'flaky_count': flaky_count
        }


class ReportPortalIntegration:
    """Integration with ReportPortal for advanced test reporting."""

    def __init__(self, endpoint: str, project: str, token: str):
        """Initialize ReportPortal integration."""
        self.endpoint = endpoint
        self.project = project
        self.token = token

    def start_launch(self, name: str, description: str = None) -> str:
        """Start a new test launch in ReportPortal."""
        # Implementation would use reportportal-client
        pass

    def start_test_item(self, launch_id: str, name: str, type_: str = "TEST") -> str:
        """Start a test item."""
        pass

    def finish_test_item(self, item_id: str, status: str, description: str = None):
        """Finish a test item."""
        pass

    def finish_launch(self, launch_id: str):
        """Finish the test launch."""
        pass


class AdvancedReportingManager:
    """Main class for managing advanced reporting features."""

    def __init__(self):
        """Initialize advanced reporting manager."""
        self.db_manager = DatabaseManager()
        self.trend_analyzer = TrendAnalyzer(self.db_manager)
        self.dashboard_generator = DashboardGenerator(self.db_manager, self.trend_analyzer)

        # ReportPortal integration if configured
        rp_config = ConfigManager.get('reporting.reportportal', {})
        if rp_config.get('enabled', False):
            self.report_portal = ReportPortalIntegration(
                endpoint=rp_config['endpoint'],
                project=rp_config['project'],
                token=rp_config['token']
            )
        else:
            self.report_portal = None

    def record_test_result(self, result: TestResult):
        """Record a single test result."""
        self.db_manager.save_test_result(result)
        logger.info(f"Recorded test result: {result.test_name} - {result.status}")

    def record_test_suite_result(self, suite_result: TestSuiteResult):
        """Record a test suite result."""
        self.db_manager.save_test_suite_result(suite_result)
        logger.info(f"Recorded test suite result: {suite_result.suite_name}")

    def generate_dashboard(self, days_back: int = 30) -> str:
        """Generate and save dashboard."""
        dashboard_path = self.dashboard_generator.save_plotly_dashboard(days_back=days_back)
        logger.info(f"Dashboard generated: {dashboard_path}")
        return dashboard_path

    def generate_trend_report(self, days_back: int = 30, output_path: str = None) -> str:
        """Generate detailed trend analysis report."""
        if not output_path:
            output_path = f"reports/trend_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"

        # Collect trend data
        success_trend = self.trend_analyzer.get_success_rate_trend(days_back)
        browser_perf = self.trend_analyzer.get_browser_performance(days_back)
        flaky_tests = self.trend_analyzer.get_flaky_tests(days_back)
        duration_trends = self.trend_analyzer.get_duration_trends(days_back)

        # Generate report HTML
        template = Template('''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Test Trend Analysis Report</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .header { text-align: center; margin-bottom: 40px; }
                .section { margin-bottom: 40px; }
                table { border-collapse: collapse; width: 100%; }
                th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                th { background-color: #f2f2f2; }
                .metric { font-size: 24px; font-weight: bold; color: #333; }
                .success { color: green; }
                .failure { color: red; }
                .warning { color: orange; }
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Test Trend Analysis Report</h1>
                <p>Analysis Period: {{ analysis_period }}</p>
                <p>Generated on: {{ timestamp }}</p>
            </div>

            <div class="section">
                <h2>Summary</h2>
                <p>Total Test Runs: <span class="metric">{{ total_runs }}</span></p>
                <p>Average Success Rate: <span class="metric success">{{ avg_success_rate }}%</span></p>
                <p>Identified Flaky Tests: <span class="metric warning">{{ flaky_count }}</span></p>
            </div>

            <div class="section">
                <h2>Browser Performance</h2>
                {{ browser_table }}
            </div>

            <div class="section">
                <h2>Flaky Tests</h2>
                {{ flaky_table }}
            </div>

            <div class="section">
                <h2>Recommendations</h2>
                <ul>
                    {{ recommendations }}
                </ul>
            </div>
        </body>
        </html>
        ''')

        # Generate recommendations
        recommendations = []
        if not flaky_tests.empty:
            recommendations.append(f"<li>Investigate {len(flaky_tests)} flaky tests to improve reliability</li>")

        if not browser_perf.empty:
            worst_browser = browser_perf.loc[browser_perf['success_rate'].idxmin()]
            recommendations.append(f"<li>Focus on improving {worst_browser['browser']} browser tests (success rate: {worst_browser['success_rate']:.1f}%)</li>")

        if not duration_trends.empty and duration_trends['avg_duration'].iloc[-1] > duration_trends['avg_duration'].iloc[0]:
            recommendations.append("<li>Test execution times are increasing - consider optimization</li>")

        # Render report
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        report_html = template.render(
            analysis_period=f"Last {days_back} days",
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            total_runs=len(self.db_manager.get_test_results(days_back)),
            avg_success_rate=round(success_trend['success_rate'].mean(), 1) if not success_trend.empty else 0,
            flaky_count=len(flaky_tests),
            browser_table=browser_perf.to_html(index=False) if not browser_perf.empty else "No data available",
            flaky_table=flaky_tests.to_html(index=False) if not flaky_tests.empty else "No flaky tests detected",
            recommendations=''.join(recommendations) or "<li>No specific recommendations at this time</li>"
        )

        with open(output_path, 'w') as f:
            f.write(report_html)

        logger.info(f"Trend analysis report generated: {output_path}")
        return output_path

    def cleanup_old_data(self, days_to_keep: int = 90):
        """Clean up old test data from database."""
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)

        with sqlite3.connect(self.db_manager.db_path) as conn:
            # Delete old test results
            cursor = conn.execute(
                'DELETE FROM test_results WHERE timestamp < ?',
                (cutoff_date.isoformat(),)
            )
            deleted_tests = cursor.rowcount

            # Delete old test suites
            cursor = conn.execute(
                'DELETE FROM test_suites WHERE timestamp < ?',
                (cutoff_date.isoformat(),)
            )
            deleted_suites = cursor.rowcount

            conn.commit()

        logger.info(f"Cleaned up old data: {deleted_tests} test results, {deleted_suites} test suites")


# Example usage and pytest integration
def pytest_configure(config):
    """Configure pytest with advanced reporting."""
    # Initialize reporting manager
    reporting_manager = AdvancedReportingManager()
    config.reporting_manager = reporting_manager


def pytest_runtest_makereport(item, call):
    """Generate test reports for each test execution."""
    if call.when == "call":
        # Create test result
        test_result = TestResult(
            test_id=f"{item.nodeid}_{int(datetime.now().timestamp())}",
            test_name=item.name,
            class_name=item.cls.__name__ if item.cls else "Unknown",
            status="passed" if call.excinfo is None else "failed",
            duration=call.duration,
            timestamp=datetime.now(),
            browser=getattr(item.config, 'browser', 'unknown'),
            environment=getattr(item.config, 'environment', 'unknown'),
            error_message=str(call.excinfo) if call.excinfo else None
        )

        # Record result
        if hasattr(item.config, 'reporting_manager'):
            item.config.reporting_manager.record_test_result(test_result)


def pytest_sessionfinish(session, exitstatus):
    """Generate final reports at session end."""
    if hasattr(session.config, 'reporting_manager'):
        reporting_manager = session.config.reporting_manager

        # Generate dashboard
        dashboard_path = reporting_manager.generate_dashboard()
        print(f"Dashboard generated: {dashboard_path}")

        # Generate trend report
        trend_report_path = reporting_manager.generate_trend_report()
        print(f"Trend analysis report generated: {trend_report_path}")

        # Cleanup old data
        reporting_manager.cleanup_old_data()