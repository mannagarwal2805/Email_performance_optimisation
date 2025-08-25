# Generate campaign performance data
print("Generating campaign performance data...")
campaign_data = create_campaign_data(50)
campaign_data.to_csv('sample_campaign_performance.csv', index=False)
print(f"Created sample_campaign_performance.csv with {len(campaign_data)} campaigns")

print("\nCampaign Performance Summary:")
print(f"- Average open rate: {campaign_data['open_rate'].mean():.1%}")
print(f"- Average CTR: {campaign_data['click_through_rate'].mean():.2%}")
print(f"- Average bounce rate: {campaign_data['bounce_rate'].mean():.2%}")
print(f"- Date range: {campaign_data['send_date'].min()} to {campaign_data['send_date'].max()}")

print(f"\nCampaign Types Distribution:")
type_dist = campaign_data['campaign_type'].value_counts()
for camp_type, count in type_dist.items():
    avg_open_rate = campaign_data[campaign_data['campaign_type'] == camp_type]['open_rate'].mean()
    print(f"  {camp_type}: {count} campaigns (avg open rate: {avg_open_rate:.1%})")

print("\nFirst 5 rows of campaign data:")
print(campaign_data.head().to_string())