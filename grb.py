# coding: utf-8
###########################################################################
# SITE           : OPM
# PROJECT        : WIVONA
# FILE           : grb.py
# AUTHOR         : Renaud.Savalle@obspm.fr
# LANGUAGE       : Python3
# REQUIREMENTS   : pyvo 1.7
# DESCRIPTION    : Query relational registry for data collections related to GRBs,
#                : query first service found with SCS, save results
#                : display results in PRISM Object List
###########################################################################

# Import VO packages
try:
    import pyvo, astropy, astroquery


except Exception as e:
    print('ERROR Importing VO modules: ', str(e))
else:
    print('import OK')

print('Using pyvo version ', pyvo.version.version)
print('Using astropy version ', astropy.version.version)
print('Using astroquery version ', astroquery.version.version)



import warnings
from astropy.utils.exceptions import AstropyWarning
from astropy.coordinates import SkyCoord
import astropy.units as u

import Prism_ListObj

warnings.simplefilter('ignore', category=AstropyWarning)

from pyvo import registry

# UAT term to search for
term = 'gamma-ray-bursts'

# Search resources about UAT term
res = registry.search(registry.UAT(term))

print(f'{len(res)} resources found about {term}')

# Show resources found
for i, r in enumerate(res, start=0):
    print(f'{i} {r.short_name} {r.res_title}')

# Type of service to look for
type = 'conesearch'

# coordinates for conesearch
coords = (179.1, 65.2)

# Select resources to query
res1 = [res[0]]  # , res[1]]

# Query found resources for services of a certain type
for r in res1:
    try:

        svc = r.get_service(service_type=type)
        print(f'Querying {svc}')

        results = svc.search(pos=coords, sr=10.0)
        print(f'Received {len(results)} rows')
        table = results.to_table()
        print(table)
    except ValueError:
        # print('no matching interface for {svc}')
        pass

# Save results to CSV file        
from astropy.io import ascii

data_path = ''
filename_csv = data_path + 'grb.csv'
table.write(filename_csv, format='csv', overwrite=True)
print(f'Saved CSV file to {filename_csv}')

# Save results to VOTable file
from astropy.io.votable import from_table

filename_vot = data_path + 'grb.vot'
vot = from_table(table)
vot.to_xml(filename_vot)
print(f'Saved VOT file to {filename_vot}')

count=len(table)

print('Preparing OBJL')
Prism_ListObj.Clear() # Clear PRISM OBJL

nb_objs = min(count,1000) # max 1000 results are returned, pagination necessary for more


for o in range(nb_objs):

    obj = table[o]

    # Extract obj params
    name = obj['GRB']
    ra_deg = obj['_RA']
    dec_deg = obj['_DE']
    mag = 99.0 # obj['mag_last']
    comment = obj['Ref'] # obj['phot_class']

    # Convert coordinates from decimal deg to PRISM OBJL format
    # Input exxample : RA=279.23473479 Dec=38.78368896
    coord = SkyCoord(ra=ra_deg * u.degree, dec=dec_deg * u.degree, frame='icrs')

    # Conversion en h m s and d m s
    ra = coord.ra.to_string(unit=u.hour, sep=' ')
    dec = coord.dec.to_string(unit=u.deg, sep=' ')

    #print(f'ra={ra} dec={dec}')

    Prism_ListObj.AddObj(f'{name}', f'{ra}', f'{dec}', f'{mag}', f'{comment}')

# Update PRISM OBJL
print('Updating OBJL')
Prism_ListObj.MajCdc()

# Display PRISM OBJL
print('Displaying OBJL')
Prism_ListObj.AffList()

