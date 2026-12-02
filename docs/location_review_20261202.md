# Location review: 27 cases screened, three corrections applied

2 December 2026. The assistant visually inspected all 27 original stored points on OpenStreetMap, then re-read every listed Skiresort arrival page. The 8 distance flags overlap the 20 approximate corrections at Lagorai/Passo Brocon. This is an assistant visual screening with written observations, not human/team sign-off or elevation certification.

## Three corrections and their dependent inputs

Galtür was represented by a point in the Jamtal valley away from the Silvapark lift network. Lagorai/Passo Brocon used the Castello Tesino settlement. Monte Bondone used the Pala Granda/Tre Cime area south of the ski-lift network. These are now replaced by explicitly named source access references: Birkhahnbahn (Wirl), Malga Marande–Monte Agaro, and Palon (Vason).

| Area | Named access | Original point | Corrected point | Hotel entries before/after |
| --- | --- | --- | --- | --- |
| galtuer-silvapark | Birkhahnbahn - 4pers. High speed chairlift (detachable) with bubble | 46.919455, 10.170589 | 46.964650, 10.162246 | 4 / 4 |
| lagorai-passo-brocon-castello-tesino | Malga Marande-Monte Agaro - 4pers. Chairlift (fixed-grip) / Campo Scuola - People mover with cover | 46.060000, 11.640000 | 46.114673, 11.659797 | 0 / 0 |
| monte-bondone | Palon - 3pers. Chairlift (fixed-grip) | 45.988049, 11.031772 | 46.037953, 11.058284 | 6 / 12 |

Only these three latitude/longitude pairs change in the feature table and matching snow roster. Six feeder-city distances and the nearest-other-area statistic are recomputed where affected. Country assignment, prices, source-listed ski elevations and the 269-area selection are preserved. The repair notebook applies the retained review after its historical geocode rules, so a rerun retains the corrections.

Hotel entries were re-counted within 10 km at both old and new centres using the same retained snapshot for each area. The published old-centre counts reproduce in these snapshots. Galtür remains 4 and Brocon remains 0; Monte Bondone changes from 6 to 12. These are tagged OSM node/way hotel entries, not an exhaustive survey or proof of unique luxury properties. Untagged hotels are missing and duplicate real-world properties can be mapped as more than one OSM object.

The primary Overpass snapshots for Galtür and Monte Bondone report provider dates on 2 December. The fallback mirror for Brocon reports **15 July 2026**, despite retrieval on 2 December. That lag is retained explicitly, not presented as current hotel-market coverage. Counts and receipts can be reproduced offline from `data/config/location_review_hotels_snapshot_20261202.json`.

## Effect on price results

| Model | Group association before | After | CV RMSE before EUR | After EUR |
| --- | --- | --- | --- | --- |
| M2 | +27.55% | +27.55% | 15.32 | 15.32 |
| M3 | +26.17% | +26.17% | 11.97 | 11.97 |

The six sensitivity checks were rebuilt. Their map-exclusion scenario keeps the original review cohort, including corrected cases, so before/after comparisons use the same exclusions. The earlier summary is retained separately. The price association is descriptive; no snow variable or causal climate-risk premium is established.

## What the visual check does and does not settle

The distance flags were not all village geocodes. Glungezer, Kitzsteinhorn, Schilthorn and Titlis are summit markers; Pitztal is a glacier/upper-slope marker. Belpiano and Rosskopf also use mountain/slope positions. Other corrected positions are approximate village or access-vicinity markers.

Pila illustrates a separate issue: the nearby listed point belongs to the feeder-gondola corridor, not necessarily the base of the ski terrain. The Saas-Fee source reference is a car-park entry. Sainte-Foy's stored point identifies the main village area, distinct from the Bonconseil ski station. A short distance to a source entry does not prove an exact lower ski-base position or compatible altitude.

These other positions are retained with explicit role notes. They can identify the area or market vicinity; they must not silently be treated as interchangeable climate measurement sites. A CERRA grid point and its model elevation still need matching to an explicitly chosen site, with any resort-base elevation difference reported. No source-listed elevation was assigned to a coordinate merely because its resort ID matched.

## Row-by-row visual findings

