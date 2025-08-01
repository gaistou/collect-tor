# code légèrement modifié de : https://github.com/dgoulet/tor-parser

import os, sys
import stem
import urllib.request
import tarfile
import pandas as pd
import json
import shutil

from stem.descriptor import DocumentHandler, parse_file

def dl_server_descriptors(output_dir, year, month):
    """ Download server descriptors from CollecTor. """
    url = "https://collector.torproject.org/archive/relay-descriptors/server-descriptors"
    filename = "server-descriptors-%s-%s.tar.xz" % (year, month)

    save_dir_path = output_dir + "/server-descriptors"
    if not os.path.isdir(save_dir_path):
        os.mkdir(save_dir_path)
    save_path = "%s/%s" % (save_dir_path, filename)
    if os.path.isfile(save_path):
        print("  [+] Server descriptors %s found" % (save_path))
        return save_path
    # Check if the directory exists.
    if os.path.isdir("%s" % (save_path[:-7])):
        print("  [+] Server descriptors %s found" % (save_path[:-7]))
        return save_path

    print("  [+] Downloading server descriptors %s/%s" % (url, filename))
    try:
        request = urllib.request.urlopen("%s/%s" % (url, filename))
        if request.code != 200:
            print("  [-] Unable to fetch server descriptors %s at %s" % \
                  (filename, url))
            return None
    except Exception as e:
        print("  [-] Unable to fetch %s/%s" % (url, filename))
        return None
    fp = open(save_path, "wb+")
    fp.write(request.read())
    fp.close()
    return save_path

def dl_consensus(output_dir, year, month):
    """ Download consensus from CollecTor. """
    url = "https://collector.torproject.org/archive/relay-descriptors/consensuses"
    filename = "consensuses-%s-%s.tar.xz" % (year, month)

    save_dir_path = output_dir + "/consensuses"
    if not os.path.isdir(save_dir_path):
        os.mkdir(save_dir_path)
    save_path = "%s/%s" % (save_dir_path, filename)
    if os.path.isfile(save_path):
        print("  [+] Consensus %s found" % (save_path))
        return save_path
    # Check if the directory exists.
    if os.path.isdir("%s" % (save_path[:-7])):
        print("  [+] Consensus %s found" % (save_path[:-7]))
        return save_path

    print("  [+] Downloading consensus %s/%s" % (url, filename))
    try:
        request = urllib.request.urlopen("%s/%s" % (url, filename))
        if request.code != 200:
            print("  [-] Unable to fetch consensus %s at %s" % (filename, url))
            return None
    except Exception as e:
        print("  [-] Unable to fetch %s/%s" % (url, filename))
        return None

    fp = open(save_path, "wb+")
    fp.write(request.read())
    fp.close()
    return save_path

def dl_extra_infos(output_dir, year, month):
    """ Download extra infos from CollecTor. """
    url = "https://collector.torproject.org/archive/relay-descriptors/extra-infos"
    filename = "extra-infos-%s-%s.tar.xz" % (year, month)

    save_dir_path = output_dir + "/extra-infos"
    if not os.path.isdir(save_dir_path):
        os.mkdir(save_dir_path)
    save_path = "%s/%s" % (save_dir_path, filename)
    if os.path.isfile(save_path):
        print("  [+] Extra infos %s found" % (save_path))
        return save_path
    # Check if the directory exists.
    if os.path.isdir("%s" % (save_path[:-7])):
        print("  [+] Extra infos %s found" % (save_path[:-7]))
        return save_path

    print("  [+] Downloading extra infos %s/%s" % (url, filename))
    try:
        request = urllib.request.urlopen("%s/%s" % (url, filename))
        if request.code != 200:
            print("  [-] Unable to fetch extra infos %s at %s" % (filename, url))
            return None
    except Exception as e:
        print("  [-] Unable to fetch %s/%s" % (url, filename))
        return None
    fp = open(save_path, "wb+")
    fp.write(request.read())
    fp.close()
    return save_path

def uncompress(path, dst):
    # Remove .tar.xz
    dirname = path[:-7]
    if os.path.isdir(dirname):
        return
    print("  [+] Uncompressing %s into %s/%s" % (path, dst, dirname))
    with tarfile.open(path) as f:
        f.extractall(dst)

def get_previous_data(output_dir, year, month, day):
    # If day is undefined or if day is 1, we have to get the previous month
    # server descriptors data to get the descriptors.
    prev_sd_path = prev_ei_path = None
    if day == 0 or day == 1:
        prev_year = year
        prev_month = month
        if month == 1:
            prev_year -= 1
            prev_month = 12
        else:
            prev_month -= 1
        str_month = str(prev_month)
        if prev_month < 10:
            str_month = "0%d" % (prev_month)
        prev_sd_path = dl_server_descriptors(output_dir, prev_year, str_month)
        prev_ei_path = dl_extra_infos(output_dir, prev_year, str_month)
    return prev_sd_path, prev_ei_path

