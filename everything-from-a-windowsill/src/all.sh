#!/bin/bash
# full render: three workers, resumable
for i in 0 1 2; do node render.js $WS_WORK/fr 1920x1080 1.1 $i 3912 3 & done; wait
