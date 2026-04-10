from setuptools import setup, find_packages  # pyright: ignore[reportMissingModuleSource]

with open("requirements.txt") as f:
    requirements = f.read().splitlines()

setup(
    name="anime-recommender",
    version="0.1.0",
    author="Vamshi",
    packages=find_packages(),
    install_requires=requirements,
)