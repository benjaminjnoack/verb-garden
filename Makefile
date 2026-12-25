# verb-garden: a pedal on flowerbox (the flowerbox/ submodule).
# TARGET names build/sram/<TARGET>.bin and is what the "id" remote command
# reports.
TARGET = verb-garden

# ReverbSc (hall), ATone (tight) and Tone are in DaisySP's LGPL part:
# flowerbox/docs/daisysp.md "LGPL modules".
USE_DAISYSP_LGPL = 1

# More source files of the pedal's own, besides effect.cpp. Their names must
# differ from flowerbox core's (main, remote_commands, remote_serial,
# version).
CPP_SOURCES += plate.cpp spring.cpp

include flowerbox/pedal.mk
