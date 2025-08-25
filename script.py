# Let me create the Python script for user segmentation
user_segmentation_code = '''
"""
User Segmentation Module for Email Campaign Optimization

This module provides functionality for segmenting email users based on:
- Send-time patterns
- Device behavior
- Geographic location
- Engagement history

Author: Email Performance Optimization Project
Date: March 2025
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import warnings
warnings.filterwarnings('ignore')


class UserSegmentation:
    """
    A comprehensive user segmentation class for email campaign optimization.
    
    This class implements various segmentation strategies including:
    - Time-based segmentation
    - Device behavior segmentation
    - Geographic segmentation
    - Engagement-based clustering
    """
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.kmeans_model = None
        self.pca_model = None
        self.segmentation_results = None
        
    def load_user_data(self, file_path):
        """
        Load user engagement data from CSV file.
        
        Args:
            file_path (str): Path to the CSV file containing user data
            
        Returns:
            pandas.DataFrame: Loaded user data
        """
        try:
            data = pd.read_csv(file_path)
            print(f"Successfully loaded {len(data)} user records from {file_path}")
            return data
        except Exception as e:
            print(f"Error loading data: {str(e)}")
            return None
    
    def preprocess_user_data(self, data):
        """
        Preprocess user data for segmentation analysis.
        
        Args:
            data (pandas.DataFrame): Raw user data
            
        Returns:
            pandas.DataFrame: Preprocessed data ready for segmentation
        """
        # Create a copy to avoid modifying original data
        processed_data = data.copy()
        
        # Convert timestamp columns to datetime
        if 'last_email_open' in processed_data.columns:
            processed_data['last_email_open'] = pd.to_datetime(processed_data['last_email_open'])
        
        if 'signup_date' in processed_data.columns:
            processed_data['signup_date'] = pd.to_datetime(processed_data['signup_date'])
        
        # Calculate engagement metrics
        processed_data['days_since_last_open'] = (
            datetime.now() - processed_data['last_email_open']
        ).dt.days
        
        processed_data['account_age_days'] = (
            datetime.now() - processed_data['signup_date']
        ).dt.days
        
        # Calculate engagement rate
        processed_data['engagement_rate'] = (
            processed_data['emails_opened'] / 
            processed_data['emails_received'].replace(0, 1)
        )
        
        # Create device preference score
        device_mapping = {'mobile': 1, 'desktop': 2, 'tablet': 3}
        processed_data['device_score'] = processed_data['primary_device'].map(device_mapping)
        
        # Calculate optimal send time score based on historical opens
        processed_data['optimal_send_hour'] = processed_data['preferred_send_time']
        
        return processed_data
    
    def create_time_based_segments(self, data):
        """
        Segment users based on their optimal email send times.
        
        Args:
            data (pandas.DataFrame): Preprocessed user data
            
        Returns:
            pandas.DataFrame: Data with time-based segments
        """
        def categorize_send_time(hour):
            if 6 <= hour <= 9:
                return 'Early Morning'
            elif 10 <= hour <= 12:
                return 'Late Morning'
            elif 13 <= hour <= 17:
                return 'Afternoon'
            elif 18 <= hour <= 21:
                return 'Evening'
            else:
                return 'Off Hours'
        
        data['time_segment'] = data['optimal_send_hour'].apply(categorize_send_time)
        return data
    
    def create_device_segments(self, data):
        """
        Segment users based on their device usage patterns.
        
        Args:
            data (pandas.DataFrame): User data
            
        Returns:
            pandas.DataFrame: Data with device-based segments
        """
        # Calculate device usage distribution
        device_usage = data.groupby('user_id')['primary_device'].value_counts().unstack(fill_value=0)
        
        # Normalize to get percentages
        device_percentages = device_usage.div(device_usage.sum(axis=1), axis=0)
        
        # Create device preference categories
        def categorize_device_preference(row):
            if row.get('mobile', 0) > 0.7:
                return 'Mobile Dominant'
            elif row.get('desktop', 0) > 0.6:
                return 'Desktop Dominant'
            elif row.get('tablet', 0) > 0.3:
                return 'Tablet Friendly'
            else:
                return 'Multi-Device'
        
        # Apply categorization
        device_segments = device_percentages.apply(categorize_device_preference, axis=1)
        
        # Merge back to main data
        data = data.merge(
            device_segments.reset_index().rename(columns={0: 'device_segment'}),
            on='user_id',
            how='left'
        )
        
        return data
    
    def create_geographic_segments(self, data):
        """
        Segment users based on geographic location and timezone.
        
        Args:
            data (pandas.DataFrame): User data with location information
            
        Returns:
            pandas.DataFrame: Data with geographic segments
        """
        # Create timezone-based segments
        timezone_mapping = {
            'US/Eastern': 'East Coast',
            'US/Central': 'Central US',
            'US/Mountain': 'Mountain US',
            'US/Pacific': 'West Coast',
            'Europe/London': 'UK/Ireland',
            'Europe/Paris': 'Central Europe',
            'Asia/Tokyo': 'Asia Pacific',
            'Australia/Sydney': 'Australia/NZ'
        }
        
        data['geographic_segment'] = data['timezone'].map(timezone_mapping)
        data['geographic_segment'] = data['geographic_segment'].fillna('Other')
        
        return data
    
    def create_engagement_clusters(self, data, n_clusters=4):
        """
        Create user clusters based on engagement behavior using K-means clustering.
        
        Args:
            data (pandas.DataFrame): User data
            n_clusters (int): Number of clusters to create
            
        Returns:
            pandas.DataFrame: Data with engagement cluster assignments
        """
        # Select features for clustering
        clustering_features = [
            'engagement_rate', 'days_since_last_open', 'account_age_days',
            'device_score', 'emails_opened', 'emails_received'
        ]
        
        # Prepare data for clustering
        clustering_data = data[clustering_features].fillna(data[clustering_features].median())
        
        # Scale the features
        scaled_data = self.scaler.fit_transform(clustering_data)
        
        # Apply K-means clustering
        self.kmeans_model = KMeans(n_clusters=n_clusters, random_state=42)
        clusters = self.kmeans_model.fit_predict(scaled_data)
        
        # Add cluster assignments to data
        data['engagement_cluster'] = clusters
        
        # Create meaningful cluster labels
        cluster_labels = {
            0: 'Highly Engaged',
            1: 'Moderately Engaged',
            2: 'At Risk',
            3: 'Low Engagement'
        }
        
        data['engagement_segment'] = data['engagement_cluster'].map(cluster_labels)
        
        return data
    
    def analyze_segment_performance(self, data):
        """
        Analyze the performance of different user segments.
        
        Args:
            data (pandas.DataFrame): Segmented user data
            
        Returns:
            dict: Performance analysis results
        """
        analysis_results = {}
        
        # Time segment analysis
        if 'time_segment' in data.columns:
            time_performance = data.groupby('time_segment').agg({
                'engagement_rate': 'mean',
                'emails_opened': 'mean',
                'days_since_last_open': 'mean'
            }).round(3)
            analysis_results['time_segments'] = time_performance
        
        # Device segment analysis
        if 'device_segment' in data.columns:
            device_performance = data.groupby('device_segment').agg({
                'engagement_rate': 'mean',
                'emails_opened': 'mean',
                'click_through_rate': 'mean'
            }).round(3)
            analysis_results['device_segments'] = device_performance
        
        # Geographic segment analysis
        if 'geographic_segment' in data.columns:
            geo_performance = data.groupby('geographic_segment').agg({
                'engagement_rate': 'mean',
                'emails_opened': 'mean',
                'conversion_rate': 'mean'
            }).round(3)
            analysis_results['geographic_segments'] = geo_performance
        
        # Engagement cluster analysis
        if 'engagement_segment' in data.columns:
            engagement_performance = data.groupby('engagement_segment').agg({
                'engagement_rate': 'mean',
                'emails_opened': 'mean',
                'days_since_last_open': 'mean',
                'account_age_days': 'mean'
            }).round(3)
            analysis_results['engagement_clusters'] = engagement_performance
        
        return analysis_results
    
    def visualize_segments(self, data, save_path=None):
        """
        Create visualizations for user segments.
        
        Args:
            data (pandas.DataFrame): Segmented user data
            save_path (str, optional): Path to save the visualizations
        """
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('User Segmentation Analysis', fontsize=16, fontweight='bold')
        
        # Time segment distribution
        if 'time_segment' in data.columns:
            time_counts = data['time_segment'].value_counts()
            axes[0, 0].pie(time_counts.values, labels=time_counts.index, autopct='%1.1f%%')
            axes[0, 0].set_title('Distribution by Time Segments')
        
        # Device segment engagement rates
        if 'device_segment' in data.columns:
            device_engagement = data.groupby('device_segment')['engagement_rate'].mean()
            device_engagement.plot(kind='bar', ax=axes[0, 1], color='skyblue')
            axes[0, 1].set_title('Average Engagement Rate by Device')
            axes[0, 1].set_ylabel('Engagement Rate')
            axes[0, 1].tick_params(axis='x', rotation=45)
        
        # Geographic segment performance
        if 'geographic_segment' in data.columns:
            geo_engagement = data.groupby('geographic_segment')['engagement_rate'].mean()
            geo_engagement.plot(kind='bar', ax=axes[1, 0], color='lightcoral')
            axes[1, 0].set_title('Average Engagement Rate by Geography')
            axes[1, 0].set_ylabel('Engagement Rate')
            axes[1, 0].tick_params(axis='x', rotation=45)
        
        # Engagement clusters scatter plot
        if 'engagement_cluster' in data.columns:
            scatter = axes[1, 1].scatter(
                data['engagement_rate'], 
                data['days_since_last_open'],
                c=data['engagement_cluster'], 
                cmap='viridis',
                alpha=0.6
            )
            axes[1, 1].set_xlabel('Engagement Rate')
            axes[1, 1].set_ylabel('Days Since Last Open')
            axes[1, 1].set_title('Engagement Clusters')
            plt.colorbar(scatter, ax=axes[1, 1])
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Visualization saved to {save_path}")
        
        plt.show()
    
    def export_segments(self, data, output_path):
        """
        Export segmented data to CSV file.
        
        Args:
            data (pandas.DataFrame): Segmented user data
            output_path (str): Path to save the CSV file
        """
        try:
            data.to_csv(output_path, index=False)
            print(f"Segmented data exported to {output_path}")
            print(f"Total records: {len(data)}")
            
            # Print segment summaries
            if 'engagement_segment' in data.columns:
                segment_counts = data['engagement_segment'].value_counts()
                print("\\nEngagement Segment Distribution:")
                for segment, count in segment_counts.items():
                    percentage = (count / len(data)) * 100
                    print(f"  {segment}: {count} ({percentage:.1f}%)")
                    
        except Exception as e:
            print(f"Error exporting data: {str(e)}")
    
    def run_complete_segmentation(self, input_file, output_file=None):
        """
        Run the complete segmentation pipeline.
        
        Args:
            input_file (str): Path to input CSV file
            output_file (str, optional): Path to save segmented data
            
        Returns:
            pandas.DataFrame: Fully segmented user data
        """
        print("Starting user segmentation pipeline...")
        
        # Load and preprocess data
        data = self.load_user_data(input_file)
        if data is None:
            return None
        
        print("Preprocessing user data...")
        data = self.preprocess_user_data(data)
        
        print("Creating time-based segments...")
        data = self.create_time_based_segments(data)
        
        print("Creating device-based segments...")
        data = self.create_device_segments(data)
        
        print("Creating geographic segments...")
        data = self.create_geographic_segments(data)
        
        print("Creating engagement clusters...")
        data = self.create_engagement_clusters(data)
        
        # Analyze segment performance
        print("Analyzing segment performance...")
        performance_results = self.analyze_segment_performance(data)
        
        # Store results
        self.segmentation_results = {
            'data': data,
            'performance': performance_results
        }
        
        # Export if output file specified
        if output_file:
            self.export_segments(data, output_file)
        
        print("Segmentation pipeline completed successfully!")
        return data


def main():
    """
    Example usage of the UserSegmentation class.
    """
    # Initialize segmentation object
    segmenter = UserSegmentation()
    
    # Run segmentation on sample data
    # Note: Replace with actual data file path
    sample_file = 'data/raw/user_engagement.csv'
    output_file = 'data/processed/segmented_users.csv'
    
    try:
        segmented_data = segmenter.run_complete_segmentation(sample_file, output_file)
        
        if segmented_data is not None:
            # Create visualizations
            segmenter.visualize_segments(segmented_data, 'results/segmentation_analysis.png')
            
            # Print summary statistics
            print("\\nSegmentation Summary:")
            print(f"Total users segmented: {len(segmented_data)}")
            
            if 'engagement_segment' in segmented_data.columns:
                print("\\nEngagement Segments:")
                engagement_summary = segmented_data.groupby('engagement_segment').agg({
                    'user_id': 'count',
                    'engagement_rate': 'mean',
                    'emails_opened': 'mean'
                }).round(3)
                print(engagement_summary)
                
    except FileNotFoundError:
        print("Sample data file not found. Please ensure you have user engagement data available.")
        print("Expected file: data/raw/user_engagement.csv")


if __name__ == "__main__":
    main()
'''

# Save the user segmentation script
with open('user_segmentation.py', 'w') as f:
    f.write(user_segmentation_code)

print("Created user_segmentation.py - Main segmentation module")
print("File size:", len(user_segmentation_code), "characters")