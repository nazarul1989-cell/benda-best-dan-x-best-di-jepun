cd "$1"
g() { hyperframes media-treatment --selector "$1" --grading "$2" --apply --json >/dev/null 2>&1 || echo "grade fail $1"; }
g "video.look-day"    '{"intensity":0.9,"adjust":{"exposure":-0.02,"contrast":0.15,"highlights":-0.24,"shadows":0.08,"whites":0.02,"blacks":-0.07,"temperature":0.04,"vibrance":0.16,"saturation":0.03},"details":{"vignette":0.2,"grain":0.05}}'
g "video.look-bright" '{"intensity":0.9,"adjust":{"exposure":-0.08,"contrast":0.18,"highlights":-0.35,"shadows":0.04,"whites":-0.04,"blacks":-0.08,"temperature":0.03,"vibrance":0.2,"saturation":0.04},"details":{"vignette":0.22,"grain":0.05}}'
g "video.look-night"  '{"preset":"night-lift","intensity":0.75,"adjust":{"contrast":0.12,"highlights":-0.2,"blacks":-0.05,"vibrance":0.18},"details":{"vignette":0.25,"grain":0.07}}'
g "video.look-food"   '{"preset":"food-pop","intensity":0.7,"adjust":{"contrast":0.1,"highlights":-0.18,"temperature":0.05},"details":{"vignette":0.2,"grain":0.04}}'
g "video.look-hotel"  '{"preset":"night-lift","intensity":0.6,"adjust":{"exposure":-0.25,"saturation":-0.3},"details":{"vignette":0.35}}'
