"""Setup script for video enhancer package"""

from setuptools import setup, find_packages

with open("requirements.txt") as f:
    requirements = f.read().splitlines()

setup(
    name="video-enhancer",
    version="0.1.0",
    description="Yoga video processing application with transcription and pose detection",
    packages=find_packages(),
    install_requires=requirements,
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "download-video=scripts.download_video:main",
        ],
    },
)