def create_csv_file(output_dir, year, month, day, hour):
    # Process the consensuses that we are interested in.
    csv_filename = output_dir + '/data/relays-%s-%s-%s-%s-00-00.csv' % \
            (year, month, day, hour)
    if os.path.exists(csv_filename):
        print("  [+] CSV %s exists, skipping!" % (csv_filename))
        return None
    csv = open(csv_filename, 'w+')
    print("  [+] Creating CSV file %s" % (csv_filename))
    csv.write('nickname,fingerprint,or_addresses,running,flags,observed_bandwidth,exit_policy,contact,platform,version,alleged_family\n')
    return csv

def client_ips_to_string(ei_dict, sep):
    l = []
    for key, value in ei_dict.items():
        l.append('%s:%s' % (key, value))
    return sep.join(l)

def write_csv_data(output_dir, consensus, sd_path, prev_sd_path, ei_path, prev_ei_path, year, month, day, hour):
    """ Write data from consensus to CSV file """
    csv_fp = create_csv_file(output_dir, year, month, day, hour)
    if csv_fp is None:
        # CSV file already exists.
        return None

    for desc in consensus.routers.values():
        # Check for longitude and latitude. Without this, the entry is useless.
        """         lon, lat = False
        if lon is False and lat is False:
            continue """
        
        lon = False
        lat = False

        # quelle différence avec le digest ? aucune ?
        fp = desc.fingerprint
        digest = desc.digest.lower()

        sd_filename = "%s/%s/%s/%s" % (sd_path[:-7], digest[0], digest[1], digest)
        try:
            sd = next(parse_file(sd_filename))
        except Exception as e:
            if prev_sd_path is None:
                continue
            sd_filename = "%s/%s/%s/%s" % (prev_sd_path[:-7], digest[0], digest[1], digest)
            try:
                sd = next(parse_file(sd_filename))
            except Exception as e:
                print("  [-] Server descriptor %s not found" % (digest))
                continue

        # Open extra info.
        entry_ips = ""
        dir_ips = ""
        if sd.extra_info_digest is not None:
            digest = sd.extra_info_digest.lower()
            ei_filename = "%s/%s/%s/%s" % (ei_path[:-7], digest[0], digest[1], digest)
            try:
                ei = next(parse_file(ei_filename))
            except Exception as e:
                if prev_ei_path is None:
                    continue
                ei_filename = "%s/%s/%s/%s" % (prev_ei_path[:-7], digest[0], digest[1], digest)
                try:
                    ei = next(parse_file(ei_filename))
                except Exception as e:
                    print("  [-] Extra info %s not found" % (ei_filename))
                    continue
            try:
                # Any Guard client ips?
                if ei.entry_ips is not None and len(ei.entry_ips) != 0:
                    entry_ips = client_ips_to_string(ei.entry_ips, "|")
            except Exception as e:
                pass
            try:
                # Any Directory client ips?
                if ei.dir_v3_requests is not None and len(ei.dir_v3_requests) != 0:
                    dir_ips = client_ips_to_string(ei.dir_v3_requests, "|")
            except Exception as e:
                pass

        # Get relay flags.
        flag = "M"
        if stem.Flag.AUTHORITY in desc.flags:
            flag += "|Authority"
        if stem.Flag.BADEXIT in desc.flags:
            flag += "|BadExit"
        if stem.Flag.BADDIRECTORY in desc.flags:
            flag += ""
        if stem.Flag.EXIT in desc.flags:
            flag += "|Exit"
        if stem.Flag.FAST in desc.flags:
            flag += "|Fast"
        if stem.Flag.GUARD in desc.flags:
            flag += "|Guard"
        if stem.Flag.HSDIR in desc.flags:
            flag += "|HSDir"
        if stem.Flag.NAMED in desc.flags:
            flag += ""
        if stem.Flag.NO_ED_CONSENSUS in desc.flags:
            flag += ""
        if stem.Flag.RUNNING in desc.flags:
            flag += "|Running"
            running = True
        if stem.Flag.STABLE in desc.flags:
            flag += "|Stable"
        if stem.Flag.STALE_DESC in desc.flags:
            flag += "|StaleDesc"
        if stem.Flag.UNNAMED in desc.flags:
            flag += ""
        if stem.Flag.V2DIR in desc.flags:
            flag += "|V2Dir"
        if stem.Flag.VALID in desc.flags:
            flag += "|Valid"

        if(sd.contact):
            contact = sd.contact.decode('utf-8')
        else: contact = ""

        if(sd.platform):
            platform = sd.platform.decode('utf-8')
        else: platform = ""

        # chaque noeud a une adresse principale dans desc.address, et de adresses secondaires dans or_adresses, on les met toutes dans une même liste
        # |nbrqz| est un séparateur arbitraire pour remplacer les "," qui posent problème dans le format csv
        or_addresses = []
        

        or_addresses = [f"{address[0]}:{address[1]}" for address in desc.or_addresses]
        or_addresses = [f"{desc.address}:{desc.or_port}"] + or_addresses
        or_addresses = str(or_addresses).replace(",","|nbrqz|")

        csv_fp.write("%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s\n" % (desc.nickname,
            desc.fingerprint, or_addresses, running, flag, sd.observed_bandwidth/1000.0/1000.0,
            str(sd.exit_policy).replace(", ","|nbrqz|"), contact.replace(",","|nbrqz|"), platform.replace(",", "|nbrqz|"),
            str(sd.tor_version).replace(",", "|nbrqz|"),str(sd.family).replace(",", "|nbrqz|")))
        
    csv_fp.close()

