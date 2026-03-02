#!/usr/bin/env python3
"""SessionMirror setup."""
from setuptools import setup, find_packages

setup(
    name="sessionmirror",
    version="1.0.0",
    description="Session context capture and restore for AI agents",
    author="ATLAS (Team Brain)",
    maintainer="Logan Smith / Metaphy LLC",
    py_modules=["sessionmirror"],
    entry_points={"console_scripts": ["sessionmirror=sessionmirror:main"]},
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 4 - Beta",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
    ],
)
