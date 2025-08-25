# Create sample data files for the email performance optimization project
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Create sample user engagement data
def create_user_engagement_data(n_users=5000):
    """Create realistic user engagement data."""
    
    # Generate user data
    user_ids = [f"user_{i:06d}" for i in range(1, n_users + 1)]
    
    # Device distribution (mobile dominant)
    devices = np.random.choice(['mobile', 'desktop', 'tablet'], 
                              size=n_users, 
                              p=[0.65, 0.30, 0.05])
    
    # Geographic distribution
    timezones = np.random.choice([
        'US/Eastern', 'US/Central', 'US/Mountain', 'US/Pacific',
        'Europe/London', 'Europe/Paris', 'Asia/Tokyo', 'Australia/Sydney'
    ], size=n_users, p=[0.25, 0.15, 0.10, 0.20, 0.10, 0.08, 0.08, 0.04])
    
    countries = []
    for tz in timezones:
        if tz.startswith('US/'):
            countries.append('United States')
        elif tz.startswith('Europe/'):
            countries.append('United Kingdom' if 'London' in tz else 'France')
        elif tz.startswith('Asia/'):
            countries.append('Japan')
        else:
            countries.append('Australia')
    
    # Optimal send times (normally distributed around common email times)
    optimal_send_hours = np.random.choice(range(6, 22), size=n_users, 
                                        p=[0.05, 0.08, 0.12, 0.15, 0.12, 0.08, 0.06, 0.05,
                                           0.04, 0.03, 0.04, 0.06, 0.08, 0.10, 0.12, 0.02])
    
    # Engagement metrics (correlated with device and send time preferences)
    base_engagement = np.random.beta(2, 5, n_users)  # Skewed towards lower engagement
    
    # Mobile users tend to have different engagement patterns
    mobile_boost = np.where(devices == 'mobile', np.random.normal(0.05, 0.02, n_users), 0)
    desktop_boost = np.where(devices == 'desktop', np.random.normal(0.03, 0.02, n_users), 0)
    
    engagement_rates = np.clip(base_engagement + mobile_boost + desktop_boost, 0, 1)
    
    # Calculate emails sent and opened
    emails_received = np.random.poisson(25, n_users)  # Average 25 emails over period
    emails_opened = np.random.binomial(emails_received, engagement_rates)
    emails_clicked = np.random.binomial(emails_opened, np.random.beta(1, 4, n_users))
    
    # Calculate days since last open
    days_since_last_open = np.random.exponential(7, n_users)  # Exponential distribution
    days_since_last_open = np.round(days_since_last_open).astype(int)
    
    # Account age
    signup_dates = []
    for i in range(n_users):
        days_ago = np.random.randint(30, 365*2)
        signup_date = datetime.now() - timedelta(days=days_ago)
        signup_dates.append(signup_date.strftime('%Y-%m-%d'))
    
    # Last email open dates
    last_open_dates = []
    for i, days_ago in enumerate(days_since_last_open):
        last_open = datetime.now() - timedelta(days=int(days_ago))
        last_open_dates.append(last_open.strftime('%Y-%m-%d %H:%M:%S'))
    
    # Create DataFrame
    user_data = pd.DataFrame({
        'user_id': user_ids,
        'primary_device': devices,
        'timezone': timezones,
        'country': countries,
        'preferred_send_time': optimal_send_hours,
        'emails_received': emails_received,
        'emails_opened': emails_opened,
        'emails_clicked': emails_clicked,
        'click_through_rate': emails_clicked / np.maximum(emails_received, 1),
        'engagement_rate': engagement_rates,
        'days_since_last_open': days_since_last_open,
        'signup_date': signup_dates,
        'last_email_open': last_open_dates,
        'conversion_rate': np.random.beta(1, 20, n_users),  # Low conversion rates
        'unsubscribed': np.random.choice([0, 1], n_users, p=[0.97, 0.03])
    })
    
    return user_data

