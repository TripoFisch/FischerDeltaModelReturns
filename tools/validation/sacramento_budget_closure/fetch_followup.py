"""Bounded follow-up of links observed on official acquired pages."""
import sys
import fetch

fetch.SOURCES = {
    'natomas_field_map':'https://natomaswater.com/wp-content/uploads/2026/06/NCMWC_Field_Map_Final_update2024.pdf',
    'dwr_sutter_highwater_2006':'https://ferix.water.ca.gov/arcgis/rest/services/FERIX/HighWaterStaking/MapServer/26/query?where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&f=json',
    'natomas_sankey_project':'https://natomaswater.com/projects/sankey/',
    'natomas_pritchard_project':'https://natomaswater.com/projects/pritchard-lake/'
}
fetch.acquire(sys.argv[1])