| Area | Original point role | Map finding | Action | Access source | Map viewed |
| --- | --- | --- | --- | --- | --- |
| balme-les-autannes-vallorcine-le-tour | village_vicinity | Vallorcine/Le Plan Droit valley settlement, close to the listed access; approximate village marker. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/balme-les-autannes-vallorcine-le-tour/arrival-car/ | https://www.openstreetmap.org/?mlat=46.03&mlon=6.93#map=14/46.03000/6.93000 |
| belpiano-schoeneben-malga-san-valentino-haideralm | mountain_or_slope | On the mountain lift network west of Lake Resia, rather than the lakeside access; a ski-area marker, not a valley base. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/belpiano-schoeneben-malga-san-valentino-haideralm/arrival-car/ | https://www.openstreetmap.org/?mlat=46.8&mlon=10.51#map=14/46.80000/10.51000 |
| belvedere-col-rodella-ciampac-buffaure-canazei-campitello-alba-pozza-di-fassa | village_vicinity | Hillside just above Canazei; nearby access is in the town. One point cannot represent all four access settlements. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/belvedere-col-rodella-ciampac-buffaure-canazei-campitello-alba-pozza-di-fassa/arrival-car/ | https://www.openstreetmap.org/?mlat=46.48&mlon=11.77#map=14/46.48000/11.77000 |
| cimone-montecreto-sestola-le-polle | village_vicinity | Sestola town; the listed nearest ski access is several kilometres away. Already excluded as Apennine. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/cimone-montecreto-sestola-le-polle/arrival-car/ | https://www.openstreetmap.org/?mlat=44.23&mlon=10.77#map=14/44.23000/10.77000 |
| eggli-la-videmanette-gstaad-saanen-rougemont | village_vicinity | Gstaad settlement near Eggli valley access; approximate marker, not the exact lift station. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/eggli-la-videmanette-gstaad-saanen-rougemont/arrival-car/ | https://www.openstreetmap.org/?mlat=46.47&mlon=7.28#map=14/46.47000/7.28000 |
| first-grindelwald | village_vicinity | Grindelwald valley settlement south of the First gondola access; not the First mountain station. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/first-grindelwald/arrival-car/ | https://www.openstreetmap.org/?mlat=46.62&mlon=8.04#map=14/46.62000/8.04000 |
| font-romeu-bolquere-pyrenees-2000 | village_vicinity | Font-Romeu/Odeillo settlement below the mountain ski network; already excluded as Pyrenean. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/font-romeu-bolquere-pyrenees-2000/arrival-car/ | https://www.openstreetmap.org/?mlat=42.5&mlon=2.03#map=14/42.50000/2.03000 |
| galtuer-silvapark | off_access_mountain_valley | Marker in the Jamtal valley south of Galtuer, apart from the Wirl/Silvapark lift network. Replace with the named Birkhahnbahn entry. | replace_with_named_source_access | https://www.skiresort.com/en/ski-resort/galtuer-silvapark/arrival-car/ | https://www.openstreetmap.org/?mlat=46.9194552&mlon=10.1705889#map=13/46.94205/10.16642 |
| glungezer-tulfes | summit | Marker at Glungezer summit; Tulfes valley access is north. A valid mountain label is not the access point or its elevation. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/glungezer-tulfes/arrival-car/ | https://www.openstreetmap.org/?mlat=47.2075977&mlon=11.5283837#map=13/47.23200/11.53182 |
| gurgl-obergurgl-hochgurgl | village_vicinity | Obergurgl settlement near the lower lift network; does not cover every Hochgurgl entry. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/gurgl-obergurgl-hochgurgl/arrival-car/ | https://www.openstreetmap.org/?mlat=46.87&mlon=11.03#map=14/46.87000/11.03000 |
| hoch-imst-imst | village_vicinity | Between Hoch-Imst access and Imst town; correct general valley but approximate, not the exact lift station. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/hoch-imst-imst/arrival-car/ | https://www.openstreetmap.org/?mlat=47.24&mlon=10.73#map=14/47.24000/10.73000 |
| kitzsteinhorn-maiskogel-kaprun | summit | Marker at Kitzsteinhorn summit above the glacier lift network, not the Kaprun valley or Maiskogel entry. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/kitzsteinhorn-maiskogel-kaprun/arrival-car/ | https://www.openstreetmap.org/?mlat=47.1880444&mlon=12.6874982#map=13/47.20851/12.70674 |
| lagorai-passo-brocon-castello-tesino | distant_municipality | Castello Tesino settlement; the Malga Marande/Monte Agaro ski access lies north. Replace with the named ski entry. | replace_with_named_source_access | https://www.skiresort.com/en/ski-resort/lagorai-passo-brocon-castello-tesino/arrival-car/ | https://www.openstreetmap.org/?mlat=46.06&mlon=11.64#map=13/46.08734/11.64990 |
| les-portes-du-mont-blanc-combloux-megeve-le-jaillet-la-giettaz | village_vicinity | Megeve settlement below Jaillet; regional access vicinity, not every Combloux/La Giettaz entry. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/les-portes-du-mont-blanc-combloux-megeve-le-jaillet-la-giettaz/arrival-car/ | https://www.openstreetmap.org/?mlat=45.86&mlon=6.62#map=14/45.86000/6.62000 |
| monte-bondone | off_access_mountain | Marker at Pala Granda/Tre Cime mountain area south of the operating ski lifts. Replace with the source-listed Palon entry in Vason. | replace_with_named_source_access | https://www.skiresort.com/en/ski-resort/monte-bondone/arrival-car/ | https://www.openstreetmap.org/?mlat=45.9880488&mlon=11.0317717#map=13/46.01452/11.03429 |
| nara-leontica | access_vicinity | Leontica beside the lower access lift; close reference, without a verified ski-base elevation. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/nara-leontica/arrival-car/ | https://www.openstreetmap.org/?mlat=46.46&mlon=8.92#map=14/46.46000/8.92000 |
| nassfeld-hermagor | mountain_resort_vicinity | Mountain resort area near Sonnenalpe Nassfeld, not Hermagor town or the Troepolach valley feeder station. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/nassfeld-hermagor/arrival-car/ | https://www.openstreetmap.org/?mlat=46.57&mlon=13.28#map=14/46.57000/13.28000 |
| pila | feeder_lift_corridor | Marker on the Les Fleurs/Plan Praz feeder gondola corridor north of the Pila ski village. Nearby listed transport access does not certify the ski-area base. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/pila/arrival-car/ | https://www.openstreetmap.org/?mlat=45.7&mlon=7.31#map=14/45.70000/7.31000 |
| pitztal-glacier-pitztaler-gletscher | glacier_or_upper_slopes | Marker on Mittelbergferner in the glacier lift network; valley access at Mittelberg is north. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/pitztal-glacier-pitztaler-gletscher/arrival-car/ | https://www.openstreetmap.org/?mlat=46.9096745&mlon=10.8776109#map=13/46.93399/10.87453 |
| rosskopf-monte-cavallo-sterzing-vipiteno | mountain_or_slope | Mountain lift/slopes near the upper Panorama area, west of Vipiteno valley access; not the valley base. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/rosskopf-monte-cavallo-sterzing-vipiteno/arrival-car/ | https://www.openstreetmap.org/?mlat=46.914&mlon=11.384#map=14/46.91400/11.38400 |
| saas-fee | village_vicinity | Northern Saas-Fee village near Hannig/parking. The source reference itself is a car-park entry, not the Alpin Express lower terminal. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/saas-fee/arrival-car/ | https://www.openstreetmap.org/?mlat=46.11&mlon=7.93#map=14/46.11000/7.93000 |
| saint-lary-soulan | feeder_lift_vicinity | Saint-Lary valley settlement near the feeder lifts, below Pla d Adet; already excluded as Pyrenean. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/saint-lary-soulan/arrival-car/ | https://www.openstreetmap.org/?mlat=42.82&mlon=0.32#map=14/42.82000/0.32000 |
| sainte-foy-tarentaise | village_vicinity | Main Sainte-Foy village/Chavarnier area, north of the Bonconseil ski station. Distinguish municipality from ski access. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/sainte-foy-tarentaise/arrival-car/ | https://www.openstreetmap.org/?mlat=45.59&mlon=6.89#map=14/45.59000/6.89000 |
| schilthorn-muerren-lauterbrunnen | summit | Marker at Schilthorn summit, west of Muerren/Stechelberg access; not the valley station. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/schilthorn-muerren-lauterbrunnen/arrival-car/ | https://www.openstreetmap.org/?mlat=46.5572822&mlon=7.8351745#map=13/46.55623/7.86845 |
| st-anton-st-christoph-stuben-lech-zuers-warth-schroecken-ski-arlberg | village_vicinity | St Anton settlement near the local valley lift network. A single St Anton point does not represent all Ski Arlberg entries. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/st-anton-st-christoph-stuben-lech-zuers-warth-schroecken-ski-arlberg/arrival-car/ | https://www.openstreetmap.org/?mlat=47.13&mlon=10.27#map=14/47.13000/10.27000 |
| titlis-engelberg | summit | Marker at Titlis summit, south of Engelberg valley access; mountain position and access elevation are different. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/titlis-engelberg/arrival-car/ | https://www.openstreetmap.org/?mlat=46.772034&mlon=8.437814#map=13/46.79412/8.41715 |
| valchiavenna-madesimo-campodolcino | village_vicinity | Scalcoggia/Madesimo settlement near the lower ski network; approximate access vicinity. | retain_with_role_note | https://www.skiresort.com/en/ski-resort/valchiavenna-madesimo-campodolcino/arrival-car/ | https://www.openstreetmap.org/?mlat=46.43&mlon=9.35#map=14/46.43000/9.35000 |