# Create sample A/B test data
def create_ab_test_data(n_control=2500, n_treatment=2500):
    """Create A/B test data for subject line testing."""
    
    total_users = n_control + n_treatment
    
    # Create groups
    groups = ['control'] * n_control + ['treatment'] * n_treatment
    user_ids = [f"user_{i:06d}" for i in range(1, total_users + 1)]
    
    # Subject lines tested
    control_subjects = ['Weekly Newsletter', 'Important Updates', 'This Week in Business']
    treatment_subjects = ['🚀 Your Weekly Boost', '⚡ Quick Updates Inside', '💡 This Week\'s Insights']
    
    subject_lines = []
    for group in groups:
        if group == 'control':
            subject_lines.append(random.choice(control_subjects))
        else:
            subject_lines.append(random.choice(treatment_subjects))
    
    # Different open rates for control vs treatment
    control_open_rate = 0.22  # 22% baseline
    treatment_open_rate = 0.253  # 15% relative improvement
    
    opened = []
    clicked = []
    converted = []
    unsubscribed = []
    
    for group in groups:
        if group == 'control':
            opened.append(np.random.binomial(1, control_open_rate))
            # Click rate conditional on opening
            if opened[-1]:
                clicked.append(np.random.binomial(1, 0.18))  # 18% of opens click
            else:
                clicked.append(0)
        else:
            opened.append(np.random.binomial(1, treatment_open_rate))
            if opened[-1]:
                clicked.append(np.random.binomial(1, 0.21))  # 21% of opens click (better)
            else:
                clicked.append(0)
        
        # Conversion conditional on clicking
        if clicked[-1]:
            converted.append(np.random.binomial(1, 0.12))  # 12% of clicks convert
        else:
            converted.append(0)
        
        # Unsubscribe rate (treatment should be lower)
        if group == 'control':
            unsubscribed.append(np.random.binomial(1, 0.008))  # 0.8% unsubscribe
        else:
            unsubscribed.append(np.random.binomial(1, 0.0064))  # 0.64% unsubscribe (20% reduction)
    
    # Send times and device info
    send_times = pd.date_range(start='2025-03-01', end='2025-03-31', periods=total_users)
    devices = np.random.choice(['mobile', 'desktop', 'tablet'], 
                              total_users, p=[0.65, 0.30, 0.05])
    
    ab_test_data = pd.DataFrame({
        'user_id': user_ids,
        'group': groups,
        'subject_line': subject_lines,
        'send_time': send_times,
        'device': devices,
        'opened': opened,
        'clicked': clicked,
        'converted': converted,
        'unsubscribed': unsubscribed
    })
    
    return ab_test_data