def make_monthly_csv(output_dir, year, month, day):
    """
    Create the CSV files for the given year/month. If day is defined, only
    create the file for that day else all the day at midnight.
    """
    match_found = False
    str_month = str(month)
    if month < 10:
        str_month = "0%d" % (month)
    consensus_path = dl_consensus(output_dir, year, str_month)
    if consensus_path is None:
        return None
    sd_path = dl_server_descriptors(output_dir, year, str_month)
    ei_path = dl_extra_infos(output_dir, year, str_month)
    if sd_path is None or ei_path is None:
        print("Unable to create CSV files for %s-%s" % (year, str_month))
        return None
    prev_sd_path, prev_ei_path = get_previous_data(output_dir, year, month, day)
    if prev_sd_path is not None:
        uncompress(prev_sd_path, output_dir + '/server-descriptors')
        uncompress(prev_ei_path, output_dir + '/extra-infos')
    uncompress(consensus_path, output_dir + '/consensuses')
    uncompress(sd_path, output_dir + '/server-descriptors')
    uncompress(ei_path, output_dir + '/extra-infos')
    # We have the data, let's create the csv files for the requested date.
    for dir_day in os.listdir('./%s' % (consensus_path[:-7])):
        str_day = str(day)
        if day < 10:
            str_day = "0%d" % (day)
        if day != 0 and str_day != dir_day:
            continue
        match_found = True
        for hour in range(24):
            str_hour = str(hour)
            if hour < 10:
                str_hour = "0%d" % (hour)
            consensus_pathname = \
                output_dir + "/consensuses/consensuses-%s-%s/%s/%s-%s-%s-%s-00-00-consensus" % \
                    (year, str_month, dir_day, year, str_month, dir_day, str_hour)
            print("  [+] Reading consensus %s" % (consensus_pathname))
            try:
                consensus = next(parse_file(consensus_pathname, document_handler = DocumentHandler.DOCUMENT))
            except Exception as e:
                print("  [-] Consensus %s not found. Skipping!" % (consensus_pathname))
                continue

            # Nullify the previous path if we aren't the first of the month.
            if dir_day != "01":
                prev_ei_path = None
                prev_sd_path = None
            write_csv_data(output_dir, consensus, sd_path, prev_sd_path, ei_path, prev_ei_path,
                    str(year), str_month, dir_day, str_hour)

    if match_found is False:
        print("  [-] Date not found in consensus")
    """ # Cleanup consensus and server descriptors for this month.
    shutil.rmtree(consensus_path)
    shutil.rmtree(sd_path)
    if prev_sd_path is not None:
        shutil.rmtree(prev_sd_path) """

def make_yearly_csv(output_dir, year):
    """ DOC DOC """
    for month in range(1, 13):
        make_monthly_csv(output_dir, year, month, 0)

def run(output_dir, year, month, day):
    """
    Using the given date, download the needed files and create the csv file(s).
    """

    csv_directory = output_dir + "/data"

    # Create the data repository
    if not os.path.isdir(csv_directory):
        os.mkdir(csv_directory)

    # download data and create csv files
    if month != 0:
        make_monthly_csv(output_dir, year, month, day)
    else:
        make_yearly_csv(output_dir, year)

def usage():
    print("Usage: %s <YEAR> [<MONTH> [<DAY>]]" % (sys.argv[0]))
    sys.exit(1)