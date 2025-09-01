"""
Cisco Prime Devices
Download list of devices from Cisco Prime and save it in CSV format
xml version
Created by: Michael Mikulic

"""

import requests
import getpass
import untangle
import collections
import csv

CiscoDevice = collections.namedtuple(
    'CiscoDevice',
    'deviceName, deviceType, ipAddress, manufacturerPartNr, softwareVersion, softwareType')

cpi_url = "x"


def hello():
    print("----------------------------------------")
    print(" App for download data from Cisco Prime")
    print("----------------------------------------")
    print()


def cpi_request(url, socks=None):
    if socks:
        proxy = {
            'http': 'socks5://{}'.format(socks),
            'https': 'socks5://{}'.format(socks)
        }
    else:
        proxy = None
    # req = requests.get(url, verify=False)
    req = requests.get(url, verify=False, proxies=proxy)
    filename = "cpi_req.temp" + ".xml"
    with open(filename, "w") as fout:
        fout.write(req.text)
    return filename


def xml_into_table(xmlfilename):
    data = untangle.parse(xmlfilename)
    for entity in data.queryResponse.entity:
        if hasattr(entity.devicesDTO, "manufacturerPartNrs") == False:
            device = CiscoDevice(deviceName=entity.devicesDTO.deviceName.cdata if hasattr(entity.devicesDTO, "deviceName") else "nil",
                                 deviceType=entity.devicesDTO.deviceType.cdata if hasattr(entity.devicesDTO, "deviceType") else "nil",
                                 ipAddress=entity.devicesDTO.ipAddress.cdata if hasattr(entity.devicesDTO, "ipAddress") else "nil",
                                 manufacturerPartNr="nil",
                                 softwareVersion=entity.devicesDTO.softwareVersion.cdata if hasattr(entity.devicesDTO, "softwareVersion") else "nil",
                                 softwareType=entity.devicesDTO.softwareType.cdata if hasattr(entity.devicesDTO, "softwareType") else "nil")
            yield device
        else:
            for productid in entity.devicesDTO.manufacturerPartNrs.manufacturerPartNr:
                device = CiscoDevice(deviceName=entity.devicesDTO.deviceName.cdata if hasattr(entity.devicesDTO, "deviceName") else "nil",
                                     deviceType=entity.devicesDTO.deviceType.cdata if hasattr(entity.devicesDTO, "deviceType") else "nil",
                                     ipAddress=entity.devicesDTO.ipAddress.cdata if hasattr(entity.devicesDTO, "ipAddress") else "nil",
                                     manufacturerPartNr=productid.cdata,
                                     softwareVersion=entity.devicesDTO.softwareVersion.cdata if hasattr(entity.devicesDTO, "softwareVersion") else "nil",
                                     softwareType=entity.devicesDTO.softwareType.cdata if hasattr(entity.devicesDTO, "softwareType") else "nil")
                yield device


def info_from_cisco():
    pass


def save_csv(name, data):
    csvfilename = name.replace(".xml", ".csv")
    # csvfilename = "" + name + ".csv"
    try:
        with open(csvfilename, "w", newline='') as csvout:
            dev_keys = CiscoDevice._fields
            csvwriter = csv.DictWriter(csvout, dialect='excel', fieldnames=dev_keys)
            csvwriter.writeheader()
            devnum = 0
            for dev in data:
                devnum += 1
                csvwriter.writerow(dev._asdict())
    except IOError as err:
        exit("ERROR: File operation failed.")
    return csvfilename, devnum


def credentials(credfilename):  # function to get credential information from extra file
    ip = ""
    try:
        with open(credfilename, "r") as credfile:
            lines = credfile.readlines()
            ip = lines[0].strip()
            username = lines[1].strip()
            password = lines[2].strip()
            proxy = lines[3].strip()
    except Exception as e:
        pass
        # print("Error: {}".format(e))
    if not ip:
        print('You can provide credentials by file "{}":\n\
          ip\n\
          username\n\
          password\n\
          proxy\n'.format(credfilename))
        ip = input("IP address: ")
        username = input("Username: ")
        # password = input("Password: ")
        password = getpass.getpass()
        proxy = input("Proxy: ")
    return ip, username, password, proxy


def main():
    try:
        hello()
        cpi_address, cpi_login, cpi_passwd, proxy = credentials('creds.txt')
        # cpi_address = input("Address of Cisco Prime Infrastructure: ")
        if cpi_address:
            # proxy = input("Proxy: ")
            # cpi_login = input("Username: ")
            # cpi_passwd = getpass.getpass()
            cpi_url = "https://{}:{}@{}/webacs/api/v1/data/Devices?.full=true&.maxResults=1000".format(cpi_login, cpi_passwd, cpi_address)
            print("URL je " + cpi_url)
        else:
            cpi_url = "xml"
            cpi_xml_filename = input("Filename of xml file from CPI: ")
        if cpi_url:
            input("Press any key to continue...")
        else:
            exit("No File was given.")
        if cpi_url != "xml":
            cpi_xml_filename = cpi_request(cpi_url, proxy)
        cpi_devices = xml_into_table(cpi_xml_filename)
        # print(cpi_devices)
        # print("Downloaded {} devices.".format(len(list(cpi_devices))))
        info_from_cisco()  # TODO
        csvfilename, devcount = save_csv(cpi_xml_filename, cpi_devices)
        print("Devices ({}) were imported from {} and saved in {}.".format(devcount, cpi_address, csvfilename))
    except KeyboardInterrupt:
        exit('\nCanceled by user [Ctrl+C]')


if __name__ == '__main__':
    main()
