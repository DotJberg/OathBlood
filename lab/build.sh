#!/bin/sh
# Builds the player without a screen and the server into build/lab/NAME: lab/build.sh [NAME]
cd "$(dirname "$0")/.." && O=build/lab/${1:-new} && mkdir -p $O || exit
nice -n 15 blood build lab.main -o $O/lab && nice -n 15 blood build relay.main -o $O/relay
