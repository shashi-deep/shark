from setuptools import setup

def readme():
    with open('README.md', encoding='utf-8') as f:
        README = f.read()
    return README


setup(
    name="sharks",
    version="1.0.1",
    description="A Python package for data analysis.",
    long_description=readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/shashi-deep/shark",
    author="Showrya Deep Dulam",
    author_email="dulamshowryadeep@gmail.com",
    license="MIT",
    classifiers=[
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
    ],
    packages=["sharks"],
    include_package_data=True,
    install_requires=["numpy"],
    
)