# Create campaign performance data
def create_campaign_data(n_campaigns=50):
    """Create campaign performance data."""
    
    campaign_names = [
        'Weekly Newsletter #1', 'Product Update March', 'Special Offer - Spring Sale',
        'Welcome Series Email 1', 'Welcome Series Email 2', 'Cart Abandonment Reminder',
        'Customer Survey Request', 'Feature Announcement', 'Holiday Promotion',
        'Monthly Roundup', 'User Tips & Tricks', 'Company News Update',
        'Feedback Request', 'Account Security Update', 'New Blog Posts'
    ]
    
    campaigns = []
    for i in range(n_campaigns):
        base_name = random.choice(campaign_names)
        campaign_name = f"{base_name} - {i+1:03d}"
        
        # Campaign type affects performance
        if 'Newsletter' in base_name:
            base_open_rate = 0.25
            base_ctr = 0.04
        elif 'Welcome' in base_name:
            base_open_rate = 0.45
            base_ctr = 0.08
        elif 'Offer' in base_name or 'Sale' in base_name:
            base_open_rate = 0.35
            base_ctr = 0.12
        else:
            base_open_rate = 0.22
            base_ctr = 0.035
        
        # Add some variance
        open_rate = max(0.05, np.random.normal(base_open_rate, 0.03))
        ctr = max(0.005, np.random.normal(base_ctr, 0.01))
        
        # Calculate absolute numbers
        emails_sent = np.random.randint(5000, 25000)
        emails_opened = int(emails_sent * open_rate)
        emails_clicked = int(emails_opened * (ctr / open_rate))
        
        # Bounce and unsubscribe rates
        bounce_rate = np.random.normal(0.02, 0.005)
        unsubscribe_rate = np.random.normal(0.005, 0.002)
        
        emails_bounced = int(emails_sent * max(0, bounce_rate))
        unsubscribes = int(emails_sent * max(0, unsubscribe_rate))
        
        # Send date
        send_date = datetime.now() - timedelta(days=np.random.randint(1, 90))
        
        campaigns.append({
            'campaign_id': f"camp_{i+1:03d}",
            'campaign_name': campaign_name,
            'send_date': send_date.strftime('%Y-%m-%d'),
            'emails_sent': emails_sent,
            'emails_delivered': emails_sent - emails_bounced,
            'emails_opened': emails_opened,
            'emails_clicked': emails_clicked,
            'emails_bounced': emails_bounced,
            'unsubscribes': unsubscribes,
            'open_rate': open_rate,
            'click_through_rate': ctr,
            'bounce_rate': bounce_rate,
            'unsubscribe_rate': unsubscribe_rate,
            'campaign_type': 'newsletter' if 'Newsletter' in base_name else 
                           'welcome' if 'Welcome' in base_name else
                           'promotional' if any(x in base_name for x in ['Offer', 'Sale', 'Promotion']) else
                           'transactional'
        })
    
    return pd.DataFrame(campaigns)

# Generate all sample data
print("Generating sample data files...")

# Create user engagement data
user_data = create_user_engagement_data(5000)
user_data.to_csv('sample_user_engagement.csv', index=False)
print(f"Created sample_user_engagement.csv with {len(user_data)} users")

# Create A/B test data
ab_data = create_ab_test_data(2500, 2500)
ab_data.to_csv('sample_ab_test_results.csv', index=False)
print(f"Created sample_ab_test_results.csv with {len(ab_data)} test records")

# Create campaign data
campaign_data = create_campaign_data(50)
campaign_data.to_csv('sample_campaign_performance.csv', index=False)
print(f"Created sample_campaign_performance.csv with {len(campaign_data)} campaigns")

# Display sample data information
print("\n" + "="*60)
print("SAMPLE DATA SUMMARY")
print("="*60)

print("\n1. User Engagement Data:")
print(f"   - Total users: {len(user_data):,}")
print(f"   - Average engagement rate: {user_data['engagement_rate'].mean():.1%}")
print(f"   - Device distribution:")
device_dist = user_data['primary_device'].value_counts(normalize=True)
for device, pct in device_dist.items():
    print(f"     {device}: {pct:.1%}")

print("\n2. A/B Test Data:")
print(f"   - Total test participants: {len(ab_data):,}")
control_data = ab_data[ab_data['group'] == 'control']
treatment_data = ab_data[ab_data['group'] == 'treatment']
print(f"   - Control group open rate: {control_data['opened'].mean():.1%}")
print(f"   - Treatment group open rate: {treatment_data['opened'].mean():.1%}")
lift = ((treatment_data['opened'].mean() - control_data['opened'].mean()) / control_data['opened'].mean()) * 100
print(f"   - Relative lift: {lift:.1f}%")

print("\n3. Campaign Performance Data:")
print(f"   - Total campaigns: {len(campaign_data)}")
print(f"   - Average open rate: {campaign_data['open_rate'].mean():.1%}")
print(f"   - Average CTR: {campaign_data['click_through_rate'].mean():.2%}")
print(f"   - Date range: {campaign_data['send_date'].min()} to {campaign_data['send_date'].max()}")

print("\nSample data files created successfully!")
print("These files can be used to test the email performance optimization modules.")