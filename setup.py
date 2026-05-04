from setuptools import find_packages, setup


setup(
    name="insighta-cli",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "requests",
        "rich",
        "pydantic-settings",
        "python-dotenv",
    ],
    entry_points={
        "console_scripts": [
            "insighta=insighta.main:main",
        ],
    },
)