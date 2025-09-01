from setuptools import setup
from version import __version__, __program_name__, __author__, __author_email__

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name=__program_name__,
    version=__version__,
    long_description=long_description,
    py_modules=['cpidev_json','version'],
    install_requires=['requests','untangle'],
    entry_points={
        'console_scripts': ['cpd=cpidev_json:main']
    },
    license='MIT',
    author=__author__,
    python_requires='>=3.6'
)
