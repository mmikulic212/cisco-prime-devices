# cisco-prime-devices

Export devices from Cisco Prime

## Versions
- json (default)
- xml

## install
pip install .

### for xml version
in setup.py change :
'console_scripts': ['cpd=cpidev_json:main']
to:
'console_scripts': ['cpd=cpidev_xml:main']

## run
cpd -h