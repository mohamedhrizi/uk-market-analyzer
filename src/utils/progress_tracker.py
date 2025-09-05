"""
Progress Tracker for monitoring scraping and analysis progress.
"""
import time
from datetime import datetime
import json
from pathlib import Path

class ProgressTracker:
    def __init__(self, output_dir="logs"):
        self.start_time = None
        self.end_time = None
        self.total_sites = 0
        self.processed_sites = 0
        self.successful_sites = 0
        self.failed_sites = 0
        self.captcha_encounters = 0
        self.emails_found = 0
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def start_session(self, total_sites):
        """Start a new scraping session"""
        self.start_time = time.time()
        self.total_sites = total_sites
        self.processed_sites = 0
        self.successful_sites = 0
        self.failed_sites = 0
        self.captcha_encounters = 0
        self.emails_found = 0

    def update_progress(self, success=True, emails_found=0, captcha_encountered=False):
        """Update progress metrics"""
        self.processed_sites += 1
        if success:
            self.successful_sites += 1
        else:
            self.failed_sites += 1
        if captcha_encountered:
            self.captcha_encounters += 1
        self.emails_found += emails_found

    def end_session(self):
        """End the current session and generate report"""
        self.end_time = time.time()
        return self.generate_report()

    def get_sites_per_hour(self):
        """Calculate sites processed per hour"""
        if not self.start_time or not self.end_time:
            return 0
        hours = (self.end_time - self.start_time) / 3600
        return round(self.processed_sites / hours, 2)

    def get_success_rate(self):
        """Calculate success rate percentage"""
        if self.processed_sites == 0:
            return 0
        return round((self.successful_sites / self.processed_sites) * 100, 2)

    def generate_report(self):
        """Generate a detailed performance report"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "duration_seconds": round(self.end_time - self.start_time, 2),
            "total_sites": self.total_sites,
            "processed_sites": self.processed_sites,
            "successful_sites": self.successful_sites,
            "failed_sites": self.failed_sites,
            "success_rate": self.get_success_rate(),
            "sites_per_hour": self.get_sites_per_hour(),
            "captcha_encounters": self.captcha_encounters,
            "emails_found": self.emails_found,
            "emails_per_site": round(self.emails_found / self.successful_sites, 2) if self.successful_sites > 0 else 0
        }

        # Save report to file
        report_file = self.output_dir / f"performance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=4)

        return report
