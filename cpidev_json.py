"""
Cisco Prime Devices
Download list of devices from Cisco Prime and save it in CSV format
json version
Created by: Michael Mikulic

"""


import requests
import getpass
# import untangle
import collections
import csv
import json
import sys

CiscoDevice = collections.namedtuple(
    'CiscoDevice',
    'deviceName, deviceType, ipAddress, partNumber, serialNumber, stackMember, softwareVersion, softwareType, reachability')

cpi_url = "x"
DATA_URL = "/webacs/api/v4/data/Devices.json?.full=true&.maxResults=1000"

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
    filename = "cpi_req.temp" + ".json"
    with open(filename, "w") as fout:
        fout.write(req.text)
    return filename


def json_into_table(jsonfilename):
    try:
        with open(jsonfilename, "r") as json_file:
            rawdata = json.load(json_file)
        
        for entity in rawdata["queryResponse"]["entity"]:
            devicesDTO = entity["devicesDTO"]
            if "manufacturerPartNrs" in devicesDTO:
                for manufacturerPartNr in devicesDTO["manufacturerPartNrs"]["manufacturerPartNr"]:
                    device = CiscoDevice(deviceName=devicesDTO["deviceName"],
                                        deviceType=devicesDTO["deviceType"],
                                        ipAddress=devicesDTO["ipAddress"],
                                        softwareVersion=devicesDTO["softwareVersion"] if "softwareVersion" in devicesDTO else "nil",
                                        softwareType=devicesDTO["softwareType"] if "softwareType" in devicesDTO else "nil",
                                        partNumber=manufacturerPartNr["partNumber"] if "partNumber" in manufacturerPartNr else "nil",
                                        serialNumber=manufacturerPartNr["serialNumber"] if "serialNumber" in manufacturerPartNr else "nil",
                                        stackMember=manufacturerPartNr["name"] if "name" in manufacturerPartNr else "nil",
                                        reachability=devicesDTO["reachability"])
                    yield device
        

    except IOError:
        exit("ERROR: File operation failed.")
    

def info_from_cisco():
    pass


def save_csv(name, data):
    csvfilename = name.replace(".json", ".csv")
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
    except IOError:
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
        if len(sys.argv) < 1:
            cpi_json_filename = sys.argv[1]
            cpi_url = "json"
        else:
            cpi_address, cpi_login, cpi_passwd, proxy = credentials('creds.txt')
        # cpi_address = input("Address of Cisco Prime Infrastructure: ")
            if cpi_address:
                # proxy = input("Proxy: ")
                # cpi_login = input("Username: ")
                # cpi_passwd = getpass.getpass()
                cpi_url = f"https://{cpi_login}:{cpi_passwd}@{cpi_address}{DATA_URL}"
                http_url = f"https://{cpi_address}{DATA_URL}"
                print("URL je " + http_url)
            else:
                cpi_url = "json"
                cpi_json_filename = input("Filename of json file from CPI: ")
        if cpi_url:
            input("Press any key to continue...")
        else:
            exit("No File was given.")
        if cpi_url != "json":
            cpi_json_filename = cpi_request(cpi_url, proxy)
        else:
            cpi_address = cpi_json_filename
        cpi_devices = json_into_table(cpi_json_filename)
        # print(cpi_devices)
        # print("Downloaded {} devices.".format(len(list(cpi_devices))))
        info_from_cisco()  # TODO
        csvfilename, devcount = save_csv(cpi_json_filename, cpi_devices)
        print("Devices ({}) were imported from {} and saved in {}.".format(devcount, cpi_address, csvfilename))
    except KeyboardInterrupt:
        exit('\nCanceled by user [Ctrl+C]')


if __name__ == '__main__':
    main()
