from setuptools import setup, find_packages

setup(
    name="automatic-checkin",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "selenium>=4.0.0",
        "schedule>=1.1.0",
    ],
    entry_points={
        'console_scripts': [
            'auto-checkin=main:main',
        ],
    },
    author="HubForge",
    author_email="hubforge@example.com",
    description="Automatic check-in system for web and mobile applications",
    keywords="automation, check-in, scheduler",
    python_requires=">=3.6",
)
