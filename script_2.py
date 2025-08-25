# Create Data Processing Module with Beautiful Soup integration
data_processing_code = '''
"""
Data Processing Module for Email Campaign Analytics

This module provides functionality for:
- Web scraping email analytics data using Beautiful Soup 4
- Data cleaning and preprocessing
- Email content parsing and feature extraction
- Integration with various data sources

Author: Email Performance Optimization Project  
Date: March 2025
"""

import pandas as pd
import numpy as np
from bs4 import BeautifulSoup
import requests
import re
from urllib.parse import urlparse, parse_qs
import json
from datetime import datetime, timedelta
import time
from tqdm import tqdm
import warnings
warnings.filterwarnings('ignore')


class EmailDataProcessor:
    """
    A comprehensive data processing class for email campaign analytics.
    
    Features:
    - Web scraping with Beautiful Soup 4
    - Email content analysis
    - Link tracking and parsing  
    - Data cleaning and preprocessing
    - Feature extraction for analytics
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
    def scrape_campaign_performance(self, dashboard_url, login_credentials=None):
        """
        Scrape campaign performance data from web dashboard using Beautiful Soup.
        
        Args:
            dashboard_url (str): URL of the analytics dashboard
            login_credentials (dict): Optional login credentials
            
        Returns:
            pandas.DataFrame: Scraped campaign performance data
        """
        try:
            print(f"Scraping campaign data from: {dashboard_url}")
            
            # Handle authentication if provided
            if login_credentials:
                self._login(dashboard_url, login_credentials)
            
            response = self.session.get(dashboard_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract campaign performance metrics
            campaigns_data = []
            
            # Look for campaign tables or cards
            campaign_elements = soup.find_all(['table', 'div'], {'class': re.compile(r'campaign|stats|metrics')})
            
            for element in campaign_elements:
                campaign_info = self._extract_campaign_metrics(element)
                if campaign_info:
                    campaigns_data.append(campaign_info)
            
            # Convert to DataFrame
            if campaigns_data:
                df = pd.DataFrame(campaigns_data)
                print(f"Successfully scraped {len(df)} campaign records")
                return df
            else:
                print("No campaign data found")
                return pd.DataFrame()
                
        except Exception as e:
            print(f"Error scraping campaign data: {str(e)}")
            return pd.DataFrame()
    
    def _extract_campaign_metrics(self, element):
        """
        Extract campaign metrics from HTML element.
        
        Args:
            element: BeautifulSoup element containing campaign data
            
        Returns:
            dict: Extracted campaign metrics
        """
        metrics = {}
        
        try:
            # Extract campaign name
            name_element = element.find(['h1', 'h2', 'h3', 'span'], {'class': re.compile(r'name|title|campaign')})
            if name_element:
                metrics['campaign_name'] = name_element.get_text(strip=True)
            
            # Extract metrics using common patterns
            metric_patterns = {
                'sent': r'sent|delivered',
                'opened': r'opened|opens',
                'clicked': r'clicked|clicks|ctr',
                'bounced': r'bounced|bounce',
                'unsubscribed': r'unsubscribe|unsub'
            }
            
            for metric_name, pattern in metric_patterns.items():
                metric_element = element.find(text=re.compile(pattern, re.IGNORECASE))
                if metric_element:
                    # Look for numbers near the matched text
                    parent = metric_element.parent
                    numbers = re.findall(r'[\\d,]+', parent.get_text())
                    if numbers:
                        # Clean and convert to integer
                        value = int(numbers[0].replace(',', ''))
                        metrics[metric_name] = value
            
            # Extract percentages for rates
            percentage_text = element.get_text()
            percentages = re.findall(r'([\\d.]+)%', percentage_text)
            
            if percentages and len(percentages) >= 3:
                metrics['open_rate'] = float(percentages[0]) / 100
                metrics['click_rate'] = float(percentages[1]) / 100
                if len(percentages) > 2:
                    metrics['bounce_rate'] = float(percentages[2]) / 100
            
            return metrics if len(metrics) > 1 else None
            
        except Exception as e:
            print(f"Error extracting metrics: {str(e)}")
            return None
    
    def parse_email_content(self, email_html):
        """
        Parse email HTML content to extract features for analysis.
        
        Args:
            email_html (str): HTML content of email
            
        Returns:
            dict: Extracted email features
        """
        soup = BeautifulSoup(email_html, 'html.parser')
        
        features = {
            'subject_line': '',
            'preview_text': '',
            'word_count': 0,
            'image_count': 0,
            'link_count': 0,
            'cta_count': 0,
            'has_personalization': False,
            'reading_time_minutes': 0,
            'dominant_color': '',
            'mobile_optimized': False
        }
        
        try:
            # Extract subject line (usually in title or specific meta tag)
            subject = soup.find('title')
            if subject:
                features['subject_line'] = subject.get_text(strip=True)
            
            # Extract preview text
            preview = soup.find('meta', {'name': 'preview'})
            if preview:
                features['preview_text'] = preview.get('content', '')
            
            # Count words
            text_content = soup.get_text(strip=True)
            words = text_content.split()
            features['word_count'] = len(words)
            
            # Estimate reading time (average 200 words per minute)
            features['reading_time_minutes'] = round(len(words) / 200, 1)
            
            # Count images
            images = soup.find_all('img')
            features['image_count'] = len(images)
            
            # Count links
            links = soup.find_all('a', href=True)
            features['link_count'] = len(links)
            
            # Count CTAs (call-to-action elements)
            cta_patterns = ['button', 'cta', 'call-to-action', 'btn']
            cta_elements = []
            for pattern in cta_patterns:
                cta_elements.extend(soup.find_all(attrs={'class': re.compile(pattern, re.IGNORECASE)}))
            features['cta_count'] = len(set(cta_elements))  # Remove duplicates
            
            # Check for personalization
            personalization_patterns = [r'{{.*?}}', r'{.*?}', r'\\[.*?\\]']
            for pattern in personalization_patterns:
                if re.search(pattern, email_html):
                    features['has_personalization'] = True
                    break
            
            # Check mobile optimization
            mobile_indicators = ['viewport', 'mobile', 'responsive']
            for indicator in mobile_indicators:
                if indicator.lower() in email_html.lower():
                    features['mobile_optimized'] = True
                    break
            
            return features
            
        except Exception as e:
            print(f"Error parsing email content: {str(e)}")
            return features
    
    def extract_tracking_data(self, tracking_urls):
        """
        Extract engagement data from tracking URLs using Beautiful Soup.
        
        Args:
            tracking_urls (list): List of tracking URLs to scrape
            
        Returns:
            pandas.DataFrame: Extracted tracking data
        """
        tracking_data = []
        
        print(f"Processing {len(tracking_urls)} tracking URLs...")
        
        for url in tqdm(tracking_urls):
            try:
                # Parse tracking parameters from URL
                parsed_url = urlparse(url)
                params = parse_qs(parsed_url.query)
                
                # Extract common tracking parameters
                tracking_info = {
                    'user_id': params.get('uid', [''])[0],
                    'campaign_id': params.get('cid', [''])[0],
                    'email_id': params.get('eid', [''])[0],
                    'action': params.get('action', [''])[0],
                    'timestamp': params.get('ts', [''])[0]
                }
                
                # Make request to get additional data if available
                try:
                    response = self.session.get(url, timeout=5)
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')
                        
                        # Extract any additional tracking data from the page
                        tracking_scripts = soup.find_all('script')
                        for script in tracking_scripts:
                            script_content = script.string
                            if script_content and 'tracking' in script_content.lower():
                                # Extract JSON data if present
                                json_matches = re.findall(r'{.*?}', script_content)
                                for match in json_matches:
                                    try:
                                        data = json.loads(match)
                                        tracking_info.update(data)
                                        break
                                    except json.JSONDecodeError:
                                        continue
                                        
                except requests.exceptions.Timeout:
                    # Skip if request times out
                    pass
                
                tracking_data.append(tracking_info)
                
                # Small delay to be respectful to servers
                time.sleep(0.1)
                
            except Exception as e:
                print(f"Error processing URL {url}: {str(e)}")
                continue
        
        return pd.DataFrame(tracking_data)
    
    def scrape_competitor_campaigns(self, competitor_urls):
        """
        Scrape competitor email campaigns for benchmarking.
        
        Args:
            competitor_urls (list): List of competitor campaign URLs or archives
            
        Returns:
            pandas.DataFrame: Competitor campaign data
        """
        competitor_data = []
        
        for url in competitor_urls:
            try:
                response = self.session.get(url)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract campaign information
                campaigns = soup.find_all(['div', 'article'], {'class': re.compile(r'campaign|email')})
                
                for campaign in campaigns:
                    campaign_info = {
                        'competitor_name': self._extract_brand_name(soup),
                        'subject_line': self._extract_subject_line(campaign),
                        'send_date': self._extract_send_date(campaign),
                        'content_length': len(campaign.get_text(strip=True)),
                        'has_images': len(campaign.find_all('img')) > 0,
                        'cta_text': self._extract_cta_text(campaign),
                        'source_url': url
                    }
                    
                    competitor_data.append(campaign_info)
                    
            except Exception as e:
                print(f"Error scraping competitor data from {url}: {str(e)}")
                continue
        
        return pd.DataFrame(competitor_data)
    
    def _extract_brand_name(self, soup):
        """Extract brand name from soup object."""
        brand_element = soup.find(['h1', 'span'], {'class': re.compile(r'brand|company|logo')})
        if brand_element:
            return brand_element.get_text(strip=True)
        return 'Unknown'
    
    def _extract_subject_line(self, element):
        """Extract subject line from campaign element."""
        subject_element = element.find(['h2', 'h3', 'span'], {'class': re.compile(r'subject|title')})
        if subject_element:
            return subject_element.get_text(strip=True)
        return ''
    
    def _extract_send_date(self, element):
        """Extract send date from campaign element."""
        date_element = element.find(['time', 'span'], {'class': re.compile(r'date|time')})
        if date_element:
            return date_element.get_text(strip=True)
        return ''
    
    def _extract_cta_text(self, element):
        """Extract CTA text from campaign element."""
        cta_element = element.find(['a', 'button'], {'class': re.compile(r'cta|button|btn')})
        if cta_element:
            return cta_element.get_text(strip=True)
        return ''
    
    def clean_campaign_data(self, df):
        """
        Clean and preprocess campaign data.
        
        Args:
            df (pandas.DataFrame): Raw campaign data
            
        Returns:
            pandas.DataFrame: Cleaned campaign data
        """
        print("Cleaning campaign data...")
        
        # Create a copy
        cleaned_df = df.copy()
        
        # Standardize column names
        cleaned_df.columns = cleaned_df.columns.str.lower().str.replace(' ', '_')
        
        # Remove duplicates
        initial_count = len(cleaned_df)
        cleaned_df = cleaned_df.drop_duplicates()
        duplicates_removed = initial_count - len(cleaned_df)
        if duplicates_removed > 0:
            print(f"Removed {duplicates_removed} duplicate records")
        
        # Clean numeric columns
        numeric_columns = ['sent', 'opened', 'clicked', 'bounced', 'unsubscribed']
        for col in numeric_columns:
            if col in cleaned_df.columns:
                # Remove commas and convert to numeric
                cleaned_df[col] = cleaned_df[col].astype(str).str.replace(',', '')
                cleaned_df[col] = pd.to_numeric(cleaned_df[col], errors='coerce')
        
        # Calculate rates if not present
        if 'sent' in cleaned_df.columns:
            if 'open_rate' not in cleaned_df.columns and 'opened' in cleaned_df.columns:
                cleaned_df['open_rate'] = cleaned_df['opened'] / cleaned_df['sent']
            
            if 'click_rate' not in cleaned_df.columns and 'clicked' in cleaned_df.columns:
                cleaned_df['click_rate'] = cleaned_df['clicked'] / cleaned_df['sent']
            
            if 'bounce_rate' not in cleaned_df.columns and 'bounced' in cleaned_df.columns:
                cleaned_df['bounce_rate'] = cleaned_df['bounced'] / cleaned_df['sent']
        
        # Clean text columns
        text_columns = ['campaign_name', 'subject_line', 'preview_text']
        for col in text_columns:
            if col in cleaned_df.columns:
                cleaned_df[col] = cleaned_df[col].astype(str).str.strip()
                cleaned_df[col] = cleaned_df[col].str.replace('\\n', ' ').str.replace('\\t', ' ')
        
        # Handle missing values
        numeric_cols = cleaned_df.select_dtypes(include=[np.number]).columns
        cleaned_df[numeric_cols] = cleaned_df[numeric_cols].fillna(0)
        
        text_cols = cleaned_df.select_dtypes(include=[object]).columns
        cleaned_df[text_cols] = cleaned_df[text_cols].fillna('')
        
        print(f"Data cleaning completed. Final dataset: {len(cleaned_df)} records")
        
        return cleaned_df
    
    def extract_email_features(self, email_content_list):
        """
        Extract features from a list of email HTML content.
        
        Args:
            email_content_list (list): List of email HTML strings
            
        Returns:
            pandas.DataFrame: Email features dataset
        """
        features_list = []
        
        print(f"Extracting features from {len(email_content_list)} emails...")
        
        for i, email_html in enumerate(tqdm(email_content_list)):
            features = self.parse_email_content(email_html)
            features['email_id'] = i
            features_list.append(features)
        
        return pd.DataFrame(features_list)
    
    def export_processed_data(self, df, output_path):
        """
        Export processed data to CSV file.
        
        Args:
            df (pandas.DataFrame): Processed data
            output_path (str): Output file path
        """
        try:
            df.to_csv(output_path, index=False)
            print(f"Processed data exported to {output_path}")
            print(f"Dataset shape: {df.shape}")
        except Exception as e:
            print(f"Error exporting data: {str(e)}")


class GeolocationAnalyzer:
    """
    Analyze user geolocation data for email campaign optimization.
    """
    
    def __init__(self):
        self.timezone_mapping = {
            'US/Eastern': {'offset': -5, 'region': 'East Coast'},
            'US/Central': {'offset': -6, 'region': 'Central US'},
            'US/Mountain': {'offset': -7, 'region': 'Mountain US'},
            'US/Pacific': {'offset': -8, 'region': 'West Coast'},
            'Europe/London': {'offset': 0, 'region': 'UK'},
            'Europe/Paris': {'offset': 1, 'region': 'Central Europe'},
            'Asia/Tokyo': {'offset': 9, 'region': 'Asia Pacific'}
        }
    
    def analyze_geographic_performance(self, user_data):
        """
        Analyze email performance by geographic region.
        
        Args:
            user_data (pandas.DataFrame): User data with geographic information
            
        Returns:
            pandas.DataFrame: Geographic performance analysis
        """
        # Group by geographic attributes
        geo_analysis = user_data.groupby(['country', 'timezone']).agg({
            'emails_sent': 'sum',
            'emails_opened': 'sum',
            'emails_clicked': 'sum',
            'user_id': 'count'
        }).reset_index()
        
        # Calculate rates
        geo_analysis['open_rate'] = geo_analysis['emails_opened'] / geo_analysis['emails_sent']
        geo_analysis['click_rate'] = geo_analysis['emails_clicked'] / geo_analysis['emails_sent']
        geo_analysis['users_count'] = geo_analysis['user_id']
        
        # Add region mapping
        geo_analysis['region'] = geo_analysis['timezone'].map(
            lambda x: self.timezone_mapping.get(x, {}).get('region', 'Other')
        )
        
        return geo_analysis
    
    def optimize_send_times(self, user_data):
        """
        Analyze optimal send times by geographic region.
        
        Args:
            user_data (pandas.DataFrame): User engagement data with timestamps
            
        Returns:
            dict: Optimal send times by region
        """
        optimal_times = {}
        
        # Convert send times to user's local time
        user_data['local_hour'] = user_data.apply(
            lambda row: self._convert_to_local_time(row['send_time'], row['timezone']), 
            axis=1
        )
        
        # Group by region and hour, calculate engagement rates
        region_hour_performance = user_data.groupby(['region', 'local_hour']).agg({
            'opened': 'mean',
            'clicked': 'mean'
        }).reset_index()
        
        # Find optimal hours for each region
        for region in region_hour_performance['region'].unique():
            region_data = region_hour_performance[region_hour_performance['region'] == region]
            best_hour = region_data.loc[region_data['opened'].idxmax(), 'local_hour']
            optimal_times[region] = {
                'best_hour': best_hour,
                'open_rate': region_data['opened'].max(),
                'click_rate': region_data.loc[region_data['opened'].idxmax(), 'clicked']
            }
        
        return optimal_times
    
    def _convert_to_local_time(self, utc_time, timezone):
        """Convert UTC time to local time based on timezone."""
        if timezone in self.timezone_mapping:
            offset = self.timezone_mapping[timezone]['offset']
            local_time = utc_time + timedelta(hours=offset)
            return local_time.hour
        return utc_time.hour


def main():
    """
    Example usage of the EmailDataProcessor class.
    """
    # Initialize processor
    processor = EmailDataProcessor()
    
    print("Email Data Processing Module")
    print("============================")
    print()
    print("This module provides functionality for:")
    print("1. Web scraping email analytics data using Beautiful Soup 4")
    print("2. Parsing email HTML content for feature extraction")
    print("3. Processing tracking URLs and engagement data")
    print("4. Cleaning and preprocessing campaign data")
    print()
    print("Example usage would require actual URLs and data sources.")
    print("The module is designed to work with various email service providers")
    print("and analytics dashboards that expose data via HTML interfaces.")


if __name__ == "__main__":
    main()
'''

# Save the data processing script
with open('data_processing_bs4.py', 'w') as f:
    f.write(data_processing_code)

print("Created data_processing_bs4.py - Data processing module with Beautiful Soup 4")
print("File size:", len(data_processing_code), "characters")