## Copernicus release check

The public [C3S announcement list](https://forum.ecmwf.int/c/announcements/c3s-announcements/7) was checked on 2 December. No confirmation of the CERRA-Land snow-depth replacement was found there. The recent atmospheric CERRA time-series announcement is a different product/update and does not establish this correction. No CDS request, support message, private case ID or correspondence is added by this update. Source precision and grid/site representation remain open; keep the 20-station observed result and completed one-winter model-quality check separate.

## Reproduction and remaining work

`python src/resort_location_followup.py` applies the three source-based corrections from saved inputs. Notebook 02.4 retains them on a full rebuild. Rebuild SQLite with notebook 05; notebooks 06 and 07 then read the current data. Notebook 09 refreshes the geographic audit, map, six price checks and this report without network access.

The initial 27-point visual screening is complete. Remaining work is to choose suitable climate reference sites/elevations, resolve CERRA source quality, validate additional winters if suitable corrected data becomes available, and obtain the team's confirmation of method choices. The existing measured snow and one-winter validation inputs remain unchanged.

Map observations: © OpenStreetMap contributors, [ODbL attribution](https://www.openstreetmap.org/copyright). Named access evidence: each linked Skiresort source page, with retrieval time and response hash in `resort_location_review_access_evidence.csv`. Prepared with ChatGPT/Codex.
