"""
Email Performance Optimization Project Setup

This setup.py file configures the email performance optimization package
for installation and distribution.

Author: Email Performance Optimization Project
Date: March 2025
"""

from setuptools import setup, find_packages
import os

# Read the README file for long description
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements from requirements.txt
def read_requirements():
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="email-performance-optimization",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@domain.com",
    description="A comprehensive email campaign performance optimization toolkit",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/email-performance-optimization",
    project_urls={
        "Bug Tracker": "https://github.com/yourusername/email-performance-optimization/issues",
        "Documentation": "https://github.com/yourusername/email-performance-optimization/wiki",
        "Source Code": "https://github.com/yourusername/email-performance-optimization",
    },
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Marketing Professionals", 
        "Topic :: Communications :: Email",
        "Topic :: Scientific/Engineering :: Information Analysis",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0", 
            "black>=23.0.0",
            "flake8>=6.0.0",
            "pre-commit>=3.3.0",
        ],
        "docs": [
            "sphinx>=7.1.0",
            "sphinx-rtd-theme>=1.3.0",
        ],
        "visualization": [
            "plotly-dash>=2.10.0",
            "dash-bootstrap-components>=1.4.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "email-optimize=src.main:main",
            "email-segment=src.segmentation.user_segmentation:main",
            "email-ab-test=src.ab_testing.statistical_analysis:main",
        ],
    },
    package_data={
        "email_performance_optimization": [
            "config/*.yaml",
            "data/sample/*.csv",
            "power_bi/*.pbix",
            "results/*.md",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords=[
        "email marketing",
        "a/b testing", 
        "user segmentation",
        "campaign optimization",
        "data analysis",
        "pandas",
        "beautiful soup",
        "power bi",
        "email analytics",
        "marketing automation",
    ],
    # Minimum versions for key dependencies
    install_requires=[
        "pandas>=1.5.0",
        "numpy>=1.24.0",
        "scipy>=1.10.0",
        "beautifulsoup4>=4.11.0",
        "requests>=2.28.0",
        "matplotlib>=3.6.0",
        "seaborn>=0.12.0",
        "scikit-learn>=1.2.0",
        "pyyaml>=6.0",
        "tqdm>=4.65.0",
    ],
)