# Create A/B test data and campaign performance data
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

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
        'Weekly Newsletter', 'Product Update March', 'Special Offer - Spring Sale',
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
            'open_rate': round(open_rate, 4),
            'click_through_rate': round(ctr, 4),
            'bounce_rate': round(max(0, bounce_rate), 4),
            'unsubscribe_rate': round(max(0, unsubscribe_rate), 4),
            'campaign_type': 'newsletter' if 'Newsletter' in base_name else 
                           'welcome' if 'Welcome' in base_name else
                           'promotional' if any(x in base_name for x in ['Offer', 'Sale', 'Promotion']) else
                           'transactional'
        })
    
    return pd.DataFrame(campaigns)

# Generate A/B test data
print("Generating A/B test data...")
ab_data = create_ab_test_data(2500, 2500)
ab_data.to_csv('sample_ab_test_results.csv', index=False)
print(f"Created sample_ab_test_results.csv with {len(ab_data)} test records")

# Analyze A/B test results
control_data = ab_data[ab_data['group'] == 'control']
treatment_data = ab_data[ab_data['group'] == 'treatment']

print("\nA/B Test Results Summary:")
print(f"Control group:")
print(f"  - Sample size: {len(control_data):,}")
print(f"  - Open rate: {control_data['opened'].mean():.1%}")
print(f"  - Click rate: {control_data['clicked'].mean():.2%}")
print(f"  - Unsubscribe rate: {control_data['unsubscribed'].mean():.2%}")

print(f"Treatment group:")
print(f"  - Sample size: {len(treatment_data):,}")
print(f"  - Open rate: {treatment_data['opened'].mean():.1%}")
print(f"  - Click rate: {treatment_data['clicked'].mean():.2%}")
print(f"  - Unsubscribe rate: {treatment_data['unsubscribed'].mean():.2%}")

# Calculate lifts
open_lift = ((treatment_data['opened'].mean() - control_data['opened'].mean()) / control_data['opened'].mean()) * 100
click_lift = ((treatment_data['clicked'].mean() - control_data['clicked'].mean()) / control_data['clicked'].mean()) * 100
unsub_reduction = ((control_data['unsubscribed'].mean() - treatment_data['unsubscribed'].mean()) / control_data['unsubscribed'].mean()) * 100

print(f"\nPerformance Improvements:")
print(f"  - Open rate lift: {open_lift:.1f}%")
print(f"  - Click rate lift: {click_lift:.1f}%")
print(f"  - Unsubscribe reduction: {unsub_reduction:.1f}%")

print("\nFirst 5 rows of A/B test data:")
print(ab_data.head().to_string())