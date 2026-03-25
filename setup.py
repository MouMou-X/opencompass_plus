from setuptools import setup, find_packages

setup(
    name='opencompass-plus',
    version='0.1.0',
    description='OpenCompass enhancement package for secondary development',
    python_requires='>=3.8.0',
    packages=find_packages(),
    install_requires=[
        'opencompass',
    ],
)
