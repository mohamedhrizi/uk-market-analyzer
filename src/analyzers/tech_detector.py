"""Technology Detection using builtwith library"""

import builtwith
import time
from typing import Dict, List, Optional
from src.utils.logger import collector_logger

class TechnologyCategory:
    """Technology categories from builtwith"""
    CMS = "cms"
    ECOMMERCE = "ecommerce" 
    FRAMEWORKS = "framework"
    ANALYTICS = "analytics"
    CDN = "cdn"
    HOSTING = "hosting"
    EMAIL = "email"
    PAYMENT = "payment"
    ADVERTISING = "advertising"
    SOCIAL = "social"
    WIDGETS = "widgets"

import click

class TechDetector:
    """Detect technologies used on websites using builtwith library"""
    
    def __init__(self):
        """Initialize the TechDetector"""
        collector_logger.info("TechDetector initialized")
        click.echo("🔧 Technology detector initialized")

    def _analyze_site(self, domain: str) -> Optional[Dict]:
        """Analyze a domain using builtwith library
        
        Args:
            domain: Domain name to analyze
            
        Returns:
            Dict of technologies or None on error
        """
        import requests
        import socket
        import sys
        from urllib.parse import urlparse
        
        # Force unbuffered output
        sys.stdout.reconfigure(line_buffering=True)  # Python 3.7+
        
        socket.setdefaulttimeout(30)  # Increased timeout
        
        try:
            # Clean and normalize the domain/URL
            domain = domain.strip().lower()
            
            # Handle both domain-only and full URL inputs
            if not domain.startswith(('http://', 'https://')):
                domain = f"https://{domain}"
            
            # Parse URL to ensure it's valid
            parsed = urlparse(domain)
            if not parsed.netloc:
                print(f"⚠️ Invalid domain/URL: {domain}")
                return None
                
            click.echo(f"\n🌐 Analyzing {domain}...")
            
            # Use builtwith to parse the site
            try:
                click.echo(f"Fetching technology data for {domain}...")
                technologies = builtwith.parse(domain)
                
                if technologies:
                    tech_count = sum(len(tech_list) for tech_list in technologies.values())
                    click.echo(click.style(f"✅ Found {tech_count} technologies!", fg='green'))
                    collector_logger.debug(f"Raw technologies data: {technologies}")
                    
                    # Group and display technologies
                    for category, techs in technologies.items():
                        if techs:
                            # Clean up category name for display
                            cat_name = category.replace('-', ' ').title()
                            tech_list = ', '.join(techs)
                            click.echo(f"   • {cat_name}: {tech_list}")
                            collector_logger.debug(f"Found {category}: {tech_list}")
                    
                    return technologies
                else:
                    click.echo(click.style("ℹ️ No technologies detected", fg='yellow'))
                    collector_logger.debug("builtwith.parse() returned empty result")
                    return {}
            except Exception as e:
                click.echo(click.style(f"❌ Error analyzing technologies: {str(e)}", fg='red'))
                return None
                
        except Exception as e:
            click.echo(click.style(f"❌ Error processing domain: {str(e)}", fg='red'))
            return None

    def _extract_technologies(self, data: Dict) -> Dict[str, List[Dict]]:
        """Extract relevant technology information from builtwith response
        
        Args:
            data: Raw builtwith response
            
        Returns:
            Dict of categorized technology information
        """
        technologies = {
            TechnologyCategory.CMS: [],
            TechnologyCategory.ECOMMERCE: [],
            TechnologyCategory.FRAMEWORKS: [],
            TechnologyCategory.ANALYTICS: [],
            TechnologyCategory.CDN: [],
            TechnologyCategory.HOSTING: [],
            TechnologyCategory.EMAIL: [],
            TechnologyCategory.PAYMENT: [],
            TechnologyCategory.ADVERTISING: [],
            TechnologyCategory.SOCIAL: [],
            TechnologyCategory.WIDGETS: []
        }
        
        try:
            if not data:
                return technologies
                
            # Log raw response for debugging
            collector_logger.debug(f"Raw builtwith response: {data}")
            
            # Map builtwith categories to our categories
            category_mapping = {
                'cms': TechnologyCategory.CMS,
                'ecommerce': TechnologyCategory.ECOMMERCE,
                'webservers': TechnologyCategory.HOSTING,
                'javascript-frameworks': TechnologyCategory.FRAMEWORKS,
                'programming-languages': TechnologyCategory.FRAMEWORKS,
                'web-frameworks': TechnologyCategory.FRAMEWORKS,
                'analytics': TechnologyCategory.ANALYTICS,
                'advertising': TechnologyCategory.ADVERTISING,
                'cdn': TechnologyCategory.CDN,
                'widgets': TechnologyCategory.WIDGETS,
                'payment': TechnologyCategory.PAYMENT,
                'email': TechnologyCategory.EMAIL,
                'social': TechnologyCategory.SOCIAL
            }
            
            # Process each technology group from builtwith response
            for category, tech_list in data.items():
                mapped_category = category_mapping.get(category.lower())
                if mapped_category and tech_list:
                    # Process each technology in the category
                    for tech in tech_list:
                        tech_info = {
                            "name": tech,
                            "version": "",  # builtwith free version doesn't provide versions
                            "categories": [category],
                            "first_detected": None,
                            "last_detected": None
                        }
                        technologies[mapped_category].append(tech_info)
                        
        except Exception as e:
            collector_logger.error(f"Error extracting technologies: {str(e)}")
        
        return technologies

    def analyze_domain(self, domain: str) -> Optional[Dict]:
        """Analyze technologies used on a domain
        
        Args:
            domain: Domain name to analyze
            
        Returns:
            Dict containing categorized technology information, or None on error
        """
        print(f"\n{'='*50}")
        print(f"📊 Technology Analysis for {domain}")
        print(f"{'='*50}")
        
        # Clean domain
        domain = domain.lower().strip()
        if domain.startswith(('http://', 'https://')):
            domain = domain.split('//')[-1].split('/')[0]
            
        collector_logger.info(f"Starting analysis for {domain}")
        
        # Get technology data
        tech_data = self._analyze_site(domain)
        if not tech_data:
            return None
            
        # Extract relevant technologies
        categorized_tech = self._extract_technologies(tech_data)
        
        # Add metadata
        result = {
            "domain": domain,
            "analyzed_date": time.strftime("%Y-%m-%d %H:%M:%S"),
            "technologies": categorized_tech
        }
        
        collector_logger.info(
            f"Analysis complete for {domain} - "
            f"Found: CMS: {len(categorized_tech[TechnologyCategory.CMS])}, "
            f"Frameworks: {len(categorized_tech[TechnologyCategory.FRAMEWORKS])}, "
            f"Analytics: {len(categorized_tech[TechnologyCategory.ANALYTICS])}"
        )
        
        return result

    def get_technology_summary(self, domain: str) -> Dict[str, List[str]]:
        """Get a simplified summary of main technologies used
        
        Args:
            domain: Domain to analyze
            
        Returns:
            Dict with lists of technology names by category
        """
        result = self.analyze_domain(domain)
        if not result:
            return {}
            
        summary = {}
        for category, techs in result["technologies"].items():
            if techs:  # Only include non-empty categories
                summary[category] = [t["name"] for t in techs]
                
        return summary
