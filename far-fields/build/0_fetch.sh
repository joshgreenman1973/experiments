#!/bin/sh
# Downloads the raw inputs (about 700 MB) into $FF_RAW (default: far-fields/raw, not committed).
set -e; R=${FF_RAW:-$(dirname "$0")/../raw/}; mkdir -p "$R/cal" "$R/cg" "$R/glw"; cd "$R"
F=https://bulks-faostat.fao.org/production
curl -fL -o tm.zip "$F/Trade_DetailedTradeMatrix_E_All_Data_(Normalized).zip" &
curl -fL -o qcl.zip "$F/Production_Crops_Livestock_E_All_Data_(Normalized).zip" &
curl -fL -o fbs.zip "$F/FoodBalanceSheets_E_All_Data_(Normalized).zip" &
for a in CTL PGS CHK; do curl -fL -o glw/$a.tif https://storage.googleapis.com/fao-gismgr-glw4-2020-data/DATA/GLW4-2020/MAPSET/D-DA/GLW4-2020.D-DA.$a.tif & done
curl -fL -o cg/ha.zip https://ndownloader.figshare.com/files/56138933 &
N=https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson
curl -fL -o ne50.json $N/ne_50m_admin_0_countries.geojson & curl -fL -o ne.json $N/ne_110m_admin_0_countries.geojson &
for c in wwh swh mai soy ri1 bar sor sun rap nut bea pot cas; do curl -fL -o cal/${c}_rf.nc4 "https://zenodo.org/api/records/5062513/files/${c}_rf_ggcmi_crop_calendar_phase3_v1.01.nc4/content" & done; wait
unzip -p qcl.zip 'Production_Crops_Livestock_E_All_Data_(Normalized).csv' | LC_ALL=C grep -E '"(Yield|Production|Area harvested)"' > qcl_all.csv
unzip -p fbs.zip 'FoodBalanceSheets_E_All_Data_(Normalized).csv' | LC_ALL=C grep -E '"(Feed|Domestic supply quantity)"' | LC_ALL=C grep -E '"202[234]"' > fbs_f.csv
mkdir -p fish/tp fish/gp; D=https://www.fao.org/fishery/static/Data
curl -fL -o fish/tp.zip $D/FI_Trade_Partners_2026.1.0.zip && unzip -oq fish/tp.zip -d fish/tp
curl -fL -o fish/gp.zip $D/GlobalProduction_2026.1.0.zip && unzip -oq fish/gp.zip -d fish/gp
curl -fL -o fish/areas.json "https://www.fao.org/fishery/geoserver/fifao/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=fifao:FAO_AREAS_ERASE_LOWRES&outputFormat=json&CQL_FILTER=F_LEVEL=%27MAJOR%27"
