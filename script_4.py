# Fix the probability distribution and create sample data files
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
    
    # Optimal send times (fix probability distribution)
    send_hour_probs = [0.05, 0.08, 0.12, 0.15, 0.12, 0.08, 0.06, 0.05,
                       0.04, 0.03, 0.04, 0.06, 0.08, 0.10, 0.04, 0.00]
    # Normalize to ensure they sum to 1
    send_hour_probs = np.array(send_hour_probs)
    send_hour_probs = send_hour_probs / send_hour_probs.sum()
    
    optimal_send_hours = np.random.choice(range(6, 22), size=n_users, p=send_hour_probs)
    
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

# Generate the user engagement data
print("Generating user engagement data...")
user_data = create_user_engagement_data(5000)
user_data.to_csv('sample_user_engagement.csv', index=False)
print(f"Created sample_user_engagement.csv with {len(user_data)} users")

print("\nUser Engagement Data Summary:")
print(f"- Average engagement rate: {user_data['engagement_rate'].mean():.1%}")
print(f"- Device distribution:")
device_dist = user_data['primary_device'].value_counts(normalize=True)
for device, pct in device_dist.items():
    print(f"  {device}: {pct:.1%}")

# Display first few rows
print("\nFirst 5 rows of user engagement data:")
print(user_data.head().to_string())