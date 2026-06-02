from setuptools import setup, find_packages

setup(
    name="python-automation-framework",
    version="1.0.0",
    description="Python Selenium Test Automation Framework",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="Automation Team",
    author_email="automation@company.com",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.8",
    install_requires=[
        "selenium>=4.18.1",
        "pytest>=8.1.1",
        "pytest-html>=4.1.1",
        "pytest-xdist>=3.5.0",
        "pytest-rerunfailures>=12.0",
        "allure-pytest>=2.13.2",
        "webdriver-manager>=4.0.1",
        "pandas>=2.2.1",
        "openpyxl>=3.1.2",
        "requests>=2.31.0",
        "PyYAML>=6.0.1",
        "jsonschema>=4.21.1",
        "pillow>=10.2.0",
        "configparser>=6.0.1",
        "python-dotenv>=1.0.1",
        "psutil>=5.9.8",
        "lxml>=5.1.0",
        "beautifulsoup4>=4.12.3",
        "pydantic>=2.6.4",
        "loguru>=0.7.2",
        "pytest-parallel>=0.1.1",
        "pytest-timeout>=2.3.1",
        "parameterized>=0.9.0"
    ],
    extras_require={
        "dev": [
            "pytest-cov>=4.0.0",
            "black>=24.1.1",
            "flake8>=7.0.0",
            "mypy>=1.8.0",
            "pre-commit>=3.6.2"
        ]
    },
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Testing",
        "Topic :: Software Development :: Quality Assurance"
    ],
    entry_points={
        "console_scripts": [
            "run-tests=src.core.test_runner:main",
        ],
    }
)