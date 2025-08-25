# Create A/B Testing Statistical Analysis Module
ab_testing_code = '''
"""
A/B Testing Statistical Analysis Module for Email Campaigns

This module provides comprehensive A/B testing functionality including:
- Test design and randomization
- Statistical significance testing
- Performance evaluation
- Results visualization

Author: Email Performance Optimization Project
Date: March 2025
"""

import pandas as pd
import numpy as np
from scipy import stats
from scipy.stats import ttest_ind, chi2_contingency, norm
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')


class ABTestAnalyzer:
    """
    A comprehensive A/B testing analysis class for email campaigns.
    
    Provides functionality for:
    - Statistical significance testing
    - Effect size calculations
    - Confidence interval estimation
    - Power analysis
    - Results visualization
    """
    
    def __init__(self, alpha=0.05):
        """
        Initialize the A/B test analyzer.
        
        Args:
            alpha (float): Significance level (default: 0.05)
        """
        self.alpha = alpha
        self.confidence_level = 1 - alpha
        self.test_results = {}
        
    def load_ab_test_data(self, control_file, treatment_file=None, combined_file=None):
        """
        Load A/B test data from CSV files.
        
        Args:
            control_file (str): Path to control group data
            treatment_file (str): Path to treatment group data
            combined_file (str): Path to combined data file (alternative)
            
        Returns:
            tuple: (control_data, treatment_data) or combined_data
        """
        try:
            if combined_file:
                data = pd.read_csv(combined_file)
                control_data = data[data['group'] == 'control']
                treatment_data = data[data['group'] == 'treatment']
                print(f"Loaded combined data: {len(control_data)} control, {len(treatment_data)} treatment")
            else:
                control_data = pd.read_csv(control_file)
                treatment_data = pd.read_csv(treatment_file)
                print(f"Loaded separate files: {len(control_data)} control, {len(treatment_data)} treatment")
            
            return control_data, treatment_data
            
        except Exception as e:
            print(f"Error loading A/B test data: {str(e)}")
            return None, None
    
    def calculate_sample_size(self, baseline_rate, minimum_detectable_effect, power=0.8):
        """
        Calculate required sample size for A/B test.
        
        Args:
            baseline_rate (float): Current conversion/success rate
            minimum_detectable_effect (float): Minimum effect size to detect (as proportion)
            power (float): Statistical power (default: 0.8)
            
        Returns:
            int: Required sample size per group
        """
        # Calculate effect size
        p1 = baseline_rate
        p2 = baseline_rate * (1 + minimum_detectable_effect)
        
        # Pool proportion
        p_pool = (p1 + p2) / 2
        
        # Z-scores
        z_alpha = norm.ppf(1 - self.alpha/2)
        z_beta = norm.ppf(power)
        
        # Sample size calculation
        numerator = (z_alpha * np.sqrt(2 * p_pool * (1 - p_pool)) + 
                    z_beta * np.sqrt(p1 * (1 - p1) + p2 * (1 - p2)))**2
        denominator = (p2 - p1)**2
        
        sample_size = int(np.ceil(numerator / denominator))
        
        print(f"Required sample size per group: {sample_size}")
        print(f"Total required sample size: {sample_size * 2}")
        
        return sample_size
    
    def test_open_rates(self, control_data, treatment_data):
        """
        Test statistical significance of open rate differences.
        
        Args:
            control_data (pandas.DataFrame): Control group data
            treatment_data (pandas.DataFrame): Treatment group data
            
        Returns:
            dict: Test results including p-value, effect size, confidence interval
        """
        # Calculate open rates
        control_opens = control_data['opened'].sum()
        control_total = len(control_data)
        control_rate = control_opens / control_total
        
        treatment_opens = treatment_data['opened'].sum()
        treatment_total = len(treatment_data)
        treatment_rate = treatment_opens / treatment_total
        
        # Create contingency table for chi-square test
        contingency_table = np.array([
            [control_opens, control_total - control_opens],
            [treatment_opens, treatment_total - treatment_opens]
        ])
        
        # Perform chi-square test
        chi2, p_value, dof, expected = chi2_contingency(contingency_table)
        
        # Calculate effect size (Cohen's h)
        h = 2 * (np.arcsin(np.sqrt(treatment_rate)) - np.arcsin(np.sqrt(control_rate)))
        
        # Calculate confidence interval for difference in proportions
        diff = treatment_rate - control_rate
        se_diff = np.sqrt((control_rate * (1 - control_rate) / control_total) + 
                         (treatment_rate * (1 - treatment_rate) / treatment_total))
        
        z_score = norm.ppf(1 - self.alpha/2)
        ci_lower = diff - z_score * se_diff
        ci_upper = diff + z_score * se_diff
        
        # Determine significance
        is_significant = p_value < self.alpha
        
        results = {
            'metric': 'open_rate',
            'control_rate': control_rate,
            'treatment_rate': treatment_rate,
            'difference': diff,
            'relative_lift': (diff / control_rate) * 100 if control_rate > 0 else 0,
            'p_value': p_value,
            'chi2_statistic': chi2,
            'effect_size_h': h,
            'confidence_interval': (ci_lower, ci_upper),
            'is_significant': is_significant,
            'sample_sizes': {'control': control_total, 'treatment': treatment_total}
        }
        
        return results
    
    def test_click_through_rates(self, control_data, treatment_data):
        """
        Test statistical significance of click-through rate differences.
        
        Args:
            control_data (pandas.DataFrame): Control group data
            treatment_data (pandas.DataFrame): Treatment group data
            
        Returns:
            dict: Test results for CTR
        """
        # Calculate CTR
        control_clicks = control_data['clicked'].sum()
        control_total = len(control_data)
        control_ctr = control_clicks / control_total
        
        treatment_clicks = treatment_data['clicked'].sum()
        treatment_total = len(treatment_data)
        treatment_ctr = treatment_clicks / treatment_total
        
        # Create contingency table
        contingency_table = np.array([
            [control_clicks, control_total - control_clicks],
            [treatment_clicks, treatment_total - treatment_clicks]
        ])
        
        # Chi-square test
        chi2, p_value, dof, expected = chi2_contingency(contingency_table)
        
        # Effect size
        h = 2 * (np.arcsin(np.sqrt(treatment_ctr)) - np.arcsin(np.sqrt(control_ctr)))
        
        # Confidence interval
        diff = treatment_ctr - control_ctr
        se_diff = np.sqrt((control_ctr * (1 - control_ctr) / control_total) + 
                         (treatment_ctr * (1 - treatment_ctr) / treatment_total))
        
        z_score = norm.ppf(1 - self.alpha/2)
        ci_lower = diff - z_score * se_diff
        ci_upper = diff + z_score * se_diff
        
        results = {
            'metric': 'click_through_rate',
            'control_rate': control_ctr,
            'treatment_rate': treatment_ctr,
            'difference': diff,
            'relative_lift': (diff / control_ctr) * 100 if control_ctr > 0 else 0,
            'p_value': p_value,
            'chi2_statistic': chi2,
            'effect_size_h': h,
            'confidence_interval': (ci_lower, ci_upper),
            'is_significant': p_value < self.alpha,
            'sample_sizes': {'control': control_total, 'treatment': treatment_total}
        }
        
        return results
    
    def test_conversion_rates(self, control_data, treatment_data):
        """
        Test statistical significance of conversion rate differences.
        
        Args:
            control_data (pandas.DataFrame): Control group data
            treatment_data (pandas.DataFrame): Treatment group data
            
        Returns:
            dict: Test results for conversion rates
        """
        # Calculate conversion rates
        control_conversions = control_data['converted'].sum() if 'converted' in control_data.columns else 0
        control_total = len(control_data)
        control_rate = control_conversions / control_total
        
        treatment_conversions = treatment_data['converted'].sum() if 'converted' in treatment_data.columns else 0
        treatment_total = len(treatment_data)
        treatment_rate = treatment_conversions / treatment_total
        
        # Create contingency table
        contingency_table = np.array([
            [control_conversions, control_total - control_conversions],
            [treatment_conversions, treatment_total - treatment_conversions]
        ])
        
        # Chi-square test
        chi2, p_value, dof, expected = chi2_contingency(contingency_table)
        
        # Effect size
        h = 2 * (np.arcsin(np.sqrt(treatment_rate)) - np.arcsin(np.sqrt(control_rate)))
        
        # Confidence interval
        diff = treatment_rate - control_rate
        se_diff = np.sqrt((control_rate * (1 - control_rate) / control_total) + 
                         (treatment_rate * (1 - treatment_rate) / treatment_total))
        
        z_score = norm.ppf(1 - self.alpha/2)
        ci_lower = diff - z_score * se_diff
        ci_upper = diff + z_score * se_diff
        
        results = {
            'metric': 'conversion_rate',
            'control_rate': control_rate,
            'treatment_rate': treatment_rate,
            'difference': diff,
            'relative_lift': (diff / control_rate) * 100 if control_rate > 0 else 0,
            'p_value': p_value,
            'chi2_statistic': chi2,
            'effect_size_h': h,
            'confidence_interval': (ci_lower, ci_upper),
            'is_significant': p_value < self.alpha,
            'sample_sizes': {'control': control_total, 'treatment': treatment_total}
        }
        
        return results
    
    def test_unsubscribe_rates(self, control_data, treatment_data):
        """
        Test statistical significance of unsubscribe rate differences.
        
        Args:
            control_data (pandas.DataFrame): Control group data
            treatment_data (pandas.DataFrame): Treatment group data
            
        Returns:
            dict: Test results for unsubscribe rates
        """
        # Calculate unsubscribe rates
        control_unsubs = control_data['unsubscribed'].sum() if 'unsubscribed' in control_data.columns else 0
        control_total = len(control_data)
        control_rate = control_unsubs / control_total
        
        treatment_unsubs = treatment_data['unsubscribed'].sum() if 'unsubscribed' in treatment_data.columns else 0
        treatment_total = len(treatment_data)
        treatment_rate = treatment_unsubs / treatment_total
        
        # Create contingency table
        contingency_table = np.array([
            [control_unsubs, control_total - control_unsubs],
            [treatment_unsubs, treatment_total - treatment_unsubs]
        ])
        
        # Chi-square test
        chi2, p_value, dof, expected = chi2_contingency(contingency_table)
        
        # Effect size
        h = 2 * (np.arcsin(np.sqrt(treatment_rate)) - np.arcsin(np.sqrt(control_rate)))
        
        # Confidence interval
        diff = treatment_rate - control_rate
        se_diff = np.sqrt((control_rate * (1 - control_rate) / control_total) + 
                         (treatment_rate * (1 - treatment_rate) / treatment_total))
        
        z_score = norm.ppf(1 - self.alpha/2)
        ci_lower = diff - z_score * se_diff
        ci_upper = diff + z_score * se_diff
        
        results = {
            'metric': 'unsubscribe_rate',
            'control_rate': control_rate,
            'treatment_rate': treatment_rate,
            'difference': diff,
            'relative_lift': (diff / control_rate) * 100 if control_rate > 0 else 0,
            'p_value': p_value,
            'chi2_statistic': chi2,
            'effect_size_h': h,
            'confidence_interval': (ci_lower, ci_upper),
            'is_significant': p_value < self.alpha,
            'sample_sizes': {'control': control_total, 'treatment': treatment_total}
        }
        
        return results
    
    def run_complete_ab_analysis(self, control_data, treatment_data):
        """
        Run complete A/B test analysis for all metrics.
        
        Args:
            control_data (pandas.DataFrame): Control group data
            treatment_data (pandas.DataFrame): Treatment group data
            
        Returns:
            dict: Complete analysis results
        """
        print("Running comprehensive A/B test analysis...")
        
        results = {}
        
        # Test open rates
        if 'opened' in control_data.columns and 'opened' in treatment_data.columns:
            print("Analyzing open rates...")
            results['open_rates'] = self.test_open_rates(control_data, treatment_data)
        
        # Test click-through rates
        if 'clicked' in control_data.columns and 'clicked' in treatment_data.columns:
            print("Analyzing click-through rates...")
            results['click_rates'] = self.test_click_through_rates(control_data, treatment_data)
        
        # Test conversion rates
        if 'converted' in control_data.columns and 'converted' in treatment_data.columns:
            print("Analyzing conversion rates...")
            results['conversion_rates'] = self.test_conversion_rates(control_data, treatment_data)
        
        # Test unsubscribe rates
        if 'unsubscribed' in control_data.columns and 'unsubscribed' in treatment_data.columns:
            print("Analyzing unsubscribe rates...")
            results['unsubscribe_rates'] = self.test_unsubscribe_rates(control_data, treatment_data)
        
        self.test_results = results
        return results
    
    def create_results_summary(self, results):
        """
        Create a summary table of A/B test results.
        
        Args:
            results (dict): A/B test results
            
        Returns:
            pandas.DataFrame: Summary table
        """
        summary_data = []
        
        for metric_name, metric_results in results.items():
            summary_data.append({
                'Metric': metric_name.replace('_', ' ').title(),
                'Control Rate': f"{metric_results['control_rate']:.3f}",
                'Treatment Rate': f"{metric_results['treatment_rate']:.3f}",
                'Difference': f"{metric_results['difference']:.3f}",
                'Relative Lift %': f"{metric_results['relative_lift']:.1f}%",
                'P-value': f"{metric_results['p_value']:.4f}",
                'Significant': '✓' if metric_results['is_significant'] else '✗',
                'CI Lower': f"{metric_results['confidence_interval'][0]:.3f}",
                'CI Upper': f"{metric_results['confidence_interval'][1]:.3f}"
            })
        
        return pd.DataFrame(summary_data)
    
    def visualize_ab_results(self, results, save_path=None):
        """
        Create visualizations for A/B test results.
        
        Args:
            results (dict): A/B test results
            save_path (str, optional): Path to save the visualization
        """
        n_metrics = len(results)
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('A/B Test Results Summary', fontsize=16, fontweight='bold')
        
        axes = axes.flatten()
        
        for i, (metric_name, metric_results) in enumerate(results.items()):
            if i >= 4:  # Only plot first 4 metrics
                break
                
            ax = axes[i]
            
            # Create bar plot
            groups = ['Control', 'Treatment']
            rates = [metric_results['control_rate'], metric_results['treatment_rate']]
            colors = ['lightblue', 'lightcoral']
            
            bars = ax.bar(groups, rates, color=colors, alpha=0.7)
            
            # Add value labels on bars
            for bar, rate in zip(bars, rates):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{rate:.3f}', ha='center', va='bottom')
            
            # Add significance indicator
            significance_text = "Significant" if metric_results['is_significant'] else "Not Significant"
            significance_color = "green" if metric_results['is_significant'] else "red"
            
            ax.text(0.5, 0.95, significance_text, transform=ax.transAxes,
                   ha='center', va='top', fontweight='bold', color=significance_color)
            
            # Format title and labels
            ax.set_title(f"{metric_name.replace('_', ' ').title()}\\n"
                        f"Lift: {metric_results['relative_lift']:.1f}% "
                        f"(p={metric_results['p_value']:.3f})")
            ax.set_ylabel('Rate')
            
            # Add confidence interval information
            ci_text = f"95% CI: [{metric_results['confidence_interval'][0]:.3f}, {metric_results['confidence_interval'][1]:.3f}]"
            ax.text(0.5, 0.05, ci_text, transform=ax.transAxes,
                   ha='center', va='bottom', fontsize=8)
        
        # Hide unused subplots
        for i in range(n_metrics, 4):
            axes[i].set_visible(False)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"A/B test visualization saved to {save_path}")
        
        plt.show()
    
    def generate_report(self, results, output_path=None):
        """
        Generate a comprehensive A/B test report.
        
        Args:
            results (dict): A/B test results
            output_path (str, optional): Path to save the report
            
        Returns:
            str: Report content
        """
        report = []
        report.append("=" * 60)
        report.append("A/B TEST ANALYSIS REPORT")
        report.append("=" * 60)
        report.append(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Confidence Level: {self.confidence_level * 100}%")
        report.append("")
        
        for metric_name, metric_results in results.items():
            report.append(f"\\n{metric_name.replace('_', ' ').upper()} ANALYSIS")
            report.append("-" * 40)
            
            report.append(f"Control Group:")
            report.append(f"  Sample Size: {metric_results['sample_sizes']['control']:,}")
            report.append(f"  Rate: {metric_results['control_rate']:.3f} ({metric_results['control_rate']*100:.1f}%)")
            
            report.append(f"\\nTreatment Group:")
            report.append(f"  Sample Size: {metric_results['sample_sizes']['treatment']:,}")
            report.append(f"  Rate: {metric_results['treatment_rate']:.3f} ({metric_results['treatment_rate']*100:.1f}%)")
            
            report.append(f"\\nResults:")
            report.append(f"  Absolute Difference: {metric_results['difference']:.3f}")
            report.append(f"  Relative Lift: {metric_results['relative_lift']:.1f}%")
            report.append(f"  P-value: {metric_results['p_value']:.4f}")
            report.append(f"  Statistical Significance: {'Yes' if metric_results['is_significant'] else 'No'}")
            report.append(f"  Effect Size (Cohen's h): {metric_results['effect_size_h']:.3f}")
            
            ci_lower, ci_upper = metric_results['confidence_interval']
            report.append(f"  95% Confidence Interval: [{ci_lower:.3f}, {ci_upper:.3f}]")
            
            # Interpretation
            report.append(f"\\nInterpretation:")
            if metric_results['is_significant']:
                direction = "increase" if metric_results['difference'] > 0 else "decrease"
                report.append(f"  The treatment shows a statistically significant {direction}")
                report.append(f"  in {metric_name.replace('_', ' ')} compared to the control group.")
            else:
                report.append(f"  No statistically significant difference detected between groups.")
        
        report.append("\\n" + "=" * 60)
        
        report_content = "\\n".join(report)
        
        if output_path:
            with open(output_path, 'w') as f:
                f.write(report_content)
            print(f"Report saved to {output_path}")
        
        return report_content


def main():
    """
    Example usage of the ABTestAnalyzer class.
    """
    # Initialize analyzer
    analyzer = ABTestAnalyzer(alpha=0.05)
    
    # Example: Calculate required sample size
    print("Sample Size Calculation:")
    baseline_rate = 0.25  # 25% open rate
    min_detectable_effect = 0.15  # 15% relative increase
    sample_size = analyzer.calculate_sample_size(baseline_rate, min_detectable_effect)
    
    print("\\nNote: This example requires actual A/B test data files.")
    print("Expected files: 'data/processed/control_group.csv' and 'data/processed/treatment_group.csv'")
    print("Or: 'data/processed/ab_test_combined.csv' with a 'group' column")


if __name__ == "__main__":
    main()
'''

# Save the A/B testing script
with open('ab_testing_analysis.py', 'w') as f:
    f.write(ab_testing_code)

print("Created ab_testing_analysis.py - A/B testing statistical analysis module")
print("File size:", len(ab_testing_code), "characters")