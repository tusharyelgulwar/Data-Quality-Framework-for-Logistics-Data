"""
Setup script for Data Quality Framework for Logistics Data
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="data-quality-framework",
    version="1.0.0",
    author="Data Engineering Team",
    author_email="data-team@company.com",
    description="A comprehensive data quality monitoring pipeline for logistics data",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/company/data-quality-framework",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Database",
        "Topic :: Scientific/Engineering :: Information Analysis",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.4.3",
            "pytest-cov>=4.1.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.5.0",
        ],
        "airflow": [
            "apache-airflow>=2.7.3",
        ],
        "powerbi": [
            "powerbiclient>=0.1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "data-quality-validate=data_validation:main",
            "data-quality-report=excel_export:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.sql", "*.ini", "*.txt"],
    },
    keywords="data-quality, logistics, validation, monitoring, sql-server, airflow, power-bi",
    project_urls={
        "Bug Reports": "https://github.com/company/data-quality-framework/issues",
        "Source": "https://github.com/company/data-quality-framework",
        "Documentation": "https://github.com/company/data-quality-framework/wiki",
    },
)
