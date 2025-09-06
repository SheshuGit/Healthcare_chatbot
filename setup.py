#!/usr/bin/env python3
"""
Setup script for Healthcare Management Chatbot
"""

import os
import sys
from setuptools import setup, find_packages

# Read the README file
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements
def read_requirements():
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="healthcare-chatbot-rag",
    version="1.0.0",
    author="Healthcare AI Team",
    author_email="contact@healthcare-ai.com",
    description="A healthcare management chatbot system with RAG technology",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/healthcare-ai/chatbot-rag",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Healthcare Industry",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=6.0",
            "black>=22.0",
            "flake8>=4.0",
            "mypy>=0.950",
        ],
    },
    entry_points={
        "console_scripts": [
            "healthcare-chatbot=app:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.md", "*.txt", "*.yml", "*.yaml"],
    },
    keywords="healthcare, chatbot, rag, medical, ai, streamlit, langchain",
    project_urls={
        "Bug Reports": "https://github.com/healthcare-ai/chatbot-rag/issues",
        "Source": "https://github.com/healthcare-ai/chatbot-rag",
        "Documentation": "https://github.com/healthcare-ai/chatbot-rag/wiki",
    },
)
