#######################################################################
# Copyright (c) 2022 cisco Systems, Inc. - All Rights Reserved
# Unauthorized copying of this file,
# via any medium is strictly prohibited
# Proprietary and confidential
#######################################################################
__author__ = "Vishwajeeth Mandalika"
__copyright__ = "Copyright 2022, cisco Systems, Inc"
__credits__ = ["Vishwajeeth Mandalika"]
__version__ = "1.0.0"
__maintainer__ = " Vishwajeeth Mandalika"
__email__ = " vmadalik@cisco.com"
__status__ = "Development"

import requests
import json
import urllib3
import os
import csv
import getpass
import pprint

apic_cookie = {}


def apic_login(apic_url: str, username: str, password: str) -> dict:
    credentials = {"aaaUser": {"attributes": {"name": username, "pwd": password}}}
    json_credentials = json.dumps(credentials)
    base_url = "https://" + apic_url + "/api/aaaLogin.json"
    print("\nLogging into APIC " + apic_url)
    login_response = requests.post(base_url, data=json_credentials, verify=False)
    if (
        login_response.status_code != 200
        or "error" in login_response.json()["imdata"][0]
    ):
        raise Exception(
            "Authentication Failure with the following error ",
            str(login_response.json()["imdata"][0]["error"]),
        )
    login_response_json = json.loads(login_response.text)  # type:ignore
    token = login_response_json["imdata"][0]["aaaLogin"]["attributes"]["token"]
    apic_cookie["APIC-Cookie"] = token
    return apic_cookie


def apic_query(apic_url: str, path: str, cookie: dict):
    base_url = "https://" + apic_url + path
    print("Querying..." + base_url)
    get_response = requests.get(base_url, cookies=cookie, verify=False)
    inventory = get_response.json()
    csvfile = "Inventory_" + apic_url + ".csv"
    try:
        with open(csvfile, "w") as csv_file:
            fieldnames = [
                "address",
                "clusterTimeDiff",
                "lastRebootTime",
                "id",
                "state",
                "role",
                "configIssues",
                "tepPool",
                "inbMgmtGateway6",
                "dn",
                "enforceSubnetCheck",
                "bootstrapState",
                "controlPlaneMTU",
                "rldirectMode",
                "modTs",
                "oobMgmtAddr6Mask",
                "unicastXrEpLearnDisable",
                "inbMgmtGateway",
                "mode",
                "siteId",
                "rlRoutableMode",
                "fabricId",
                "oobMgmtAddrMask",
                "inbMgmtAddr6Mask",
                "oobMgmtAddr6",
                "rlOperPodId",
                "lcOwn",
                "remoteNode",
                "version",
                "oobMgmtGateway",
                "oobMgmtGateway6",
                "status",
                "serial",
                "systemUpTime",
                "fabricDomain",
                "fabricMAC",
                "nameAlias",
                "oobMgmtAddr",
                "monPolDn",
                "serverType",
                "nodeType",
                "currentTime",
                "inbMgmtAddrMask",
                "lastResetReason",
                "remoteNetworkId",
                "inbMgmtAddr6",
                "name",
                "childAction",
                "inbMgmtAddr",
                "podId",
                "etepAddr",
                "virtualMode",
            ]
            writer = csv.DictWriter(csv_file, fieldnames, extrasaction="ignore")
            writer.writeheader()
            for data in inventory["imdata"]:
                for value in data.values():
                    for value2 in value.values():
                        writer.writerow(value2)
    except IOError as e:
        print("I/O error", str(e))


def apic_logout(apic_url: str, cookie: dict):
    base_url = "https://" + apic_url + "/api/aaaLogout.json"
    print("Logging out of APIC " + apic_url)
    post_response = requests.post(base_url, cookies=cookie, verify=False)
    if post_response.status_code != 200:
        raise Exception(
            "Logout Failure with the following error ", post_response.status_code
        )
    print("Logout successfull")


def main():
    print("*" * 60)
    print(
        "THIS TOOL IS USED TO COLLECT THE INVENTORY OF ALL ACI FABRICS THROUGH A CSV FILE INPUT."
    )
    print("*" * 60)
    while True:
        filenamecsv = input(
            "Enter the path of the CSV files with APIC IPs, Usernames and Password:"
        )
        if os.access(filenamecsv, os.W_OK):
            break
        print(filenamecsv, "is not a valid path")
    print(filenamecsv, "is a valid path")
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)  # type: ignore
    with open(filenamecsv, newline="") as csvfile:
        csvreader = csv.reader(csvfile)
        for row in csvreader:
            apic_url = row[0]
            if not row[1]:
                print(
                    "The username cell in the CSV file is empty for the APIC" + apic_url
                )
                username = input("Enter password for the APIC " + apic_url + ":")
            else:
                username = row[1]
            if not row[3]:
                print(
                    "The password cell in the CSV file is empty for the APIC" + apic_url
                )
                print("********Typed Password will not show for security*******")
                password = getpass.getpass(
                    "Enter password for the APIC " + apic_url + ":"
                )
            else:
                password = row[3]
            path2 = "/api/class/topSystem.json"
            apic_login(apic_url, username, password)
            apic_query(apic_url, path2, apic_cookie)
            # apic_createexcel sheet()
            apic_logout(apic_url, apic_cookie)
    print("\n")
    print("*" * 60)
    print(
        "The files are stored in the same directory from where you are RUNNING this script "
        + os.getcwd()
    )
    print("*" * 60)
    print("\n")


if __name__ == "__main__":
    main()
